import base64
import binascii
import math
import secrets
from datetime import datetime, timezone
from functools import wraps

from ..db import Binary, ObjectId, SQLiteStoreError, DuplicateKeyError
from flask import Blueprint, Response, abort, current_app, g, jsonify, request
from itsdangerous import BadData, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from ..services.fresh import recent, reserve
from ..services.careers import CATALOG, GOALS
from ..services.coach import answer, provider
from ..services.questions import GENERAL, QUESTIONS, TOPICS
from ..services.readiness import readiness

api_bp = Blueprint("api", __name__)

MAX_DOC = 5 * 1024 * 1024
DOC_TYPES = ["Teacher ID Card", "Teaching Experience Certificate", "Appointment Letter",
             "UGC NET Certificate", "Other Teaching Certificate"]
SIGNATURES = {b"%PDF": "application/pdf", b"\xff\xd8\xff": "image/jpeg", b"\x89PNG": "image/png"}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="minutes")


def fail(code, message):
    response = jsonify(error=message)
    response.status_code = code
    abort(response)


def db():
    store = current_app.extensions.get("sqlite")
    if store is None:
        fail(503, "Database is not configured")
    return store.database()


@api_bp.errorhandler(SQLiteStoreError)
def database_error(error):
    current_app.logger.error("Database error: %s", type(error).__name__)
    return jsonify(error="Database is unavailable"), 503


def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def text(data, key):
    value = data.get(key)
    return value.strip() if isinstance(value, str) else ""


def signer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="auth")


def public(user, photo=False):
    profile = user.get("profile", {})
    options = {"careerGoals": CATALOG} if photo and user["role"] == "student" else {}
    return {**options, "careerGoal": user.get("careerGoal"), "photo": user.get("photo", "") if photo else "", "details": user.get("details", {}),
            "id": str(user["_id"]), "name": user["name"], "email": user["email"],
            "role": user["role"], "phone": user.get("phone", ""), "status": user.get("status", ""),
            "docType": user.get("docType", ""), "profile": profile,
            "feedback": user.get("feedback", ""), "feedbackHistory": user.get("feedbackHistory", [])[-20:],
            "semesters": user.get("semesters", {}), "history": user.get("history", [])[-30:],
            "mentorProfile": user.get("mentorProfile", {}), "resume": user.get("resume", {}), "assessments": user.get("assessments", {}), "projectCount": user.get("projectCount", 0),
            "certCount": user.get("certCount", 0), "readiness": readiness(user)}


def session(user):
    return jsonify(token=signer().dumps(str(user["_id"])), user=public(user, True))


