# from flask import Blueprint, request, jsonify
# import uuid
# from datetime import datetime
# from app.services.scheduler_service import Scheduler

# reminder_bp = Blueprint("reminder", __name__)
# sched = Scheduler()

# # in-memory for demo (replace with DB later)
# REMINDERS = {}

# @reminder_bp.post("/api/reminders/add")
# def add_reminder():
#     data = request.get_json(silent=True) or {}
#     rid = str(uuid.uuid4())

#     REMINDERS[rid] = {
#         "userId": data.get("userId"),
#         "title": data.get("title", "Reminder"),
#         "time": data.get("time"),   # ISO string
#         "repeat": data.get("repeat", False),
#         "created_at": datetime.utcnow().isoformat(),
#     }

#     # optional: schedule job
#     # run_at = datetime.fromisoformat(data["time"])
#     # sched.add_once(run_at, lambda: print("Reminder triggered!"))

#     return jsonify({"id": rid, **REMINDERS[rid]}), 201

# @reminder_bp.get("/api/reminders/<user_id>")
# def list_reminders(user_id):
#     return jsonify([
#         {"id": rid, **r} for rid, r in REMINDERS.items() if str(r["userId"]) == str(user_id)
#     ])

# @reminder_bp.delete("/api/reminders/<rid>")
# def delete_reminder(rid):
#     if rid in REMINDERS:
#         del REMINDERS[rid]
#         return jsonify({"ok": True})
#     return jsonify({"error": "not found"}), 404
# app/routes/reminder_routes.py
from flask import Blueprint, request, jsonify
import uuid
from datetime import datetime

reminder_bp = Blueprint("reminder", __name__)

# In-memory demo storage. Replace with DB later if you want.
REMINDERS = {}  # { id: { userId, title, time, repeat, type, lang, created_at } }

def _validate_payload(data):
    errors = []
    if not data.get("userId"):
        errors.append("userId is required")
    if not (data.get("title") or "").strip():
        errors.append("title is required")
    if not data.get("time"):
        errors.append("time (ISO) is required")
    if data.get("type") and data["type"] not in ("medicine", "motivation", "custom"):
        errors.append("type must be: medicine | motivation | custom")
    if data.get("lang") and data["lang"] not in ("en", "kn"):
        errors.append("lang must be: en | kn")
    return errors

@reminder_bp.post("/api/reminders/add")
def add_reminder():
    """
    body: {
      userId: str|int,
      title: str,
      time: ISO string,
      repeat: bool (optional),
      type: "medicine" | "motivation" | "custom" (optional, default=custom),
      lang: "en" | "kn" (optional, default=en)
    }
    """
    data = request.get_json(silent=True) or {}
    errs = _validate_payload(data)
    if errs:
        return jsonify({"error": ", ".join(errs)}), 400

    rid = str(uuid.uuid4())
    rec = {
        "userId": str(data.get("userId")),
        "title": (data.get("title") or "Reminder").strip(),
        "time": data.get("time"),
        "repeat": bool(data.get("repeat", False)),
        "type": data.get("type") or "custom",
        "lang": data.get("lang") or "en",
        "created_at": datetime.utcnow().isoformat(),
    }
    REMINDERS[rid] = rec
    return jsonify({"id": rid, **rec}), 201

@reminder_bp.get("/api/reminders/<user_id>")
def list_reminders(user_id):
    out = [
        {"id": rid, **payload}
        for rid, payload in REMINDERS.items()
        if str(payload.get("userId")) == str(user_id)
    ]
    # newest first
    out.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return jsonify(out), 200

@reminder_bp.delete("/api/reminders/<rid>")
def delete_reminder(rid):
    if rid in REMINDERS:
        del REMINDERS[rid]
        return jsonify({"ok": True})
    return jsonify({"error": "not found"}), 404
