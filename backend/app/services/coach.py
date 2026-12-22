"""Goal-specific career coaching. The local intent model never needs a network."""
import json
import math
import re
from collections import Counter

from flask import current_app
from openai import OpenAI, OpenAIError

from . import gemini, local_model
from .readiness import readiness

# Short training examples for a multilingual nearest-neighbour intent classifier.
EXAMPLES = {
    "greeting": ["hi hello hey", "namaste", "hello", "hi", "नमस्ते"],
    "plan": ["give me a 7 day plan", "study plan", "weekly schedule", "make my roadmap", "learning path",
             "roadmap", "plan", "time table bana do", "kaise shuru karu", "प्लान बनाओ", "रोडमैप"],
    "project": ["suggest a project", "project idea", "project", "portfolio ideas", "kya banau",
                "konsa project banaun", "प्रोजेक्ट"],
    "readiness": ["explain my readiness score", "score", "what is my readiness", "how ready am i",
                  "mera score kitna hai", "readiness kaise badhau", "स्कोर", "marks"],
    "interview": ["mock interview question", "interview", "placement preparation", "interview ki taiyari", "इंटरव्यू"],
    "resume": ["resume tips", "cv", "resume", "what to write in resume", "resume kaise banau", "रिज्यूमे"],
    "strengths": ["my strengths", "strong skills", "what am i good at", "meri achhi skills", "ताकत"],
    "gaps": ["what should i improve first", "weaknesses", "weak skills", "skill gaps", "which skills should i improve",
             "improve", "kya improve karu", "kon kon si skill", "kisme weak hu", "kahan se start karu",
             "कौन सी स्किल", "कमजोर", "सुधार"],
    "practice": ["give me a practice task", "how to practice", "exercise", "give me an example", "practice", "next step", "how",
                 "explain more", "kaise karu", "aur batao", "example do", "अभ्यास", "कैसे"],
    "thanks": ["thank you", "thanks", "dhanyavad", "धन्यवाद"],
}


STOP = set("i my is am a an the to for with should in would of on me give do are your what".split())


def tokens(message):
    return re.findall(r"[a-z0-9]+|[\u0900-\u097f]+", message.lower())


TRAINING = [(intent, tokens(sample)) for intent, samples in EXAMPLES.items() for sample in samples]
DF = Counter(word for _, words in TRAINING for word in set(words))
IDF = {word: math.log((len(TRAINING) + 1) / (count + 1)) for word, count in DF.items()}


def vector(words):
    values = {word: n * IDF[word] for word, n in Counter(words).items() if word in IDF and word not in STOP}
    length = math.sqrt(sum(v * v for v in values.values())) or 1
    return {word: value / length for word, value in values.items()}


VECTORS = [(intent, vector(words)) for intent, words in TRAINING]


def classify(message):
    query = vector(tokens(message))
    score, intent = max((sum(v * query.get(w, 0) for w, v in example.items()), label)
                        for label, example in VECTORS)
    return intent if score >= .38 else "other"


ALIASES = {"coding": ["coding", "programming", "oops"], "dsa": ["dsa", "algorithms"],
           "web": ["html", "css"], "js": ["js", "react"], "ml": ["ml"], "stats": ["stats"],
           "api": ["api", "apis"], "devops": ["docker", "devops"], "sheets": ["excel"],
           "viz": ["visualization", "charts"], "design": ["ui", "ux"], "qa": ["qa", "testing"]}


def focus_skill(message, r, last, intent):
    words = set(tokens(message))
    for gap in r["gaps"]:
        if gap["skill"].lower() in message.lower():
            return gap
    for gap in r["gaps"]:
        key = gap["id"]
        terms = {key, *tokens(gap["skill"]), *ALIASES.get(key, [])} - {"for", "data", "skills", "user"}
        if words & terms or any(t.lower() in message.lower() for t in gap["topics"]):
            return gap
    by_name = {g["skill"]: g for g in r["gaps"]}
    if r["weaknesses"]:
        priority = by_name[r["weaknesses"][0]]
    else:
        priority = next((g for g in r["gaps"] if g["score"] is None), r["gaps"][0])
    if intent in ("practice", "plan", "other", "interview"):
        return by_name.get(last.get("focus"), priority)
    return priority


