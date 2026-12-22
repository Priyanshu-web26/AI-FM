"""Fetch the optional Qwen model once, checking the publisher's SHA-256."""
import hashlib
from pathlib import Path
from urllib.request import urlopen

NAME = "qwen2.5-1.5b-instruct-q4_k_m.gguf"
REVISION = "91cad51170dc346986eccefdc2dd33a9da36ead9"
URL = f"https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/{REVISION}/{NAME}"
CHECKSUM = "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
MODEL = Path(__file__).parent / "models" / NAME


def download():
    MODEL.parent.mkdir(exist_ok=True)
    if MODEL.is_file():
        with MODEL.open("rb") as existing:
            if hashlib.file_digest(existing, "sha256").hexdigest() == CHECKSUM:
                print("The model is already installed.")
                return
    print("Downloading Qwen2.5 1.5B Instruct (1.12 GB) from Hugging Face…", flush=True)
    digest = hashlib.sha256()
    temp = MODEL.with_suffix(".part")
    with urlopen(URL, timeout=120) as source, temp.open("wb") as output:
        while chunk := source.read(1024 * 1024):
            digest.update(chunk)
            output.write(chunk)
    if digest.hexdigest() != CHECKSUM:
        raise SystemExit("Model download could not be verified. Please retry.")
    temp.replace(MODEL)
    print("Verified model installed. Restart StudentPulse to enable local AI.")


if __name__ == "__main__":
    download()
