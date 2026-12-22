"""Run the built web app and API together for a local walkthrough."""
import argparse
from pathlib import Path

from flask import send_from_directory

from app import create_app

DIST = Path(__file__).resolve().parents[1] / "frontend" / "dist"


def web_app(demo=False):
    if not (DIST / "index.html").exists():
        raise SystemExit("Build the frontend first with npm ci and npm run build in frontend/")
    app = create_app({"SQLITE_PATH": ":memory:"} if demo else None)
    if demo:
        from demo_data import seed
        seed(app.extensions["sqlite"].database())
        print("Demo mode. Data is stored in memory until this process stops.")

    @app.get("/")
    def index():
        return send_from_directory(DIST, "index.html")

    @app.get("/assets/<path:filename>")
    def asset(filename):
        return send_from_directory(DIST / "assets", filename)

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Use temporary in-memory SQLite data")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3000)
    args = parser.parse_args()
    web_app(args.demo).run(host=args.host, port=args.port, debug=False)
