from types import SimpleNamespace
from unittest.mock import patch

import pytest
from openai import OpenAIError

from app import create_app
from app.services.careers import GOALS
from app.services.questions import CATEGORIES, PRACTICE, QUESTIONS, TOPICS
from app.services.readiness import readiness


def register(client, email="student@example.com"):
    session = client.post("/api/register", json={
        "name": "Test Student", "role": "student", "email": email, "password": "password123",
    }).get_json()
    return {"Authorization": f"Bearer {session['token']}"}


@pytest.fixture
def student():
    app = create_app({"SQLITE_PATH": ":memory:", "TESTING": True, "GEMINI_API_KEY": "", "OPENAI_API_KEY": "", "LOCAL_MODEL": ""})
    client = app.test_client()
    return client, register(client)


def choose(c, h, goal="Software Developer"):
    result = c.put("/api/career-goal", headers=h, json={"goal": goal})
    assert result.status_code == 200
    assert result.json["careerGoal"] == goal
    return result.json


def submit(c, h, skill, answers):
    result = c.post("/api/assessment/" + skill, headers=h, json={"answers": answers})
    assert result.status_code == 200
    return result.json["readiness"]


def chat(c, h, message):
    result = c.post("/api/career-chat", headers=h, json={"message": message})
    assert result.status_code == 200
    return result.json


def test_catalog_and_every_assessment(student):
    c, h = student
    seen = set()
    for goal, (weights, project) in GOALS.items():
        u = choose(c, h, goal)
        assert len(weights) == 4 and sum(weights.values()) == 100
        assert project and u["readiness"]["project"] == project
        assert [g["id"] for g in u["readiness"]["gaps"]] == list(weights)
        assert {entry["name"] for entry in u["careerGoals"]} == set(GOALS)
        for key in weights:
            seen.add(key)
            questions = c.get("/api/assessment/" + key, headers=h).json
            assert len(questions) == len(TOPICS[key]) == 4
            assert PRACTICE[key] and CATEGORIES[key]
            assert all(set(q) == {"q", "options"} and len(set(q["options"])) == 4 for q in questions)
            answers = [right for _, _, right in QUESTIONS[key]]
            score = submit(c, h, key, answers)
        assert score["score"] == 70 and score["completed"] == 4
        assert len(score["strengths"]) == 4 and not score["weaknesses"]
    assert seen == set(QUESTIONS) - {"technical"}


def test_goal_scores_gaps_retake_and_switch(student):
    c, h = student
    r = choose(c, h)["readiness"]
    assert r["score"] == 0 and not r["weaknesses"]
    assert all(g["gap"] is None and g["score"] is None for g in r["gaps"])
    r = submit(c, h, "coding", [1, 0, 2, 3])
    assert r["gaps"][0]["score"] == 50 and r["gaps"][0]["gap"] == 25
    assert r["gaps"][0]["review"] == ["Function returns", "Object-oriented programming"]
    assert r["weaknesses"] == ["Programming fundamentals"]
    assert r["score"] == 12
    r = submit(c, h, "coding", [1, 2, 0, 3])
    assert r["gaps"][0]["review"] == [] and r["weaknesses"] == []
    r = submit(c, h, "sql", [2, 0, 3, 1])
    other = choose(c, h, "Data Analyst")
    assert other["readiness"]["completed"] == 1 and other["readiness"]["score"] == round(.35 * 70)
    assert "Readiness score dropped recently" not in other["readiness"]["risk"]["indicators"]
    assert c.get("/api/me", headers=h).json["careerGoal"] == "Data Analyst"
    back = choose(c, h)
    assert back["readiness"]["score"] == r["score"]
    assert back["readiness"]["completed"] == 2
    assert c.get("/api/me", headers=h).json["history"][-1]["goal"] == "Software Developer"


def test_target_and_priority():
    user = {"careerGoal": "Software Developer", "profile": {"cgpa": 10, "attendance": 100},
            "projectCount": 4, "certCount": 3, "assessments": {
                "sql": {"score": 75}, "coding": {"score": 25}, "git": {"score": 0}, "dsa": {"score": 50}}}
    r = readiness(user)
    assert r["strengths"] == ["SQL & databases"]
    assert r["weaknesses"] == ["Programming fundamentals", "Git & collaboration", "Data structures & algorithms"]
    assert sum(x["max"] for x in r["breakdown"]) == 100
    user["assessments"] = dict.fromkeys(user["assessments"], {"score": 100})
    assert readiness(user)["score"] == 100


