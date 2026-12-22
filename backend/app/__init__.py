from flask import Flask

from .config import Config
from .db import init_db
from .routes.api import api_bp
from .routes.health import health_bp
from .routes.exams import exams


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    init_db(app)
    app.register_blueprint(exams)
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(api_bp, url_prefix="/api")
    return app