def login_required(role=None):
    def decorate(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            token = request.headers.get("Authorization", "").removeprefix("Bearer ")
            try:
                user_id = signer().loads(token, max_age=86400)
            except BadData:
                fail(401, "Please log in again")
            g.user = db().users.find_one({"_id": ObjectId(user_id)})
            if not g.user:
                fail(401, "Please log in again")
            if role and g.user["role"] != role:
                fail(403, "You do not have access")
            if role == "mentor" and g.user.get("status") != "approved":
                fail(403, "Your account is awaiting admin verification")
            return view(*args, **kwargs)
        return wrapped
    return decorate


def read_document(data):
    if text(data, "docType") not in DOC_TYPES:
        fail(400, "Select a verification document type")
    return read_file()


def read_file():
    upload = request.files.get("document")
    if not upload:
        fail(400, "Upload your verification document")
    content = upload.read(MAX_DOC + 1)
    if len(content) > MAX_DOC:
        fail(400, "File must be 5 MB or smaller")
    mime = next((m for sig, m in SIGNATURES.items() if content.startswith(sig)), None)
    if not mime:
        fail(400, "Only PDF, JPG or PNG files are allowed")
    return {"content": Binary(content), "mime": mime}


@api_bp.post("/register")
def register():
    data = request.form.to_dict() if request.form else body()
    name, email = text(data, "name"), text(data, "email").lower()
    password, role = text(data, "password"), text(data, "role")
    if not name or "@" not in email or len(password) < 8:
        fail(400, "Enter a name, a valid email and a password of 8+ characters")
    if role not in ("student", "mentor"):
        fail(400, "Choose Student or Mentor")
    document = None
    if role == "mentor":
        document = read_document(data)
    user = {"name": name, "email": email, "role": role,
            "password": generate_password_hash(password), "phone": text(data, "phone")[:15], "profile": {}}
    if document:
        user.update(status="pending", docType=text(data, "docType"))
    db().users.create_index("email", unique=True)
    try:
        db().users.insert_one(user)
    except DuplicateKeyError:
        fail(409, "This email is already registered")
    if document:
        saved = db().documents.insert_one({"userId": user["_id"], **document})
        db().users.update_one({"_id": user["_id"]}, {"$set": {"docId": saved.inserted_id}})
    return session(user)


@api_bp.post("/login")
def login():
    data = body()
    user = db().users.find_one({"email": text(data, "email").lower()})
    if not user or not check_password_hash(user["password"], text(data, "password")):
        fail(401, "Email or password is incorrect")
    return session(user)


@api_bp.get("/me")
@login_required()
def me():
    return jsonify(public(g.user, True))


@api_bp.put("/profile")
@login_required("student")
def save_profile():
    data = body()
    try:
        cgpa, attendance = float(data["cgpa"]), float(data["attendance"])
        valid = (math.isfinite(cgpa) and math.isfinite(attendance)
                 and 0 <= cgpa <= 10 and 0 <= attendance <= 100)
    except (KeyError, TypeError, ValueError, OverflowError):
        valid = False
    if not valid:
        fail(400, "CGPA must be 0-10 and attendance 0-100")
    profile = {"cgpa": cgpa, "attendance": attendance}
    db().users.update_one({"_id": g.user["_id"]}, {"$set": {"profile": profile}})
    return jsonify(public({**g.user, "profile": profile}, True))


def valid_photo(photo):
    prefix = "data:image/jpeg;base64,"
    if not photo.startswith(prefix) or len(photo) > 200_000:
        return False
    try:
        return base64.b64decode(photo[len(prefix):], validate=True).startswith(b"\xff\xd8\xff")
    except (binascii.Error, ValueError):
        return False


@api_bp.put("/profile/details")
@login_required("student")
def save_details():
    data = body()

    def percent(key):
        try:
            value = float(data[key])
        except (KeyError, TypeError, ValueError):
            return None
        return value if math.isfinite(value) and 0 <= value <= 100 else None

    details = {k: text(data, k)[:100] for k in ("college", "course", "highest", "twelfthSubjects", "currentEducation")}
    details.update(tenthPercent=percent("tenthPercent"), twelfthPercent=percent("twelfthPercent"))
    try:
        semester = int(data["semester"])
    except (KeyError, TypeError, ValueError):
        semester = 0
    details["semester"] = semester if 1 <= semester <= 12 else None
    if details["highest"] in ("Graduation", "Post Graduation"):
        details.update(gradCourse=text(data, "gradCourse")[:100], gradSubjects=text(data, "gradSubjects")[:100])
    name, phone = text(data, "name")[:80], text(data, "phone")
    if (details["highest"] not in ("12th", "Graduation", "Post Graduation") or not name
            or not (phone.isdigit() and len(phone) == 10)
            or any(v in ("", None) for v in details.values())):
        fail(400, "Please fill every field correctly (percentages 0-100, 10 digit mobile)")
    update = {"details": details, "name": name, "phone": phone}
    photo = data.get("photo")
    if photo:
        if not isinstance(photo, str) or not valid_photo(photo):
            fail(400, "Photo must be a JPG or PNG image")
        update["photo"] = photo
    db().users.update_one({"_id": g.user["_id"]}, {"$set": update})
    return jsonify(public({**g.user, **update}, True))


def assigned_student(student_id):
    student = None
    if ObjectId.is_valid(student_id):
        link = db().requests.find_one({"mentorId": g.user["_id"], "studentId": ObjectId(student_id), "status": "accepted"})
        student = link and db().users.find_one({"_id": ObjectId(student_id), "role": "student"})
    if not student:
        fail(404, "Student not found")
    return student


@api_bp.get("/students")
@login_required("mentor")
def students():
    ids = [x["studentId"] for x in db().requests.find({"mentorId": g.user["_id"], "status": "accepted"})]
    return jsonify([public(u, True) for u in db().users.find({"_id": {"$in": ids}, "role": "student"})])


@api_bp.get("/students/<student_id>/portfolio")
@login_required("mentor")
def student_portfolio(student_id):
    student = assigned_student(student_id)
    return jsonify(projects=listing("projects", ("title", "description", "tech", "github"), student["_id"]),
                   certificates=listing("certificates", ("name",), student["_id"]))


@api_bp.put("/students/<student_id>/feedback")
@login_required("mentor")
def feedback(student_id):
    if not ObjectId.is_valid(student_id):
        fail(404, "Student not found")
    assigned_student(student_id)
    data = body()
    message = text(data, "feedback")[:1000]
    category = text(data, "category")
    entry = {"text": message, "mentor": g.user["name"], "at": now(),
             "category": category if category in FEEDBACK_TYPES else "General"}
    result = db().users.update_one(
        {"_id": ObjectId(student_id), "role": "student"},
        {"$set": {"feedback": message}, **({"$push": {"feedbackHistory": entry}} if message else {})})
    if not result.matched_count:
        fail(404, "Student not found")
    return jsonify(ok=True)


@api_bp.get("/admin/users")
@login_required("admin")
def all_users():
    return jsonify([{**public(u), "docId": str(u.get("docId", ""))} for u in db().users.find()])


@api_bp.get("/admin/documents/<doc_id>")
@login_required("admin")
def document(doc_id):
    doc = db().documents.find_one({"_id": ObjectId(doc_id)}) if ObjectId.is_valid(doc_id) else None
    if not doc:
        fail(404, "Document not found")
    return Response(bytes(doc["content"]), mimetype=doc["mime"],
                    headers={"Content-Disposition": "inline", "X-Content-Type-Options": "nosniff"})


@api_bp.put("/admin/mentors/<mentor_id>/status")
@login_required("admin")
def mentor_status(mentor_id):
    status = text(body(), "status")
    if status not in ("approved", "rejected") or not ObjectId.is_valid(mentor_id):
        fail(400, "Invalid request")
    result = db().users.update_one({"_id": ObjectId(mentor_id), "role": "mentor"}, {"$set": {"status": status}})
    if not result.matched_count:
        fail(404, "Mentor not found")
    return jsonify(ok=True)


@api_bp.get("/mentors")
@login_required()
def verified_mentors():
    found = db().users.find({"role": "mentor", "status": "approved"})
    mine = {x["mentorId"]: x["status"] for x in db().requests.find({"studentId": g.user["_id"]})}
    return jsonify([{**mentor_card(u), "connection": mine.get(u["_id"], "")} for u in found])


def own_file(collection, item_id):
    doc = db()[collection].find_one({"_id": ObjectId(item_id), "userId": g.user["_id"]}) if ObjectId.is_valid(item_id) else None
    if not doc:
        fail(404, "Not found")
    return Response(bytes(doc["content"]), mimetype=doc["mime"],
                    headers={"Content-Disposition": "inline", "X-Content-Type-Options": "nosniff"})


def listing(collection, fields, owner=None):
    found = db()[collection].find({"userId": owner or g.user["_id"]}, {"content": 0})
    return [{"id": str(d["_id"]), **{f: d.get(f, "") for f in fields}} for d in found]


@api_bp.put("/career-goal")
@login_required("student")
def save_goal():
    goal = text(body(), "goal")
    if goal not in GOALS:
        fail(400, "Choose a career goal from the list")
    db().users.update_one({"_id": g.user["_id"]}, {"$set": {"careerGoal": goal}})
    return jsonify(public(db().users.find_one({"_id": g.user["_id"]}), True))


@api_bp.route("/career-chat", methods=["GET", "POST", "DELETE"])
@login_required("student")
def career_chat():
    goal = g.user.get("careerGoal")
    if not goal:
        fail(400, "Choose a career goal first")
    if request.args.get("goal", goal) != goal:
        fail(409, "Your career goal has changed. Refresh this page.")
    chats = db().career_chats
    thread = {"_id": f"{g.user['_id']}:{goal}"}
    if request.method == "DELETE":
        chats.delete_one(thread)
        return jsonify(ok=True)
    history = (chats.find_one(thread) or {}).get("turns", [])
    if request.method == "GET":
        return jsonify(turns=history, provider=provider())
    message = text(body(), "message")
    if not 1 <= len(message) <= 1000:
        fail(400, "Write a message between 1 and 1,000 characters")
    turn = answer(g.user, message, history)
    chats.update_one(thread, {"$push": {"turns": {"$each": [turn], "$slice": -12}}}, upsert=True)
    return jsonify(turn)


def check_assessment(category):
    goal = g.user.get("careerGoal")
    allowed = GOALS[goal][0] if goal else GENERAL
    if category not in allowed:
        fail(404, "This assessment is not part of your current path")


@api_bp.get("/assessment/<category>")
@login_required("student")
def assessment(category):
    check_assessment(category)
    return jsonify([{"q": q, "options": o} for q, o, _ in QUESTIONS[category]])


@api_bp.post("/assessment/<category>/start")
@login_required("student")
def start_assessment(category):
    from ..services.assessments import prepare
    check_assessment(category)
    uid, goal = g.user["_id"], g.user.get("careerGoal")
    latest = db().skill_history.find_one({"user":uid, "category":category}, sort=[("_id",-1)])
    latest = latest or g.user.get("assessments",{}).get(category,{})
    avoid = recent(db(),uid,category)
    for previous in db().skill_history.find({"user":uid,"category":category},{"details.q":1}).sort("_id",-1):
        avoid.extend(item["q"] for item in previous["details"])
    avoid = list(dict.fromkeys(avoid))
    for _ in range(2):
        items, source = prepare(category,goal,latest,avoid)
        if source != "Gemini" or (items and reserve(db(),uid,category,[item[0] for item in items],avoid)):
            break
    else:
        fail(503, "Gemini could not create a fresh set. Check your API key or quota and try again.")
    key = {"user":uid,"category":category,"goal":goal}
    token = secrets.token_hex(16)
    db().skill_sessions.replace_one({"_id":f"{uid}:{category}"},dict(**key,token=token,items=items,source=source),upsert=True)
    return jsonify(token=token, source=source, questions=[dict(q=q, options=o) for q,o,_,_ in items])


@api_bp.get("/assessment-history")
@login_required("student")
def assessment_history():
    query = {"user":g.user["_id"]}
    before = request.args.get("before")
    if before and ObjectId.is_valid(before):
        query["_id"] = {"$lt": ObjectId(before)}
    rows = list(db().skill_history.find(query, {"user":0}).sort("_id",-1).limit(11))
    for row in rows:
        row["id"] = str(row.pop("_id"))
    return jsonify(rows=rows[:10], more=len(rows)>10)


@api_bp.post("/assessment/<category>")
@login_required("student")
def submit_assessment(category):
    from ..services.questions import CATEGORIES
    check_assessment(category)
    data, uid, goal = body(), g.user["_id"], g.user.get("careerGoal")
    answers = data.get("answers")
    active = {"_id":f"{uid}:{category}"}
    quiz = db().skill_sessions.find_one(active)
    if quiz or "token" in data:
        if not quiz or quiz["token"] != text(data,"token") or quiz["goal"] != goal:
            fail(409, "Assessment changed. Start a new assessment.")
        items, source = quiz["items"], quiz["source"]
    else:
        items = [(*question,topic) for question,topic in zip(QUESTIONS[category],TOPICS[category])]
        source = "Practice bank"
    if (not isinstance(answers, list) or len(answers) != len(items)
            or any(type(a) is not int or not 0 <= a < len(item[1]) for a,item in zip(answers,items))):
        fail(400, "Answer every question")
    if quiz and not db().skill_sessions.delete_one({**active,"token":quiz["token"]}).deleted_count:
        fail(409, "Assessment already submitted.")
    review = [topic for a, (_, _, right, topic) in zip(answers, items) if a != right]
    details = [dict(q=q, selected=options[a], correct=options[right], passed=a==right, topic=topic)
               for a,(q,options,right,topic) in zip(answers,items)]
    result = {"score": round(100 * (len(items) - len(review)) / len(items)), "at": now(), "review": review}
    db().skill_history.insert_one(dict(user=uid,goal=goal,category=category,skill=CATEGORIES[category],
                                      source=source,details=details,**result))
    db().users.update_one({"_id":uid}, {"$set": {f"assessments.{category}":result}})
    return jsonify(public(db().users.find_one({"_id":uid}), True))


@api_bp.put("/mentor/photo")
@login_required("mentor")
def mentor_photo():
    photo = text(body(),"photo")
    if not valid_photo(photo):
        fail(400,"Choose a valid profile photo.")
    db().users.update_one({"_id":g.user["_id"]}, {"$set":{"photo":photo}})
    return jsonify(public({**g.user,"photo":photo},True))


@api_bp.get("/portfolio")
@login_required("student")
def portfolio():
    return jsonify(projects=listing("projects", ("title", "description", "tech", "github")),
                   certificates=listing("certificates", ("name",)))


@api_bp.post("/projects")
@login_required("student")
def add_project():
    data = body()
    project = {"title": text(data, "title")[:100], "description": text(data, "description")[:500],
               "tech": text(data, "tech")[:100], "github": text(data, "github")[:200]}
    if not all(project.values()) or not project["github"].startswith("https://github.com/"):
        fail(400, "Fill every field; the link must start with https://github.com/")
    db().projects.insert_one({"userId": g.user["_id"], **project})
    db().users.update_one({"_id": g.user["_id"]}, {"$inc": {"projectCount": 1}})
    return jsonify(ok=True)


@api_bp.post("/certificates")
@login_required("student")
def add_certificate():
    name = text(request.form, "name")[:100]
    if not name:
        fail(400, "Enter the certificate name")
    db().certificates.insert_one({"userId": g.user["_id"], "name": name, **read_file()})
    db().users.update_one({"_id": g.user["_id"]}, {"$inc": {"certCount": 1}})
    return jsonify(ok=True)


@api_bp.get("/certificates/<item_id>/file")
@login_required("student")
def certificate_file(item_id):
    return own_file("certificates", item_id)


@api_bp.delete("/portfolio/<kind>/<item_id>")
@login_required("student")
def remove_item(kind, item_id):
    if kind not in ("projects", "certificates") or not ObjectId.is_valid(item_id):
        fail(404, "Not found")
    if db()[kind].delete_one({"_id": ObjectId(item_id), "userId": g.user["_id"]}).deleted_count:
        db().users.update_one({"_id": g.user["_id"]}, {"$inc": {"projectCount" if kind == "projects" else "certCount": -1}})
    return jsonify(ok=True)


@api_bp.post("/mentors/<mentor_id>/connect")
@login_required("student")
def connect(mentor_id):
    found = ObjectId.is_valid(mentor_id) and db().users.find_one(
        {"_id": ObjectId(mentor_id), "role": "mentor", "status": "approved"})
    if not found:
        fail(404, "Mentor not found")
    db().requests.update_one({"studentId": g.user["_id"], "mentorId": found["_id"]},
                             {"$setOnInsert": {"status": "pending", "at": now()}}, upsert=True)
    return jsonify(ok=True)


@api_bp.get("/requests")
@login_required("mentor")
def mentor_requests():
    out = []
    for r in db().requests.find({"mentorId": g.user["_id"]}):
        student = db().users.find_one({"_id": r["studentId"]})
        if student:
            out.append({"id": str(r["_id"]), "student": student["name"], "status": r["status"]})
    return jsonify(out)


@api_bp.put("/requests/<req_id>")
@login_required("mentor")
def answer_request(req_id):
    status = text(body(), "status")
    if status not in ("accepted", "rejected") or not ObjectId.is_valid(req_id):
        fail(400, "Invalid request")
    if not db().requests.update_one({"_id": ObjectId(req_id), "mentorId": g.user["_id"]}, {"$set": {"status": status}}).matched_count:
        fail(404, "Request not found")
    return jsonify(ok=True)


@api_bp.get("/announcements")
@login_required()
def announcements():
    query = {"mentorId": {"$exists": False}}
    if g.user["role"] == "student":
        mentors = [x["mentorId"] for x in db().requests.find({"studentId": g.user["_id"], "status": "accepted"})]
        query = {"$or": [query, {"mentorId": {"$in": mentors}}]}
    found = db().announcements.find(query).sort("at", -1).limit(10)
    return jsonify([{"text": a["text"], "at": a["at"], "by": a.get("by", "")} for a in found])


@api_bp.post("/admin/announcements")
@login_required("admin")
def announce():
    message = text(body(), "text")[:500]
    if not message:
        fail(400, "Write the announcement")
    db().announcements.insert_one({"text": message, "at": now()})
    return jsonify(ok=True)


FEEDBACK_TYPES = ("Academic Improvement", "Skill Improvement", "Career Guidance", "General")


@api_bp.after_request
def record_progress(response):
    user = g.get("user")
    if (request.method != "GET" and request.endpoint != "api.career_chat"
            and response.status_code == 200 and user and user["role"] == "student"):
        try:
            fresh = db().users.find_one({"_id": user["_id"]})
            p = fresh.get("profile", {})
            entry = {"at": now(), "goal": fresh.get("careerGoal"), "score": readiness(fresh)["score"], "cgpa": p.get("cgpa"), "attendance": p.get("attendance")}
            last = (fresh.get("history") or [None])[-1]
            if not last or any(last.get(k) != entry[k] for k in ("score", "cgpa", "attendance", "goal")):
                db().users.update_one({"_id": user["_id"]}, {"$push": {"history": {"$each": [entry], "$slice": -50}}})
        except SQLiteStoreError:
            pass
    return response


@api_bp.put("/semesters")
@login_required("student")
def save_semester():
    data = body()
    try:
        number, sgpa, attendance = int(data["semester"]), float(data["sgpa"]), float(data["attendance"])
        valid = 1 <= number <= 12 and 0 <= sgpa <= 10 and 0 <= attendance <= 100
    except (KeyError, TypeError, ValueError, OverflowError):
        valid = False
    if not valid or not (math.isfinite(sgpa) and math.isfinite(attendance)):
        fail(400, "Semester 1-12, SGPA 0-10 and attendance 0-100 are required")
    db().users.update_one({"_id": g.user["_id"]}, {"$set": {f"semesters.{number}": {"sgpa": sgpa, "attendance": attendance}}})
    return jsonify(public(db().users.find_one({"_id": g.user["_id"]}), True))


@api_bp.put("/mentor/profile")
@login_required("mentor")
def save_mentor_profile():
    data = body()
    name, phone = text(data, "name")[:80], text(data, "phone")
    try:
        years = float(data["experience"])
    except (KeyError, TypeError, ValueError):
        years = -1
    if not name or not (phone.isdigit() and len(phone) == 10) or not 0 <= years <= 60:
        fail(400, "Enter name, a 10 digit mobile and experience 0-60 years")
    update = {"name": name, "phone": phone, "mentorProfile": {
        "qualification": text(data, "qualification")[:100], "expertise": text(data, "expertise")[:100], "experience": years}}
    db().users.update_one({"_id": g.user["_id"]}, {"$set": update})
    return jsonify(public({**g.user, **update}, True))


@api_bp.post("/mentor/announcements")
@login_required("mentor")
def mentor_announce():
    message = text(body(), "text")[:500]
    if not message:
        fail(400, "Write the announcement")
    db().announcements.insert_one({"text": message, "at": now(), "mentorId": g.user["_id"], "by": g.user["name"]})
    return jsonify(ok=True)


def peer(other_id):
    if not ObjectId.is_valid(other_id):
        fail(404, "Not found")
    oid = ObjectId(other_id)
    pair = {"studentId": g.user["_id"], "mentorId": oid} if g.user["role"] == "student" else {"studentId": oid, "mentorId": g.user["_id"]}
    if not db().requests.find_one({**pair, "status": "accepted"}):
        fail(403, "You are not connected")
    return oid


@api_bp.get("/messages/<other_id>")
@login_required()
def get_messages(other_id):
    oid, me_id = peer(other_id), g.user["_id"]
    found = db().messages.find({"$or": [{"from": me_id, "to": oid}, {"from": oid, "to": me_id}]}).sort("at", 1)
    return jsonify([{"mine": m["from"] == me_id, "text": m["text"], "at": m["at"]} for m in found])


@api_bp.post("/messages/<other_id>")
@login_required()
def send_message(other_id):
    oid, message = peer(other_id), text(body(), "text")[:500]
    if not message:
        fail(400, "Write a message")
    db().messages.insert_one({"from": g.user["_id"], "to": oid, "text": message, "at": now()})
    return jsonify(ok=True)


ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def new_code():
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(6))
        if not db().classrooms.find_one({"code": code}):
            return code


