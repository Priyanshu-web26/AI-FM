"""Server-only Gemini generateContent client for the student coach."""
import re

import httpx
from flask import current_app

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


def generate(system, turns, question):
    """Return the final public answer and a safe failure category for the UI."""
    config = current_app.config
    model = config["GEMINI_MODEL"]
    if not re.fullmatch(r"gemini-[a-z0-9.-]+", model):
        return None, "configuration"

    contents = []
    for turn in turns[-5:]:
        contents.extend([
            {"role": "user", "parts": [{"text": turn["question"]}]},
            {"role": "model", "parts": [{"text": turn["reply"]}]},
        ])
    contents.append({"role": "user", "parts": [{"text": question}]})
    try:
        response = httpx.post(
            f"{BASE_URL}/{model}:generateContent",
            headers={"x-goog-api-key": config["GEMINI_API_KEY"]},
            json={
                "systemInstruction": {"parts": [{"text": system}]},
                "contents": contents,
                "generationConfig": {"maxOutputTokens": 1800},
            },
            timeout=35, follow_redirects=False,
        )
        if response.status_code != 200:
            # Do not log request headers or provider response bodies.
            current_app.logger.warning("Gemini request failed (HTTP %d)", response.status_code)
            if response.status_code == 429:
                return None, "quota"
            if response.status_code in (400, 401, 403, 404):
                return None, "configuration"
            return None, "unavailable"
        result = response.json()
        if result.get("promptFeedback", {}).get("blockReason"):
            return None, "blocked"
        candidate = result["candidates"][0]
        reason = candidate.get("finishReason")
        if reason not in (None, "STOP"):
            return None, "blocked" if reason in ("SAFETY", "BLOCKLIST", "PROHIBITED_CONTENT") else "unavailable"
        parts = candidate["content"]["parts"]
        # Exclude model reasoning, signatures and any non-text parts from storage.
        answer = "".join(p["text"] for p in parts if not p.get("thought") and isinstance(p.get("text"), str))
        if answer.strip():
            return answer.strip()[:4000], None
    except (httpx.HTTPError, ValueError, IndexError, KeyError, TypeError, AttributeError) as exc:
        current_app.logger.warning("Gemini unavailable (%s)", type(exc).__name__)
    return None, "unavailable"
