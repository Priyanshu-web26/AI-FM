from io import BytesIO
from threading import Lock
from time import time
from urllib.parse import urlparse

import pypdfium2 as pdfium
from ..db import ObjectId, Binary
from flask import Blueprint, request, jsonify, g, Response
from .api import classroom, db, login_required, text, body, fail, name_of, MAX_DOC

exams = Blueprint("exams", __name__, url_prefix="/api/classrooms/<room_id>")
pdf_lock = Lock()


def inspect_pdf(raw, index=None):
    # PDFium calls must be serialized across Flask threads.
    try:
        with pdf_lock, pdfium.PdfDocument(raw) as doc:
            count = len(doc)
            if not 1 <= count <= 150:
                raise ValueError()
            if index is None:
                return count
            page = doc[index]
            scale = 1800 / max(page.get_size())
            image = page.render(scale=scale).to_pil().convert("RGB")
            output = BytesIO()
            image.save(output, format="JPEG", quality=88)
            return output.getvalue()
    except Exception:
        fail(400, "Use a readable, unlocked PDF with 1–150 pages.")


def upload():
    file = request.files.get("pdf")
    if not file:
        return None, 0
    raw = file.read(MAX_DOC+1)
    if len(raw) > MAX_DOC or not raw.startswith(b"%PDF-"):
        fail(400, "Upload a PDF up to 5 MB.")
    return Binary(raw), inspect_pdf(raw)


@exams.post("/resources")
@login_required("mentor")
def resource(room_id):
    rid = classroom(room_id)["_id"]
    f = request.form
    title, notes = text(f, "title")[:100], text(f, "notes")[:3000]
    url, video = text(f, "url")[:1000], text(f, "video")[:1000]
    try:
        for link in (url, video):
            if link and (urlparse(link).scheme != "https" or not urlparse(link).hostname):
                raise ValueError()
        if video and urlparse(video).hostname not in ("youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"):
            raise ValueError()
    except ValueError:
        fail(400, "Use HTTPS links and a valid YouTube video URL.")
    raw, _ = upload()
    if not title or not (notes or url or video or raw):
        fail(400, "Enter a title and add notes, a PDF or a link.")
    key = db().resources.insert_one(dict(room=rid, pdf=raw)).inserted_id if raw else None
    item = dict(title=title, notes=notes, url=url, video=video, pdf=str(key) if key else None)
    db().classrooms.update_one({"_id": rid}, {"$push": {"materials": item}})
    return jsonify(ok=True)


@exams.get("/resources/<key>")
@login_required()
def download(room_id, key):
    rid = classroom(room_id)["_id"]
    item = db().resources.find_one({"room": rid, "_id": ObjectId(key)}) if ObjectId.is_valid(key) else None
    if not item:
        fail(404, "Material unavailable")
    return Response(bytes(item["pdf"]), mimetype="application/pdf",
                    headers={"Content-Disposition": "attachment; filename=material.pdf", "Cache-Control":"no-store"})


@exams.post("/papers")
@login_required("mentor")
def publish_paper(room_id):
    rid = classroom(room_id)["_id"]
    f = request.form
    try:
        start, minutes = int(f["start"]), int(f["minutes"])
        if not 1 <= minutes <= 1440 or not 0 <= start <= 32503680000 or start + minutes*60 <= time():
            raise ValueError()
    except (KeyError, ValueError):
        fail(400, "Choose a valid start and duration (1 minute to 24 hours).")
    raw, pages = upload()
    title = text(f, "title")[:100]
    question, answer = text(f, "question")[:500], text(f, "answer")[:150]
    if not title or not (raw or (question and answer)):
        fail(400, "Add a title and a PDF or a question with its answer.")
    db().quizzes.insert_one(dict(room=rid, title=title, start=start, minutes=minutes, pdf=raw,
                                 pages=pages, question="" if raw else question, answer="" if raw else answer))
    return jsonify(ok=True)


def paper(room_id, tid):
    rid = classroom(room_id)["_id"]
    test = db().quizzes.find_one({"room":rid, "_id":ObjectId(tid)}) if ObjectId.is_valid(tid) else None
    if not test:
        fail(404, "Test not found")
    return test