def name_of(user_id):
    found = db().users.find_one({"_id": user_id})
    return found["name"] if found else ""


def mentor_card(u):
    return {"id": str(u["_id"]), "name": u["name"], "email": u["email"],
            "photo": u.get("photo", ""), **u.get("mentorProfile", {})}


@api_bp.get("/my-classrooms")
@login_required("student")
def my_classrooms():
    ids = db().joins.distinct("classroomId", {"studentId": g.user["_id"], "status": "approved"})
    return jsonify([{"id": str(r["_id"]), "name": r["name"], "mentor": name_of(r["mentorId"])}
                    for r in db().classrooms.find({"_id": {"$in": ids}})])


@api_bp.post("/classrooms/join")
@login_required("student")
def join_classroom():
    room = db().classrooms.find_one({"code": text(body(), "code").upper()})
    if not room:
        fail(404, "Invalid classroom code")
    sid = g.user["_id"]
    db().joins.update_one({"classroomId": room["_id"], "studentId": sid},
                          {"$set": {"status": "approved"}, "$setOnInsert": {"at": now()}}, upsert=True)
    db().requests.update_one({"studentId": sid, "mentorId": room["mentorId"]},
                             {"$set": {"status": "accepted"}, "$setOnInsert": {"at": now()}}, upsert=True)
    return jsonify(id=str(room["_id"]))


