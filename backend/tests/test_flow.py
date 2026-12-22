import io

from werkzeug.security import generate_password_hash

from app import create_app


def test_student_and_mentor_flow():
    app = create_app({"SQLITE_PATH": ":memory:"})
    c = app.test_client()
    base = {"name": "A", "password": "password123"}
    student = c.post("/api/register", json={**base, "email": "s@x.com", "role": "student"}).get_json()
    mentor_form = {**base, "email": "m@x.com", "role": "mentor", "docType": "Appointment Letter"}
    assert c.post("/api/register", data=mentor_form).status_code == 400
    bad = (io.BytesIO(b"not an image"), "x.png")
    assert c.post("/api/register", data={**mentor_form, "document": bad}).status_code == 400
    good = (io.BytesIO(b"\x89PNG" + b"0" * 50), "id.png")
    mentor = c.post("/api/register", data={**mentor_form, "document": good}).get_json()
    users = app.extensions["sqlite"].database().users
    users.insert_one({"name": "Admin", "email": "a@x.com", "role": "admin",
                      "password": generate_password_hash("password123")})
    admin = c.post("/api/login", json={"email": "a@x.com", "password": "password123"}).get_json()
    s, m, a = ({"Authorization": f"Bearer {x['token']}"} for x in (student, mentor, admin))

    profile = {"cgpa": 8, "attendance": 80}
    assert c.put("/api/profile", json=profile, headers=s).get_json()["readiness"]["score"] == 32
    assert c.get("/api/students", headers=s).status_code == 403
    assert c.get("/api/students", headers=m).status_code == 403
    assert c.get("/api/mentors", headers=s).get_json() == []

    listed = [u for u in c.get("/api/admin/users", headers=a).get_json() if u["role"] == "mentor"][0]
    assert listed["status"] == "pending"
    assert c.get(f"/api/admin/documents/{listed['docId']}", headers=a).mimetype == "image/png"
    assert c.get(f"/api/admin/documents/{listed['docId']}", headers=m).status_code == 403
    assert c.put(f"/api/admin/mentors/{listed['id']}/status", json={"status": "approved"}, headers=a).status_code == 200

    assert len(c.get("/api/mentors", headers=s).get_json()) == 1
    url = f"/api/students/{student['user']['id']}/feedback"
    assert c.put(url, json={"feedback": "Good"}, headers=m).status_code == 404
    c.post(f"/api/mentors/{mentor['user']['id']}/connect", headers=s)
    req = c.get("/api/requests", headers=m).get_json()[0]
    assert c.put(f"/api/requests/{req['id']}", json={"status": "accepted"}, headers=m).status_code == 200
    assert len(c.get("/api/students", headers=m).get_json()) == 1
    assert c.get("/api/students", headers=m).get_json()[0]["history"]
    assert c.put(url, json={"feedback": "Good", "category": "Career Guidance"}, headers=m).status_code == 200
    assert c.get("/api/me", headers=s).get_json()["feedbackHistory"][0]["category"] == "Career Guidance"
    assert c.post(f"/api/messages/{mentor['user']['id']}", json={"text": "Hi sir"}, headers=s).status_code == 200
    assert c.get(f"/api/messages/{student['user']['id']}", headers=m).get_json()[0]["text"] == "Hi sir"
    assert c.post("/api/mentor/announcements", json={"text": "Test on Friday"}, headers=m).status_code == 200
    assert c.get("/api/announcements", headers=s).get_json()[0]["by"] == "A"
    assert c.get(f"/api/students/{student['user']['id']}/portfolio", headers=m).get_json()["projects"] == []
    mp = {"name": "Prof", "phone": "9876543210", "qualification": "PhD", "expertise": "AI", "experience": 5}
    assert c.put("/api/mentor/profile", json=mp, headers=m).get_json()["mentorProfile"]["expertise"] == "AI"
    sem = {"semester": 1, "sgpa": 8.2, "attendance": 88}
    assert c.put("/api/semesters", json=sem, headers=s).get_json()["semesters"]["1"]["sgpa"] == 8.2
    assert c.put("/api/semesters", json={**sem, "sgpa": 11}, headers=s).status_code == 400
    assert c.get("/api/me", headers=s).get_json()["feedback"] == "Good"
    assert c.post("/api/login", json={"email": "s@x.com", "password": "wrong"}).status_code == 401