def test_input_checks_and_student_access(student):
    c, h = student
    assert c.get("/api/career-chat", headers=h).status_code == 400
    assert c.put("/api/career-goal", json={"goal": "unknown"}, headers=h).status_code == 400
    assert c.put("/api/career-goal", json={"goal": []}, headers=h).status_code == 400
    assert c.get("/api/career-chat").status_code == 401
    choose(c, h)
    assert c.get("/api/assessment/marketing", headers=h).status_code == 404
    assert c.post("/api/assessment/marketing", headers=h, json={"answers": [0]*4}).status_code == 404
    for answers in [None, [], [1, 2, 3, True], [4]*4, [0.5]*4, [-1]*4]:
        assert c.post("/api/assessment/sql", json={"answers": answers}, headers=h).status_code == 400
    for message in ["   ", "X"*1001, {"hello": 1}]:
        assert c.post("/api/career-chat", headers=h, json={"message": message}).status_code == 400
    assert c.get("/api/career-chat?goal=Data%20Analyst", headers=h).status_code == 409
    app = c.application
    app.extensions["sqlite"].database().users.update_one({}, {"$set": {"role": "mentor"}})
    assert c.get("/api/career-chat", headers=h).status_code == 403
    assert c.put("/api/career-goal", headers=h, json={"goal": "Software Developer"}).status_code == 403


def test_hinglish_chat_and_history_isolation(student):
    c, h = student
    choose(c, h)
    submit(c, h, "sql", [2, 0, 1, 2])
    result = chat(c, h, "Mujhe kon kon si skill improve karni hai?")
    assert result["mode"] == "local" and "SQL & databases" in result["reply"]
    assert "Null values" in result["reply"] and "50%" in result["reply"]
    assert "7-day plan" in chat(c, h, "Give me a 7-day plan")["reply"]
    assert "SQL" in chat(c, h, "Give me a practice task")["reply"]
    assert "readiness" in chat(c, h, "Explain my readiness score")["reply"]
    assert "library" in chat(c, h, "Suggest a project")["reply"]
    assert "mock interview" in chat(c, h, "Ask an interview question")["reply"]
    assert "turns" not in c.get("/api/me", headers=h).json
    second = register(c, "second@example.com")
    choose(c, second)
    assert c.get("/api/career-chat", headers=second).json["turns"] == []
    choose(c, h, "UI/UX Designer")
    assert c.get("/api/career-chat", headers=h).json["turns"] == []
    choose(c, h)
    assert len(c.get("/api/career-chat", headers=h).json["turns"]) == 6
    for i in range(14):
        chat(c, h, f"hello {i}")
    turns = c.get("/api/career-chat", headers=h).json["turns"]
    assert len(turns) == 12 and turns[0]["question"] == "hello 2"
    assert c.delete("/api/career-chat", headers=h).status_code == 200
    assert not c.get("/api/career-chat", headers=h).json["turns"]


def test_ai_context_and_fallback(student):
    c, h = student
    choose(c, h)
    chat(c, h, "Suggest a project")
    c.application.config.update(OPENAI_API_KEY="test-placeholder")
    with patch("app.services.coach.OpenAI") as client:
        generate = client.return_value.__enter__.return_value.chat.completions.create
        generate.return_value = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Build a book list."))])
        answer = chat(c, h, "How do I start?")
        assert answer["mode"] == "ai" and "book list" in answer["reply"]
        messages = generate.call_args.kwargs["messages"]
        assert "Software Developer" in messages[0]["content"] and "Programming fundamentals" in messages[0]["content"]
        assert "student@example.com" not in str(messages) and "Test Student" not in str(messages)
        assert messages[1]["content"] == "Suggest a project" and messages[-1]["content"] == "How do I start?"
        generate.side_effect = OpenAIError("service unavailable")
        assert chat(c, h, "Suggest a project")["mode"] == "local"


def test_qwen_and_exact_scores(student):
    c, h = student
    choose(c, h)
    with patch("app.services.coach.local_model.available", return_value=True), \
            patch("app.services.coach.local_model.generate", return_value="A loop repeats instructions.") as model:
        assert c.get("/api/career-chat", headers=h).json["provider"] == "qwen"
        assert chat(c, h, "What is a loop?")["mode"] == "qwen"
        assert chat(c, h, "Which skills should I improve?")["mode"] == "guide"
        assert chat(c, h, "Explain my readiness score")["mode"] == "guide"
        assert model.call_count == 1
        model.return_value = None
        assert chat(c, h, "Explain SQL joins")["mode"] == "local"