def local_reply(message, goal, r, focus, last, intent):
    hi = bool(re.search(r"[\u0900-\u097f]|\b(kaise|hai|kya|karu|karun|mera|meri|mujhe|batao|btao|"
                        r"do na|chahiye|bana|konsa|kon|kaun|kitna|namaste|kisme|aur|kahan|liye|hu)\b", message.lower()))
    name, mark = focus["skill"], focus["score"]
    topics = ", ".join(focus["review"] or focus["topics"][:2])
    next_step = focus["practice"]
    if mark is None:
        status = (f"Pehle {name} ka assessment do. Abhi iska score nahi hai." if hi else
                  f"Start with the {name} assessment. You haven’t taken it yet.")
    elif focus["gap"]:
        status = (f"{name} mein {mark}% hai. {r['target']}% tak pahunchne ke liye {focus['gap']} points aur chahiye."
                  if hi else f"{name} is at {mark}%, {focus['gap']} points below your {r['target']}% target.")
    else:
        status = f"{name} ({mark}%) " + ("ka target poora hai." if hi else "meets your target.")
    if intent == "greeting":
        return ((f"Namaste! Aapka goal {goal} hai. " if hi else f"Hi! You’re working towards {goal}. ")
                + status + (" Kya main 7 din ka plan banaun?" if hi else "Would you like a 7-day plan?"))
    if intent == "thanks":
        return "Khushi hui! Jab ready ho, ek practice task maango." if hi else "You’re welcome! Ask me for a practice task when you’re ready."
    if intent == "project":
        return (f"{goal} ke liye project idea" if hi else f"Portfolio idea for {goal}") + (
            f"\n{r['project']}\n\n" + (f"Isme {name} ka use dikhao. README mein problem, demo aur result likho." if hi else
            f"Show how you used {name}. Include the problem, a demo and one measurable result in your README."))
    if intent == "readiness":
        scores = " · ".join(f"{x['label']} {x['earned']:g}/{x['max']}" for x in r["breakdown"])
        note = next_step
        if r["completed"] < len(r["gaps"]):
            note = "Bache hue assessments se aur points mil sakte hain." if hi else "Unfinished assessments earn no points yet."
        return f"{goal} · {r['score']}% readiness\n{scores}\n\n{status}\n{note}"
    if intent == "strengths":
        if r["strengths"]:
            return ("Aapki strong skills" if hi else f"Your strengths for {goal}") + " — " + ", ".join(r["strengths"]) + f".\n{r['project']}"
        return (f"Abhi koi skill {r['target']}% tak nahi pahunchi. " if hi else
                f"No skill has reached {r['target']}% yet. ") + status
    if intent == "resume":
        return (f"Resume mein {goal} ko target role rakho. " if hi else f"Use {goal} as your target role. ") + (
            "Apne project ke baare mein is format mein likho" if hi else "Write a project bullet using this pattern") + (
            f"\n“Used {name} to [action], resulting in [measured outcome].”\n" +
            ("Sirf apne asli results likho." if hi else "Only use results you can demonstrate."))
    if intent == "interview":
        return (f"{goal} mock interview\n" +
                (f"Kisi project mein {name} ka use kaise kiya? Sabse badi dikkat aur result kya tha?" if hi else
                 f"Tell me about a time you used {name}. What was difficult and what changed as a result?") +
                "\n\n" + ("Situation, task, action aur result ke saath jawab do." if hi else
                            "Try a short answer covering the situation, task, action and result."))
    if intent == "plan" or (last.get("intent") == "greeting" and message.lower().strip() in ("yes", "ok", "haan", "ha")):
        if hi or message.lower().strip() in ("haan", "ha"):
            return (f"{goal} · 7 din ka plan\n{status}\n\nDin 1–2 — {topics} revise karo.\nDin 3–5 — {next_step}\n"
                    f"Din 6 — Apna kaam kisi dost ko samjhao.\nDin 7 — {name} ka quiz do. Target {r['target']}%.")
        return (f"{goal} · 7-day plan\n{status}\n\nDays 1–2 — Review {topics}.\nDays 3–5 — {next_step}\n"
                f"Day 6 — Explain your work to a friend.\nDay 7 — Take the {name} quiz. Aim for {r['target']}% or higher.")
    if intent == "other" and last.get("intent") == "interview":
        return ("Ek specific example aur measurable result jodo. " if hi else "Check that your answer gives a concrete example and a measurable result. ") + (
            f"What would you do differently next time using {name}?")
    if intent == "gaps" and r["weaknesses"]:
        lines = [f"• {g['skill']} ({g['score']}%) — {', '.join(g['review']) or g['practice']}"
                 for skill in r["weaknesses"] for g in r["gaps"] if g["skill"] == skill]
        return (f"{goal} ke liye in skills par kaam karo" if hi else f"Skills to improve for {goal}") + (
            "\n" + "\n".join(lines) + "\n\n" + status + "\n" + next_step)
    if intent == "gaps" and r["completed"] == len(r["gaps"]):
        return (f"{goal} ke sabhi skill targets poore hain. " if hi else f"You’ve met every skill target for {goal}. ") + r["project"]
    if intent == "gaps":
        missing = ", ".join(g["skill"] for g in r["gaps"] if g["score"] is None)
        return ((f"{goal} ke liye abhi in skills ka assessment baaki hai" if hi else
                 f"These {goal} skills still need an assessment") + f" — {missing}.\n\n{status}\n{next_step}")
    intro = ""
    if intent == "other":
        intro = ("Main skills, projects, readiness aur study plans mein madad kar sakta hoon.\n" if hi else
                 "I can help with skill practice, projects, readiness and study plans.\n")
    return intro + status + ("\nIn topics par dhyan do — " if hi else "\nFocus on ") + topics + ".\n" + next_step


