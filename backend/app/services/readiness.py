from .careers import GOALS
from .questions import CATEGORIES, GENERAL, PRACTICE, QUESTIONS, TOPICS

# Kept for general assessments completed before a student chooses a goal.
ROLES = {
    "Software Developer": {"technical": .5, "problem": .3, "communication": .2},
    "Data Analyst": {"aptitude": .4, "problem": .3, "technical": .3},
    "Business / HR Executive": {"communication": .5, "aptitude": .3, "problem": .2},
    "QA / Support Engineer": {"technical": .3, "problem": .3, "communication": .4},
}


def risk(user, score, completed):
    p, flags = user.get("profile", {}), []
    if "cgpa" not in p:
        flags.append("CGPA and attendance not entered")
    else:
        if p["attendance"] < 75:
            flags.append("Attendance below 75%")
        if p["cgpa"] < 6:
            flags.append("CGPA below 6")
    if not completed:
        flags.append("No skill assessment taken for this path")
    if score < 40:
        flags.append("Career readiness below 40%")
    history = [h for h in user.get("history", []) if h.get("goal") == user.get("careerGoal")]
    if len(history) >= 2 and history[-1]["score"] < history[-2]["score"]:
        flags.append("Readiness score dropped recently")
    return {"level": "High" if len(flags) >= 3 else "Medium" if len(flags) == 2 else "Low", "indicators": flags}


def readiness(user):
    goal = user.get("careerGoal")
    weights, project = GOALS.get(goal, (dict.fromkeys(GENERAL, 25), ""))
    target = 75 if goal else 70
    results = user.get("assessments", {})
    profile = user.get("profile", {})
    projects, certs = user.get("projectCount", 0), user.get("certCount", 0)
    gaps = []
    for key, weight in weights.items():
        result = results.get(key, {})
        mark = result.get("score")
        gaps.append({
            "id": key, "skill": CATEGORIES[key], "weight": weight, "score": mark,
            "target": target, "gap": None if mark is None else max(0, target - mark),
            "practice": PRACTICE[key], "topics": TOPICS[key], "review": result.get("review", []),
            "count": len(QUESTIONS[key]),
        })
    pending = [g for g in gaps if g["score"] is None]
    weak = sorted((g for g in gaps if g["gap"]), key=lambda g: -g["gap"] * g["weight"])
    strengths = [g["skill"] for g in gaps if g["gap"] == 0]
    completed = len(gaps) - len(pending)
    # Pending skills have yet to earn points, but aren't evidence of a weakness.
    skill_points = sum((g["score"] or 0) * g["weight"] for g in gaps) / 100
    limits = [70, 10, 5, 10, 5] if goal else [35, 25, 15, 15, 10]
    values = [skill_points / 100, profile.get("cgpa", 0) / 10, profile.get("attendance", 0) / 100,
              min(projects, 3) / 3, min(certs, 2) / 2]
    labels = ["Skills", "CGPA", "Attendance", "Projects", "Certificates"]
    breakdown = [{"label": name, "earned": round(value * cap, 1), "max": cap}
                 for name, value, cap in zip(labels, values, limits)]
    score = round(sum(v * cap for v, cap in zip(values, limits)))
    tips = []
    if "cgpa" not in profile:
        tips.append("Enter your CGPA and attendance in My Profile & Academics.")
    else:
        if profile["attendance"] < 75:
            tips.append("Raise attendance to at least 75%.")
        if profile["cgpa"] < 7:
            tips.append("Plan extra study time to lift your CGPA to 7.")
    if projects < 3:
        tips.append(f"Add a project to your portfolio ({projects}/3).")
    if certs < 2:
        tips.append(f"Upload a relevant certificate ({certs}/2).")
    roadmap = [f"{g['skill']} — {g['practice']}" for g in weak]
    roadmap += [f"Take the {g['skill']} assessment." for g in pending]
    roles = []
    if completed and not goal:
        roles = sorted(({"role": r, "match": round(sum(results.get(c, {}).get("score", 0) * w
                                                        for c, w in ws.items()))}
                        for r, ws in ROLES.items()), key=lambda x: -x["match"])[:3]
    return {
        "risk": risk(user, score, completed), "score": score, "breakdown": breakdown,
        "level": "Ready" if score >= 75 else "Improving" if score >= 50 else "Needs support",
        "completed": completed, "target": target, "project": project, "strengths": strengths,
        "weaknesses": [g["skill"] for g in weak], "gaps": gaps,
        "tips": tips, "roles": roles, "roadmap": roadmap,
    }
