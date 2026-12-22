import base64
from pathlib import Path
from werkzeug.security import generate_password_hash
from app.routes.api import now


def seed(db):
    ids = []
    for name, photo, subject, years in [
        ("Arjun Mehta", 52, "Python & algorithms", 8),
        ("Nisha Rao", 68, "Data analytics", 6),
        ("Kabir Shah", 32, "", 0),
        ("Ananya Verma", 44, "", 0),
        ("Rohan Gupta", 22, "", 0),
        ("Priya Singh", 25, "", 0),
        ("Aman Joshi", 35, "", 0),
    ]:
        raw = (Path(__file__).parent / "demo" / f"{photo}.jpg").read_bytes()
        user = dict(name=name, email=name.split()[0].lower()+"@example.com",
                    password=generate_password_hash("Pulse1234"), profile={},
                    photo="data:image/jpeg;base64,"+base64.b64encode(raw).decode())
        if subject:
            user.update(role="mentor", status="approved", mentorProfile=dict(
                expertise=subject, qualification="M.Tech" if years == 8 else "M.Sc", experience=years))
        else:
            user.update(role="student", profile=dict(cgpa={32:8.4,44:9.1,22:8.7,25:9.3,35:7.9}[photo], attendance=92))
        ids.append(db.users.insert_one(user).inserted_id)
    mentor = ids[0]
    room = db.classrooms.insert_one(dict(name="Python Foundations", code="PY2026", mentorId=mentor,
        at=now(), materials=[dict(title="Working with lists", notes="Use len(items) to count entries. "
        "Indexing starts at zero. Try printing items[0] and items[-1] for a non-empty list.",
        url="https://docs.python.org/3/tutorial/introduction.html#lists")])).inserted_id
    for title, question, answer in [("List length", "What does len([4, 6, 8]) return?", "3"),
                                    ("Indexing", "What is the first index of a Python list?", "0")]:
        test = db.quizzes.insert_one(dict(room=room, title=title, question=question, answer=answer)).inserted_id
    for sid in ids[2:]:
        db.joins.insert_one(dict(studentId=sid, classroomId=room, status="approved", at=now()))
        db.requests.insert_one(dict(studentId=sid, mentorId=mentor, status="accepted", at=now()))
        db.messages.insert_one({"from": mentor, "to": sid, "at": now(), "text":
            "Welcome to Python Foundations! Try the list length test after reading the notes."})
    sid = ids[3]
    db.attempts.insert_one(dict(_id=f"{test}:{sid}", room=room, student=sid, test=test, correct=True))
    db.users.insert_one(dict(name="Demo Admin", role="admin", email="admin@example.com",
                             password=generate_password_hash("AdminPulse123"), profile={}))