def test_student_details():
    import base64

    app = create_app({"SQLITE_PATH": ":memory:"})
    c = app.test_client()
    st = c.post("/api/register", json={"name": "A", "password": "password123", "email": "s@x.com", "role": "student"}).get_json()
    h = {"Authorization": f"Bearer {st['token']}"}
    d = {"name": "Shlok", "phone": "9876543210", "college": "X University", "course": "MCA", "semester": 3,
         "highest": "Post Graduation", "tenthPercent": 80, "twelfthPercent": 75, "twelfthSubjects": "PCM",
         "gradCourse": "BCA", "gradSubjects": "Maths, CS", "currentEducation": "MCA 2nd year"}
    assert c.put("/api/profile/details", json={**d, "gradCourse": ""}, headers=h).status_code == 400
    photo = "data:image/jpeg;base64," + base64.b64encode(b"\xff\xd8\xff" + b"0" * 20).decode()
    out = c.put("/api/profile/details", json={**d, "photo": photo}, headers=h).get_json()
    assert out["details"]["gradCourse"] == "BCA" and out["photo"] == photo and out["name"] == "Shlok"
    assert c.put("/api/profile/details", json={**d, "photo": "data:image/png;base64,AAAA"}, headers=h).status_code == 400
    assert c.get("/api/me", headers=h).get_json()["details"]["highest"] == "Post Graduation"


def test_resume():
    app = create_app({"SQLITE_PATH": ":memory:"})
    c = app.test_client()
    st = c.post("/api/register", json={"name": "A", "password": "password123", "email": "s@x.com", "role": "student"}).get_json()
    h = {"Authorization": f"Bearer {st['token']}"}
    assert c.put("/api/resume", json={"targetRole": "Data Analyst", "linkedin": "http://x"}, headers=h).status_code == 400
    ok = {"targetRole": "Data Analyst", "skills": "SQL, Python", "linkedin": "https://linkedin.com/in/x", "summary": "Hi", "achievements": "Won hackathon"}
    assert c.put("/api/resume", json=ok, headers=h).get_json()["resume"]["targetRole"] == "Data Analyst"
    assert c.get("/api/me", headers=h).get_json()["resume"]["achievements"] == "Won hackathon"


def test_assessment_and_portfolio():
    import io

    app = create_app({"SQLITE_PATH": ":memory:"})
    c = app.test_client()
    st = c.post("/api/register", json={"name": "A", "password": "password123", "email": "s@x.com", "role": "student"}).get_json()
    h = {"Authorization": f"Bearer {st['token']}"}
    assert len(c.get("/api/assessment/aptitude", headers=h).get_json()) == 4
    assert c.post("/api/assessment/aptitude", json={"answers": [1]}, headers=h).status_code == 400
    out = c.post("/api/assessment/aptitude", json={"answers": [3, 2, 0, 2]}, headers=h).get_json()
    assert out["assessments"]["aptitude"]["score"] == 100 and out["readiness"]["roles"]
    project = {"title": "T", "description": "D", "tech": "Python", "github": "https://github.com/a/b"}
    assert c.post("/api/projects", json={**project, "github": "http://x.com"}, headers=h).status_code == 400
    assert c.post("/api/projects", json=project, headers=h).status_code == 200
    pdf = (io.BytesIO(b"%PDF-1" + b"0" * 20), "c.pdf")
    assert c.post("/api/certificates", data={"name": "AWS", "document": pdf}, headers=h).status_code == 200
    me = c.get("/api/me", headers=h).get_json()
    assert me["projectCount"] == 1 and me["certCount"] == 1 and me["readiness"]["score"] == 19
    items = c.get("/api/portfolio", headers=h).get_json()
    assert c.get(f"/api/certificates/{items['certificates'][0]['id']}/file", headers=h).mimetype == "application/pdf"
    c.delete(f"/api/portfolio/projects/{items['projects'][0]['id']}", headers=h)
    assert c.get("/api/me", headers=h).get_json()["projectCount"] == 0