def test_gemini_gets_role_scores_and_recent_history(student):
    c, h = student
    choose(c, h)
    submit(c, h, "sql", [2, 0, 2, 3])
    c.application.config.update(GEMINI_API_KEY="mock-secret", OPENAI_API_KEY="other-provider")
    assert c.get("/api/career-chat", headers=h).json["provider"] == "gemini"
    with patch("app.services.gemini.httpx.post") as post:
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"candidates": [{
            "finishReason": "STOP",
            "content": {"parts": [{"thought": True, "text": "not for display"}, {"text": "Practise "},
                                  {"text": "SQL.", "thoughtSignature": "private"}]},
        }]}
        result = chat(c, h, "What should I practise?")
        assert result["reply"] == "Practise SQL." and result["mode"] == "gemini"
        chat(c, h, "Show an example.")
        url, kwargs = post.call_args.args[0], post.call_args.kwargs
        assert url.startswith("https://generativelanguage.googleapis.com/v1beta/models/gemini-")
        assert url.endswith(":generateContent") and not kwargs["follow_redirects"]
        assert kwargs["headers"]["x-goog-api-key"] == "mock-secret"
        data = kwargs["json"]
        system = data["systemInstruction"]["parts"][0]["text"]
        assert all(item in system for item in ("Software Developer", "Null values", "Primary keys", '"score": 50'))
        assert "student@example.com" not in system and "Test Student" not in system
        assert [m["role"] for m in data["contents"]] == ["user", "model", "user"]
        assert data["contents"][1]["parts"] == [{"text": "Practise SQL."}]
        assert data["contents"][2]["parts"] == [{"text": "Show an example."}]
        assert "mock-secret" not in url + str(data) + str(c.get("/api/me", headers=h).json)
        transcript = c.get("/api/career-chat", headers=h).get_data(as_text=True)
        assert not any(value in transcript for value in ("mock-secret", "private", "not for display"))


@pytest.mark.parametrize("status,reason", [(403, "configuration"), (404, "configuration"),
                                           (429, "quota"), (503, "unavailable")])
def test_gemini_failure_uses_local_guide(student, status, reason, caplog):
    c, h = student
    choose(c, h)
    c.application.config.update(GEMINI_API_KEY="mock-secret", OPENAI_API_KEY="other-provider")
    with patch("app.services.gemini.httpx.post") as post, patch("app.services.coach.OpenAI") as other:
        post.return_value.status_code = status
        post.return_value.text = "mock-secret"
        result = chat(c, h, "Suggest a project")
        assert result["mode"] == "local" and result["fallbackReason"] == reason
        assert "mock-secret" not in str(result) + caplog.text
        other.assert_not_called()


def test_gemini_timeout_empty_and_blocked(student):
    import httpx
    c, h = student
    choose(c, h)
    c.application.config.update(GEMINI_API_KEY="mock-secret")
    with patch("app.services.gemini.httpx.post") as post:
        post.side_effect = httpx.ReadTimeout("timed out")
        assert chat(c, h, "Suggest a project")["fallbackReason"] == "unavailable"
        post.side_effect = None
        post.return_value.status_code = 200
        post.return_value.json.return_value = {"candidates": []}
        assert chat(c, h, "Suggest a project")["mode"] == "local"
        post.return_value.json.return_value = {"promptFeedback": {"blockReason": "SAFETY"}}
        assert chat(c, h, "Suggest a project")["mode"] == "notice"


def test_role_interview(student):
    from app.services.interview import questions
    c, h = student
    assert len({questions(goal)[1] for goal in GOALS}) == len(GOALS)
    path = "/api/interview?goal=Data%20Analyst"
    assert c.put(path, headers=h).status_code == 409
    choose(c, h, "Data Analyst")
    session = c.put(path, headers=h).json["session"]
    assert "Data Analyst" in session["question"]
    for i in range(10):
        payload = dict(version=session["version"], answer="I compared monthly totals.")
        session = c.post(path, headers=h, json=payload).json["session"]
        assert session["turns"][-1]["mode"] == "guide"
        assert c.post(path, headers=h, json=payload).status_code == 409
    assert not session["question"]
    assert c.get(path, headers=h).json["session"] == session
    fresh = c.put(path, headers=h).json["session"]
    assert fresh["last"]["turns"] == session["turns"] and fresh["last"]["completed"]
    assert c.put(path,headers=h).status_code == 409
    assert c.get(path,headers=h).json["session"]["last"] == fresh["last"]
    choose(c, h, "Frontend Developer")
    assert c.get(path, headers=h).status_code == 409


