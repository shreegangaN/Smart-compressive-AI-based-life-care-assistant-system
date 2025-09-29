# app/routes/history_routes.py
import json
from flask import Blueprint, request, jsonify
from app.models.repo import Repo
from datetime import datetime

history_bp = Blueprint("history", __name__)

@history_bp.post("/api/history/save")
def save_history():
    data = (request.get_json(silent=True) or {})
    user_id = data.get("userId")
    if not user_id:
        return jsonify({"error": "userId required"}), 400

    # NOTE: frontend used 'diagnosis' —> map it to 'disease' here
    disease = data.get("diagnosis") or data.get("disease")

    rec = {
        "user_id": int(user_id),
        "disease": disease,
        "prescription": data.get("prescription"),  # list[str] or str
        "remedies": data.get("remedies"),
        "emergency_flag": bool(data.get("emergency_flag", False)),
        # created_at is auto; you can set manually if you want
    }
    hid = Repo.save_history(rec)
    return jsonify({"ok": True, "historyId": hid}), 201

@history_bp.get("/api/history/<int:user_id>")
def list_history(user_id: int):
    rows = Repo.list_history_for_user(user_id)

    def _to_list(maybe_json_text):
        if not maybe_json_text:
            return []
        try:
            val = json.loads(maybe_json_text)
            if isinstance(val, list):
                return val
        except Exception:
            pass
        return [maybe_json_text]

    out = []
    for h in rows:
        out.append({
            "id": h.id,
            "user_id": h.user_id,
            "disease": h.disease,
            "prescription": _to_list(h.prescription),
            "remedies": _to_list(h.remedies),
            "emergency_flag": bool(h.emergency_flag),
            "created_at": h.created_at.isoformat() if h.created_at else None,
        })
    return jsonify(out), 200
