# app/routes/health_routes.py
from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__)

@health_bp.get("/ping")
def ping():
    return jsonify({"status": "ok", "service": "smart-life-care-backend"})