def test_classroom_flow():
    app = create_app({"SQLITE_PATH": ":memory:"})
    app.extensions["sqlite"].database().users.insert_one(
        {"name": "Prof", "email": "m@x.com", "role": "mentor", "status": "approved",
         "password": generate_password_hash("password123")})
    c = app.test_client()
    st = c.post("/api/register", json={"name": "A", "password": "password123", "email": "s@x.com", "role": "student"}).get_json()
    mt = c.post("/api/login", json={"email": "m@x.com", "password": "password123"}).get_json()
    s, m = ({"Authorization": f"Bearer {x['token']}"} for x in (st, mt))
    room = c.post("/api/classrooms", json={"name": "Batch A"}, headers=m).get_json()
    path = "/api/classrooms/" + room["id"]
    assert c.get(path, headers=s).status_code == 403
    assert len(room["code"]) == 6
    assert c.post("/api/classrooms/join", json={"code": "WRONG1"}, headers=s).status_code == 404
    assert c.post("/api/classrooms/join", json={"code": room["code"].lower()}, headers=s).status_code == 200
    assert c.get("/api/my-classrooms", headers=s).get_json()[0]["id"] == room["id"]
    assert len(c.get("/api/students", headers=m).get_json()) == 1
    import time
    quiz = dict(start=int(time.time()), minutes=10, title="Math", question="2+2", answer="4")
    assert c.post(path+"/papers", data=quiz, headers=s).status_code == 403
    assert c.post(path+"/papers", data=quiz, headers=m).status_code == 200
    assert c.post(path+"/resources", data=dict(title="Notes", notes="Read this"), headers=m).status_code == 200
    detail = c.get(path, headers=s).get_json()
    assert detail["materials"][0]["notes"] == "Read this"
    test = detail["tests"][0]
    assert "answer" not in test
    base = path+"/papers/"+test["id"]
    assert c.post(base+"/start",headers=s).json["question"] == "2+2"
    for status in (200,409):
        assert c.post(base+"/finish",json={"answer":"4"},headers=s).status_code == status
    assert c.get(path, headers=m).get_json()["members"][0]["points"] == 1
    made = c.post("/api/classrooms", json={"name": "Batch B"}, headers=m).get_json()
    assert len(made["code"]) == 6 and c.post("/api/classrooms", json={"name": ""}, headers=m).status_code == 400
    assert c.post("/api/classrooms/join", json={"code": made["code"]}, headers=s).status_code == 200

    from unittest.mock import patch
    with patch("app.routes.exams.time", return_value=1000):
        quiz.update(start=1100, minutes=5, title="Scheduled")
        assert c.post(path+"/papers", data=quiz, headers=m).status_code == 200
        test = c.get(path+"/papers",headers=s).json["items"][0]
        assert "question" not in test
        timed = path+"/papers/"+test["id"]
        assert c.post(timed+"/start",headers=s).status_code == 409
    with patch("app.routes.exams.time", return_value=1190):
        assert c.post(timed+"/start",headers=s).json["end"] == 1400
        for event in ("hidden", "hidden", "exit"):
            assert c.post(timed+"/"+event,headers=s).status_code == 200
        assert c.post(timed+"/save",json={"answer":"4"},headers=s).status_code == 200
        row = c.get(path+"/papers",headers=m).json["items"][0]["rows"][0]
        assert row["switches"] == 2 and row["exits"] == 1
        assert row["answer"] == ""
    with patch("app.routes.exams.time", return_value=1401):
        assert c.post(timed+"/finish",json={"answer":"5"},headers=s).status_code == 409
        row = c.get(path+"/papers",headers=m).json["items"][0]["rows"][0]
        assert row["done"] and row["mark"] == 1 and row["answer"] == "4"
