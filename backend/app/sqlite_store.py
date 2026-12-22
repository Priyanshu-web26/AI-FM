"""Small document-store compatibility layer backed entirely by SQLite.

The API keeps its existing document-oriented operations while SQLite stores each
collection as JSON documents. No MongoDB server or network connection is used.
"""
from __future__ import annotations

import base64
import json
import os
import secrets
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any


class SQLiteStoreError(Exception):
    pass


class DuplicateKeyError(SQLiteStoreError):
    pass


class BulkWriteError(SQLiteStoreError):
    pass


class ObjectId(str):
    """24-character sortable identifier compatible with the app's former IDs."""
    @classmethod
    def new(cls):
        return cls(f"{int(time.time()):08x}{secrets.token_hex(8)}")

    @classmethod
    def is_valid(cls, value):
        return isinstance(value, str) and len(value) == 24 and all(c in "0123456789abcdefABCDEF" for c in value)

    def __new__(cls, value=None):
        if value is None:
            value = cls.new()
        value = str(value)
        if not cls.is_valid(value):
            raise ValueError("Invalid ObjectId")
        return str.__new__(cls, value.lower())


class Binary(bytes):
    pass


def _encode(value):
    if isinstance(value, ObjectId):
        return {"__sqlite_type__": "objectid", "value": str(value)}
    if isinstance(value, (bytes, bytearray)):
        return {"__sqlite_type__": "binary", "value": base64.b64encode(bytes(value)).decode("ascii")}
    raise TypeError(f"Unsupported value: {type(value).__name__}")


def _decode(value):
    if isinstance(value, dict) and value.get("__sqlite_type__") == "objectid":
        return ObjectId(value["value"])
    if isinstance(value, dict) and value.get("__sqlite_type__") == "binary":
        return Binary(base64.b64decode(value["value"]))
    return value


def _dump(document):
    return json.dumps(document, default=_encode, separators=(",", ":"), ensure_ascii=False)


def _load(raw):
    return json.loads(raw, object_hook=_decode)


def _get(document, path, missing=None):
    parts = path.split(".")
    def walk(value, index):
        if index >= len(parts):
            return value
        if isinstance(value, list):
            found = [walk(item, index) for item in value]
            found = [item for item in found if item is not _MISSING]
            return found if found else missing
        if not isinstance(value, dict) or parts[index] not in value:
            return missing
        return walk(value[parts[index]], index + 1)
    return walk(document, 0)


def _select_path(value, parts):
    if isinstance(value, list):
        selected = [_select_path(item, parts) for item in value]
        return [item for item in selected if item is not _MISSING]
    if not isinstance(value, dict) or parts[0] not in value:
        return _MISSING
    if len(parts) == 1:
        return {parts[0]: value[parts[0]]}
    nested = _select_path(value[parts[0]], parts[1:])
    return _MISSING if nested is _MISSING else {parts[0]: nested}


def _set(document, path, value):
    parts = path.split(".")
    target = document
    for part in parts[:-1]:
        if not isinstance(target.get(part), dict):
            target[part] = {}
        target = target[part]
    target[parts[-1]] = value


def _unset(document, path):
    parts = path.split(".")
    target = document
    for part in parts[:-1]:
        target = target.get(part, {}) if isinstance(target, dict) else {}
    if isinstance(target, dict):
        target.pop(parts[-1], None)


def _matches(document, query):
    for key, expected in (query or {}).items():
        if key == "$or":
            if not any(_matches(document, item) for item in expected): return False
            continue
        if key == "$and":
            if not all(_matches(document, item) for item in expected): return False
            continue
        actual = _get(document, key, _MISSING)
        if isinstance(expected, dict) and any(str(k).startswith("$") for k in expected):
            for op, operand in expected.items():
                if op == "$exists":
                    if (actual is not _MISSING) != bool(operand): return False
                elif op == "$in":
                    if actual is _MISSING or actual not in operand: return False
                elif op == "$nin":
                    if actual is not _MISSING and actual in operand: return False
                elif op == "$ne":
                    if actual is not _MISSING and actual == operand: return False
                elif op == "$lt":
                    if actual is _MISSING or not actual < operand: return False
                elif op == "$lte":
                    if actual is _MISSING or not actual <= operand: return False
                elif op == "$gt":
                    if actual is _MISSING or not actual > operand: return False
                elif op == "$gte":
                    if actual is _MISSING or not actual >= operand: return False
                else:
                    raise SQLiteStoreError(f"Unsupported query operator: {op}")
        elif actual is _MISSING or actual != expected:
            return False
    return True