SYSTEM = """You are StudentPulse's career coach. Reply in the student's language (including Hinglish)
in at most 160 words of plain text. Keep the conversation focused on study, projects, careers and interviews.
Use the computed data below as facts. Never invent scores or experience. Null scores mean unassessed,
not weak. Explain a concrete next step based on the current goal and gaps. You cannot change account data.
Do not request personal identifiers or give answer keys to assessments."""


def provider():
    if current_app.config.get("GEMINI_API_KEY"):
        return "gemini"
    if current_app.config.get("OPENAI_API_KEY"):
        return "openai"
    return "qwen" if local_model.available() else "guide"


def answer(user, message, history):
    config = current_app.config
    goal, r = user["careerGoal"], readiness(user)
    last = history[-1] if history else {}
    intent = classify(message)
    focus = focus_skill(message, r, last, intent)
    entry = {"question": message, "focus": focus["skill"], "intent": intent}
    engine = provider()
    if engine in ("gemini", "openai"):
        context = {k: r[k] for k in ("score", "breakdown", "gaps", "weaknesses", "project")}
        system = SYSTEM + "\n" + json.dumps({"goal": goal, **context}, ensure_ascii=False)
    if engine == "gemini":
        reply, failure = gemini.generate(system, history, message)
        if reply:
            return {**entry, "reply": reply, "mode": "gemini"}
        if failure == "blocked":
            return {**entry, "reply": "Please rephrase your question about career preparation or skills.",
                    "mode": "notice"}
        entry["fallbackReason"] = failure
    elif engine == "openai":
        messages = [{"role": "system", "content": system}]
        for turn in history[-5:]:
            messages.extend([{"role": "user", "content": turn["question"]},
                             {"role": "assistant", "content": turn["reply"]}])
        messages.append({"role": "user", "content": message})
        try:
            with OpenAI(api_key=config["OPENAI_API_KEY"], timeout=18, max_retries=0) as client:
                response = client.chat.completions.create(model=config["OPENAI_MODEL"], messages=messages,
                                                          max_completion_tokens=550, store=False)
            content = response.choices[0].message.content if response.choices else None
            if content and content.strip():
                return {**entry, "reply": content.strip()[:4000], "mode": "ai"}
        except (OpenAIError, ValueError, AttributeError, TypeError) as exc:
            current_app.logger.warning("Coach provider unavailable: %s", type(exc).__name__)
    elif engine == "qwen":
        # Use exact saved facts for direct score questions and the built-in quick actions.
        quick = message in ("Suggest a project", "Ask an interview question", "Give me a 7-day plan")
        terms = set(tokens(message))
        facts = {"score", "readiness", "strengths", "weaknesses", "weak", "gap", "gaps", "कमजोर", "स्कोर"}
        progress_query = intent in ("readiness", "gaps", "strengths") and (
            terms & facts or (terms & {"skills", "skill", "स्किल"} and terms & {"improve", "सुधार"}))
        if progress_query or quick or message.startswith("Give me a 7-day plan for "):
            return {**entry, "reply": local_reply(message, goal, r, focus, last, intent), "mode": "guide"}
        reply = local_model.generate(goal, r, message, history, focus)
        if reply:
            return {**entry, "reply": reply, "mode": "qwen"}
    return {**entry, "reply": local_reply(message, goal, r, focus, last, intent), "mode": "local"}
