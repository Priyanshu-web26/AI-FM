"""Optional CPU inference. Only load weights after a conversational question."""
from functools import lru_cache
from importlib.util import find_spec
from pathlib import Path
from threading import Lock

from flask import current_app

_lock = Lock()


def available():
    path = current_app.config.get("LOCAL_MODEL")
    return bool(path and Path(path).is_file() and find_spec("llama_cpp"))


@lru_cache(maxsize=1)
def load_model(path):
    from llama_cpp import Llama
    return Llama(model_path=str(path), n_ctx=3072, n_threads=2, n_threads_batch=2, verbose=False)


def generate(goal, progress, message, history, focus, system=None):
    # llama.cpp instances have mutable context. Use the quick guide if another
    # student is already generating an answer.
    if not _lock.acquire(timeout=1):
        return None
    try:
        model = load_model(current_app.config["LOCAL_MODEL"])
        system = system or (
            "You are a friendly career tutor. Answer the student's latest question directly with a concrete "
            "example. Use simple English or the student's language. Keep it under 75 words. Use plain text. "
            "Focus on learning, careers and interview practice. Do not invent grades, offer quiz answer keys "
            "or request personal information.\n"
            f"Student's goal: {goal}. Current focus: {focus['skill']}. "
            f"Topics to review: {', '.join(focus['review']) or 'none identified yet'}. "
            f"Readiness: {progress['score']}%. Skills: " +
            ", ".join(f"{g['skill']} " + ("untested" if g["score"] is None else f"{g['score']}%")
                      for g in progress["gaps"])
        )
        messages = [{"role": "system", "content": system}]
        for turn in history[-2:]:
            messages.extend([{"role": "user", "content": turn["question"][:300]},
                             {"role": "assistant", "content": turn["reply"][:550]}])
        messages.append({"role": "user", "content": message})
        response = model.create_chat_completion(messages=messages, max_tokens=180, temperature=.3, top_p=.9)
        choice = response["choices"][0]
        reply = choice["message"]["content"].strip()
        if choice["finish_reason"] == "length":
            end = max(reply.rfind(mark) for mark in [". ", "! ", "? ", ".\n", "।"])
            if end > 40:
                reply = reply[:end + 1]
        return reply
    except (ImportError, OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        current_app.logger.warning("Local model unavailable: %s", type(exc).__name__)
        return None
    finally:
        _lock.release()
