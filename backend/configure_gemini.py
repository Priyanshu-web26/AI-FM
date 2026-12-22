"""Set or rotate the server key without exposing it in CLI arguments."""
from getpass import getpass
from pathlib import Path
import sys

from dotenv import set_key


def configure():
    if not sys.stdin.isatty():
        raise SystemExit("Run this command in an interactive terminal or set GEMINI_API_KEY in backend/.env.")
    key = getpass("Enter your Google Gemini API key (hidden): ").strip()
    if not key or not key.isascii() or any(c.isspace() for c in key):
        raise SystemExit("Please enter a valid key. Settings were not changed.")
    path = Path(__file__).resolve().with_name(".env")
    path.touch(mode=0o600, exist_ok=True)
    set_key(str(path), "GEMINI_API_KEY", key)
    path.chmod(0o600)
    print("Saved Gemini credentials in backend/.env. Keep this file private.")


if __name__ == "__main__":
    configure()
