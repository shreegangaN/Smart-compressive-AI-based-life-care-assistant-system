# app/routes/dbcheck_routes.py
from flask import Blueprint, jsonify
from app.models.repo import Repo
import os

dbcheck_bp = Blueprint("dbcheck", __name__)
repo = Repo()

@dbcheck_bp.get("/api/dbcheck")
def dbcheck():
    try:
        _ = repo.find_user_by_phone("__probe__")
        return jsonify({"ok": True, "backend": os.getenv("DB_BACKEND", "sqlite")}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
