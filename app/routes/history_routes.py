# app/routes/history_routes.py
from flask import Blueprint, request, jsonify
from app.models.repo import Repo
from datetime import datetime

history_bp = Blueprint("history", __name__)
repo = Repo()

@history_bp.post("/api/history/save")
def save_history():
    data = (request.get_json(silent=True) or {})
    user_id = data.get("userId")
    if not user_id:
        return jsonify({"error": "userId required"}), 400

    rec = {
        "user_id": int(user_id),
        "input_text": data.get("inputText"),
        "diagnosis": data.get("diagnosis"),
        "prescription": data.get("prescription"),
        "remedies": data.get("remedies"),
        "emergency_flag": data.get("emergency_flag", False),
        "created_at": datetime.utcnow(),
    }
    hid = repo.save_history(rec)
    return jsonify({"ok": True, "historyId": hid}), 201


@history_bp.get("/api/history/<int:user_id>")
def list_history(user_id: int):
    rows = repo.list_history_for_user(user_id)

    def to_dict(h):
        try:
            return {
                "id": getattr(h, "id", None),
                "user_id": getattr(h, "user_id", None),
                "input_text": getattr(h, "input_text", None),
                "diagnosis": getattr(h, "diagnosis", None),
                "prescription": getattr(h, "prescription", []),
                "remedies": getattr(h, "remedies", []),
                "emergency_flag": getattr(h, "emergency_flag", False),
                "created_at": getattr(h, "created_at", None).isoformat()
                if getattr(h, "created_at", None) else None,
            }
        except Exception:
            return h
    return jsonify([to_dict(h) for h in rows]), 200