_MISSING = object()


def _project(document, projection):
    if not projection:
        return document
    includes = [k for k, v in projection.items() if v and k != "_id"]
    excludes = [k for k, v in projection.items() if not v]
    if includes:
        out = {}
        for key in includes:
            if "." in key and isinstance(document.get(key.split(".", 1)[0]), list):
                root, remainder = key.split(".", 1)
                selected = _select_path(document[root], remainder.split("."))
                if selected is not _MISSING: out[root] = selected
            else:
                value = _get(document, key, _MISSING)
                if value is not _MISSING: _set(out, key, value)
        if projection.get("_id", 1) and "_id" in document: out["_id"] = document["_id"]
        return out
    out = json.loads(_dump(document), object_hook=_decode)
    for key in excludes: _unset(out, key)
    return out


class Cursor:
    def __init__(self, rows):
        self.rows = rows

    def sort(self, key, direction=1):
        if isinstance(key, list):
            for field, order in reversed(key):
                self.rows.sort(key=lambda d: (_get(d, field, "") is not None, _get(d, field, "")), reverse=order < 0)
        else:
            self.rows.sort(key=lambda d: (_get(d, key, "") is not None, _get(d, key, "")), reverse=direction < 0)
        return self

    def limit(self, count):
        self.rows = self.rows[:count]
        return self

    def __iter__(self): return iter(self.rows)
    def __len__(self): return len(self.rows)


class Result:
    def __init__(self, **kwargs): self.__dict__.update(kwargs)