def test_ai_followup(student):
    c, h = student
    choose(c, h)
    c.application.config["GEMINI_API_KEY"] = "mock"
    path = "/api/interview?goal=Software%20Developer"
    first = "How would you speed up a slow dashboard?"
    with patch("app.services.gemini.generate", return_value=(first,None)):
        session = c.put(path, headers=h).json["session"]
    assert session["question"]==first and session["source"]=="gemini"
    with patch("app.services.gemini.generate", return_value=("Give a metric. || How would you measure latency?", None)):
        result = c.post(path, headers=h, json=dict(answer="I used caching.", version=session["version"])).json["session"]
        assert result["question"] == "How would you measure latency?"
        assert result["turns"][0]["feedback"] == "Give a metric."
        response = c.post(path,headers=h,json=dict(answer="Check p95",version=result["version"]))
        assert response.status_code == 503
        assert c.get(path,headers=h).json["session"] == result

def test_gemini_advanced_round(student):
    c,h = student
    choose(c,h)
    path = "/api/interview?goal=Software%20Developer"
    session = c.put(path, headers=h).json["session"]
    for _ in range(3):
        session = c.post(path, headers=h, json=dict(answer="A", version=session["version"])).json["session"]
    c.application.config["GEMINI_API_KEY"] = "mock"
    follow = "How would you prevent duplicate orders during a regional outage?"
    with patch("app.services.gemini.generate", return_value=("Consider retries. || "+follow,None)) as ai:
        session = c.post(path, headers=h, json=dict(answer="B", version=session["version"])).json["session"]
        assert "HARD" in ai.call_args.args[0]
        assert session["question"] == follow and session["source"] == "gemini"


def test_gemini_assessment_history(student):
    import json
    c, h = student
    choose(c, h, "Data Analyst")
    c.application.config["GEMINI_API_KEY"] = "mock"
    path = "/api/assessment/sql"
    rows = [dict(q=f"What is {i} plus zero?", options=["0","1","2","3"], correct=i) for i in range(4)]
    with patch("app.services.gemini.generate",return_value=(json.dumps(rows),None)) as ai:
        quiz = c.post(path+"/start",headers=h).json
        assert quiz["source"]=="Gemini" and "correct" not in quiz["questions"][0]
        payload = dict(token=quiz["token"],answers=[0,1,2,3])
        assert c.post(path,headers=h,json=payload).json["assessments"]["sql"]["score"]==100
        assert c.post(path,headers=h,json=payload).status_code==409
        assert c.post(path+"/start",headers=h).status_code==503
        assert json.loads(ai.call_args.args[2])["previousScore"]==100
        fresh = [dict(row,q=row["q"].replace("plus zero","minus zero")) for row in rows]
        ai.side_effect = [(json.dumps(rows),None),(json.dumps(fresh),None)]
        quiz = c.post(path+"/start",headers=h).json
        assert quiz["source"]=="Gemini" and quiz["questions"][0]["q"]==fresh[0]["q"]
        assert c.post(path,headers=h,json=dict(token=quiz["token"],answers=[0]*4)).status_code==200
    history = c.get("/api/assessment-history",headers=h).json["rows"]
    assert len(history)==2 and history[1]["score"]==100 and len(history[1]["details"])==4
    other = register(c,"second@example.com")
    assert c.get("/api/assessment-history",headers=other).json["rows"]==[]

def test_repeat_interview_opening(student):
    c,h = student
    choose(c,h)
    path = "/api/interview?goal=Software%20Developer"
    c.application.config["GEMINI_API_KEY"] = "mock"
    first = "How would you design a shopping cart?"
    second = "How would you test a payment workflow?"
    with patch("app.services.gemini.generate", return_value=(first,None)) as ai:
        session = c.put(path,headers=h).json["session"]
        for i in range(10):
            ai.return_value=(f"Consider alternatives. || How would you handle case {i}?",None)
            session = c.post(path,headers=h,json=dict(answer="Test", version=session["version"])).json["session"]
        ai.side_effect=[(first.upper(),None),(second,None)]
        fresh=c.put(path,headers=h).json["session"]
        assert fresh["question"]==second and fresh["last"]["turns"][0]["question"]==first
