"""Remember issued Gemini questions separately from completed attempts."""
import re
import unicodedata
from ..db import DuplicateKeyError, BulkWriteError


def canonical(question):
    text = unicodedata.normalize("NFKC", question).casefold().strip()
    text = re.sub(r"^(?:question|q)\s*\d+\s*[:.)-]\s*", "", text)
    return "".join(c for c in text if not c.isspace() and not unicodedata.category(c).startswith("P"))


def recent(database, uid, topic):
    rows = database.issued_questions.find({"user":uid,"topic":topic}).sort("_id",-1).limit(20)
    return [r["question"] for r in rows]


def reserve(database, uid, topic, questions, avoid):
    keys = [canonical(q) for q in questions]
    if not all(keys) or len(set(keys)) != len(keys) or set(keys).intersection(map(canonical,avoid)):
        return False
    # A unique index also covers simultaneous requests and cancelled quizzes.
    store = database.issued_questions
    store.create_index([("user",1),("normalized",1)],unique=True)
    try:
        store.insert_many([dict(user=uid,topic=topic,normalized=k,question=q)
                           for k,q in zip(keys,questions)])
    except (DuplicateKeyError, BulkWriteError):
        return False
    return True