class Collection:
    def __init__(self, store, name): self.store, self.name = store, name

    def _all(self):
        with self.store.lock:
            rows = self.store.connection.execute("SELECT doc FROM documents WHERE collection=?", (self.name,)).fetchall()
        return [_load(row[0]) for row in rows]

    def create_index(self, keys, unique=False, **kwargs):
        if unique:
            fields = (keys,) if isinstance(keys, str) else tuple(item[0] for item in keys)
            with self.store.lock:
                self.store.unique_indexes.setdefault(self.name, set()).add(fields)
                seen = set()
                for doc in self._all():
                    values = tuple(_get(doc, field, _MISSING) for field in fields)
                    if any(value is _MISSING for value in values):
                        continue
                    marker = _dump(values)
                    if marker in seen:
                        raise DuplicateKeyError(f"Duplicate value for {fields}")
                    seen.add(marker)
        return f"{self.name}_{keys}"

    def _check_unique(self, candidate, exclude_id=None):
        for fields in self.store.unique_indexes.get(self.name, set()):
            values = tuple(_get(candidate, field, _MISSING) for field in fields)
            if any(value is _MISSING for value in values):
                continue
            for existing in self._all():
                other = tuple(_get(existing, field, _MISSING) for field in fields)
                if existing.get("_id") != exclude_id and other == values:
                    raise DuplicateKeyError(f"Duplicate value for {fields}")

    def insert_one(self, document):
        doc = dict(document)
        doc.setdefault("_id", ObjectId())
        self._check_unique(doc)
        with self.store.lock:
            self.store.connection.execute("INSERT INTO documents(collection, id, doc) VALUES(?,?,?)", (self.name, str(doc["_id"]), _dump(doc)))
            self.store.connection.commit()
        return Result(inserted_id=doc["_id"])

    def insert_many(self, documents):
        ids = []
        try:
            for doc in documents: ids.append(self.insert_one(doc).inserted_id)
        except DuplicateKeyError as exc:
            raise BulkWriteError(str(exc)) from exc
        return Result(inserted_ids=ids)

    def find_one(self, query=None, projection=None, sort=None):
        rows = self.find(query, projection)
        if sort: rows.sort(sort)
        return next(iter(rows), None)

    def find(self, query=None, projection=None):
        rows = [_project(doc, projection) for doc in self._all() if _matches(doc, query or {})]
        return Cursor(rows)

    def update_one(self, query, update, upsert=False):
        with self.store.lock:
            rows = self._all()
            target = next((d for d in rows if _matches(d, query)), None)
            inserted = False
            if target is None:
                if not upsert: return Result(matched_count=0, modified_count=0, upserted_id=None)
                target = {k: v for k, v in query.items() if not k.startswith("$") and not isinstance(v, dict)}
                target.setdefault("_id", ObjectId())
                inserted = True
            original = _dump(target)
            for op, values in update.items():
                if op == "$set" or op == "$setOnInsert" and inserted:
                    for path, value in values.items(): _set(target, path, value)
                elif op == "$inc":
                    for path, value in values.items(): _set(target, path, (_get(target, path, 0) or 0) + value)
                elif op == "$push":
                    for path, value in values.items():
                        arr = _get(target, path, _MISSING)
                        if arr is _MISSING: arr = []; _set(target, path, arr)
                        if isinstance(value, dict) and "$each" in value: arr.extend(value["$each"])
                        else: arr.append(value)
                        if isinstance(value, dict) and "$slice" in value:
                            n = value["$slice"]
                            arr[:] = arr[n:] if n < 0 else arr[:n]
                elif op == "$unset":
                    for path in values: _unset(target, path)
                elif op not in ("$setOnInsert",):
                    raise SQLiteStoreError(f"Unsupported update operator: {op}")
            self._check_unique(target, exclude_id=None if inserted else target.get("_id"))
            self.store.connection.execute("INSERT OR REPLACE INTO documents(collection,id,doc) VALUES(?,?,?)", (self.name, str(target["_id"]), _dump(target)))
            self.store.connection.commit()
            return Result(matched_count=0 if inserted else 1, modified_count=1 if original != _dump(target) else 0, upserted_id=target["_id"] if inserted else None)

    def replace_one(self, query, replacement, upsert=False):
        found = self.find_one(query)
        if found:
            doc = dict(replacement); doc.setdefault("_id", found["_id"])
            self._check_unique(doc, exclude_id=found["_id"])
            with self.store.lock:
                self.store.connection.execute("UPDATE documents SET doc=? WHERE collection=? AND id=?", (_dump(doc), self.name, str(found["_id"])))
                self.store.connection.commit()
            return Result(matched_count=1, modified_count=1, upserted_id=None)
        if upsert:
            doc = dict(replacement); doc.setdefault("_id", query.get("_id", ObjectId()))
            result = self.insert_one(doc)
            return Result(matched_count=0, modified_count=0, upserted_id=result.inserted_id)
        return Result(matched_count=0, modified_count=0, upserted_id=None)

    def delete_one(self, query):
        found = self.find_one(query)
        if not found: return Result(deleted_count=0)
        with self.store.lock:
            self.store.connection.execute("DELETE FROM documents WHERE collection=? AND id=?", (self.name, str(found["_id"])))
            self.store.connection.commit()
        return Result(deleted_count=1)

    def distinct(self, field, query=None):
        values = []
        for doc in self._all():
            if _matches(doc, query or {}):
                value = _get(doc, field, _MISSING)
                if value is not _MISSING and value not in values: values.append(value)
        return values


class Database:
    def __init__(self, store): self.store = store
    def __getitem__(self, name): return Collection(self.store, name)
    def __getattr__(self, name):
        if name.startswith("_"): raise AttributeError(name)
        return self[name]


class SQLiteStore:
    def __init__(self, path):
        self.path = str(path)
        self.lock = threading.RLock()
        self.unique_indexes = {}
        if self.path != ":memory:": Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path, check_same_thread=False)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA foreign_keys=ON")
        self.connection.execute("CREATE TABLE IF NOT EXISTS documents (collection TEXT NOT NULL, id TEXT NOT NULL, doc TEXT NOT NULL, PRIMARY KEY(collection,id))")
        self.connection.commit()

    def __getitem__(self, name): return Database(self)[name]
    def database(self, name="studentpulse"): return Database(self)
    def close(self):
        with self.lock: self.connection.close()
