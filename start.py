"""Start the packaged StudentPulse app with an isolated Python environment."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import venv


def main():
    parser = argparse.ArgumentParser(description="Run StudentPulse on http://127.0.0.1:3000")
    parser.add_argument("--ai", action="store_true", help="Install the optional local AI (1.12 GB download once)")
    parser.add_argument("--gemini", action="store_true", help="Set or replace a Gemini API key using a hidden prompt")
    parser.add_argument("--demo", action="store_true", help="Use temporary in-memory SQLite data")
    parser.add_argument("--port", type=int, default=3000)
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        raise SystemExit("Use Python 3.11 or later. Python 3.12 is recommended.")
    backend = Path(__file__).resolve().parent / "backend"
    env = backend / ".venv"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        venv.create(env, with_pip=True)

    def run(*command):
        subprocess.run([str(python), *command], cwd=backend, check=True)

    run("-m", "pip", "install", "--disable-pip-version-check", "-q", "-r", "requirements.txt")
    if args.gemini:
        run("configure_gemini.py")
    if args.ai:
        run("-m", "pip", "install", "--disable-pip-version-check", "-q", "-r", "requirements-local-ai.txt")
        run("-c", "import llama_cpp")
        run("download_model.py")
    run("serve.py", "--port", str(args.port), *( ["--demo"] if args.demo else [] ))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"Startup failed (exit code {exc.returncode}). See the error above and README.md.")
