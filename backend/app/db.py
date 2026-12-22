"""SQLite database lifecycle and health reporting."""
from pathlib import Path

from .sqlite_store import SQLiteStore, SQLiteStoreError, DuplicateKeyError, BulkWriteError, ObjectId, Binary


def init_db(app):
    path = app.config.get("SQLITE_PATH")
    app.extensions["sqlite"] = SQLiteStore(path)


def db_status(app):
    store = app.extensions.get("sqlite")
    if store is None:
        return "not_configured"
    try:
        store.connection.execute("SELECT 1").fetchone()
        return "connected"
    except Exception:
        return "disconnected"