@api_bp.get("/classrooms")
@login_required("mentor")
def mentor_classrooms():
    return jsonify([{"id": str(r["_id"]), "name": r["name"], "code": r["code"]}
                    for r in db().classrooms.find({"mentorId": g.user["_id"]})])


def classroom(room_id):
    room = db().classrooms.find_one({"_id": ObjectId(room_id)}) if ObjectId.is_valid(room_id) else None
    if not room:
        fail(404, "Classroom not found")
    uid = g.user["_id"]
    if g.user["role"] == "mentor" and g.user.get("status") == "approved" and room["mentorId"] == uid:
        return room
    if g.user["role"] == "student" and db().joins.find_one(
            {"classroomId": room["_id"], "studentId": uid, "status": "approved"}):
        return room
    fail(403, "Join this classroom first")


@api_bp.get("/classrooms/<room_id>")
@login_required()
def room_details(room_id):
    room = classroom(room_id)
    rid = room["_id"]
    ids = db().joins.distinct("studentId", {"classroomId": rid, "status": "approved"})
    scores = {}
    for attempt in db().attempts.find({"room": rid}):
        sid = attempt["student"]
        scores[sid] = scores.get(sid, 0) + int(attempt["correct"])
    from .exams import result
    papers = {t["_id"]: t for t in db().quizzes.find({"room":rid}, {"pdf":0})}
    for row in db().sittings.find({"room":rid}):
        mark = result(row, papers[row["test"]])
        sid = row["student"]
        scores[sid] = scores.get(sid,0) + (mark or 0)
    members = [{"name": u["name"], "photo": u.get("photo", ""), "points": scores.get(u["_id"], 0),
                "me": u["_id"] == g.user["_id"]} for u in db().users.find({"_id": {"$in": ids}})]
    members.sort(key=lambda x: (-x["points"], x["name"]))
    tests = [{"id":str(t["_id"]), "title":t["title"]} for t in papers.values()]
    return jsonify(mentor=mentor_card(db().users.find_one({"_id": room["mentorId"]})),
                   members=members, tests=tests, materials=room.get("materials", []))


