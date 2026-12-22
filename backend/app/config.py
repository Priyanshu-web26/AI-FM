import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")


_configured_db = Path(os.getenv("SQLITE_PATH", "instance/studentpulse.db"))
if not _configured_db.is_absolute():
    _configured_db = BACKEND_DIR / _configured_db


class Config:
    SQLITE_PATH = str(_configured_db)
    MAX_CONTENT_LENGTH = 6 * 1024 * 1024
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "").strip() or "gemini-3.5-flash-lite"
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    LOCAL_MODEL = BACKEND_DIR / "models" / "qwen2.5-1.5b-instruct-q4_k_m.gguf"
