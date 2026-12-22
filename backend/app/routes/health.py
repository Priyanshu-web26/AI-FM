from flask import Blueprint, current_app, jsonify

from ..db import db_status

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    return jsonify(status="ok", database=db_status(current_app))