@api_bp.post("/classrooms")
@login_required("mentor")
def create_room():
    name = text(body(), "name")[:60]
    if not name:
        fail(400, "Enter a classroom name")
    room = {"mentorId": g.user["_id"], "name": name, "code": new_code(), "at": now()}
    db().classrooms.insert_one(room)
    return jsonify(id=str(room["_id"]), name=name, code=room["code"])


@api_bp.put("/resume")
@login_required("student")
def save_resume():
    data = body()
    limits = (("targetRole", 80), ("linkedin", 200), ("skills", 300), ("achievements", 800), ("summary", 600))
    resume = {key: text(data, key)[:size] for key, size in limits}
    if resume["linkedin"] and not resume["linkedin"].startswith("https://"):
        fail(400, "The LinkedIn link must start with https://")
    db().users.update_one({"_id": g.user["_id"]}, {"$set": {"resume": resume}})
    return jsonify(public(db().users.find_one({"_id": g.user["_id"]}), True))


@api_bp.route("/interview", methods=["GET", "PUT", "POST"])
@login_required("student")
def interview():
    from ..services.interview import questions, review, opening
    goal = g.user.get("careerGoal")
    if goal not in GOALS or request.args.get("goal") != goal:
        fail(409, "Choose your current career goal and refresh.")
    key = {"_id": f"{g.user['_id']}:{goal}"}
    sessions = db().interviews
    plan = questions(goal)
    uid = g.user["_id"]
    use_gemini = provider() == "gemini"
    session = sessions.find_one(key, {"_id": 0})
    if request.method == "PUT":
        if session and session["question"]:
            fail(409, "An interview is already active. Reload to continue.")
        first = plan[0]
        if use_gemini:
            avoid = recent(db(),uid,goal)
            if session:
                for record in (session,session.get("last",{})):
                    avoid.extend(t["question"] for t in record.get("turns",[]))
            for _ in range(2):
                first = opening(goal,avoid)
                if first and reserve(db(),uid,goal,[first],avoid):
                    break
            else:
                fail(503,"Gemini could not create a new opening question. Check your API key or quota and retry.")
        fresh = dict(version=secrets.token_hex(12), turns=[], question=first, started=now(),
                     source="gemini" if use_gemini else "guide")
        if session:
            fresh["last"] = dict(turns=session["turns"], completed=session.get("completed"))
            if not sessions.replace_one({**key, "version":session["version"]}, fresh).matched_count:
                fail(409, "Interview changed. Reload to continue.")
        else:
            sessions.update_one(key, {"$setOnInsert":fresh}, upsert=True)
        session = sessions.find_one(key, {"_id": 0})
    if request.method == "POST":
        data = body()
        reply = text(data, "answer")
        if not reply or len(reply) > 1500:
            fail(400, "Enter an answer of up to 1500 characters.")
        if not session or not session["question"] or session["version"] != text(data, "version"):
            fail(409, "Interview changed. Reopen AI Interview to continue.")
        index = len(session["turns"]) + 1
        upcoming = plan[index] if index < len(plan) else None
        earlier = [turn["question"] for turn in session["turns"]]
        if use_gemini and upcoming:
            earlier.extend(recent(db(),uid,goal))
            earlier.extend(t["question"] for t in session.get("last",{}).get("turns",[]))
            earlier = list(dict.fromkeys(earlier))
            for _ in range(2):
                feedback, candidate, mode, source = review(goal,session["question"],reply,upcoming,index,earlier)
                if source == "gemini" and reserve(db(),uid,goal,[candidate],earlier+[session["question"]]):
                    upcoming = candidate
                    break
            else:
                fail(503,"Gemini could not generate a fresh question. Your answer is still here. Retry submission.")
        else:
            feedback, upcoming, mode, source = review(goal,session["question"],reply,upcoming,index,earlier)
        session["turns"].append(dict(question=session["question"], answer=reply, feedback=feedback, mode=mode,
                                     source=session.get("source", "guide")))
        session["source"] = source
        if not upcoming:
            session["completed"] = now()
        session.update(question=upcoming, version=secrets.token_hex(12))
        if not sessions.replace_one({**key, "version": data["version"]}, session).matched_count:
            fail(409, "Interview changed. Reopen AI Interview to continue.")
    return jsonify(session=session, total=len(plan), provider=provider())