def finished(row):
    return row.get("submitted", False) or row["end"] <= time()


def result(row, test):
    if not finished(row):
        return None
    if test.get("pages"):
        return row.get("mark")
    return int(row["answer"].strip().casefold() == test["answer"].casefold())


@exams.get("/papers")
@login_required()
def list_papers(room_id):
    rid = classroom(room_id)["_id"]
    teacher = g.user["role"] == "mentor"
    output = []
    for test in db().quizzes.find({"room":rid}, {"pdf":0}).sort("_id",-1):
        tid = test["_id"]
        item = dict(id=str(tid), title=test["title"], pages=test.get("pages",0),
                    start=test.get("start",0), minutes=test.get("minutes",60))
        query = {"test":tid}
        if teacher:
            item.update(rows=[], question=test["question"])
        else:
            query["student"] = g.user["_id"]
        for row in db().sittings.find(query):
            info = dict(end=row["end"], done=finished(row), mark=result(row,test),
                        switches=row["hidden"], exits=row["exit"])
            if teacher:
                item["rows"].append(dict(**info, name=name_of(row["student"]), id=str(row["student"]),
                    answer=row["answer"] if finished(row) else ""))
            else:
                item.update(info)
        if not teacher:
            old = db().attempts.find_one(query)
            if old:
                item.update(done=True, mark=int(old["correct"]))
        output.append(item)
    return jsonify(items=output, now=time())


@exams.post("/papers/<tid>/<action>")
@login_required("student")
def attempt(room_id, tid, action):
    test = paper(room_id,tid)
    sid = g.user["_id"]
    key = {"_id": f"{tid}:{sid}"}
    now = time()
    if action == "start":
        start = test.get("start") or now
        end = start + 60*test.get("minutes",60)
        if not start <= now < end or db().attempts.find_one(key):
            fail(409,"Test is closed or already taken.")
        db().sittings.update_one(key, {"$setOnInsert":dict(room=test["room"],test=test["_id"],
            student=sid,end=end,hidden=0,exit=0,answer="",submitted=False)}, upsert=True)
    row = db().sittings.find_one(key)
    if not row or finished(row):
        fail(409,"Test closed. Your last saved answer is final.")
    if action == "start":
        return jsonify(answer=row["answer"], question=test["question"], end=row["end"], now=now)
    if action in ("hidden","exit"):
        update = {"$inc":{action:1}}
    elif action in ("save","finish"):
        answer = body().get("answer")
        if not isinstance(answer,str) or len(answer)>30000:
            fail(400,"Answer limit is 30,000 characters.")
        update = {"$set":{"answer":answer,"submitted":action=="finish"}}
    else:
        fail(404,"Unknown action")
    if not db().sittings.update_one({**key,"submitted":False,"end":{"$gt":time()}},update).matched_count:
        fail(409,"Test closed")
    return jsonify(ok=True)


@exams.get("/papers/<tid>/page/<int:index>")
@login_required()
def render_page(room_id,tid,index):
    test = paper(room_id,tid)
    if g.user["role"] != "mentor":
        row = db().sittings.find_one({"_id":f"{tid}:{g.user['_id']}"})
        if not row or finished(row):
            fail(403,"Start the test to view this page.")
    if index >= test.get("pages",0):
        fail(404,"Page unavailable")
    return Response(inspect_pdf(bytes(test["pdf"]),index), mimetype="image/jpeg",headers={"Cache-Control":"no-store"})


@exams.put("/papers/<tid>/mark/<sid>")
@login_required("mentor")
def grade(room_id,tid,sid):
    test = paper(room_id,tid)
    key = {"_id":f"{tid}:{sid}"}
    row = db().sittings.find_one(key)
    mark = body().get("mark")
    if not test.get("pages") or not row or not finished(row) or type(mark)!=int or not 0<=mark<=100:
        fail(400,"Grade a completed PDF test from 0 to 100.")
    db().sittings.update_one(key,{"$set":{"mark":mark}})
    return jsonify(ok=True)
