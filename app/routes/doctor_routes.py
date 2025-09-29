# app/routes/doctor_routes.py
import os, uuid
from flask import Blueprint, jsonify, request
from app.services.doctor_service import DoctorsDirectory

doctor_bp = Blueprint("doctor", __name__)
docs = DoctorsDirectory()

@doctor_bp.get("/api/doctor/list")
def list_doctors_simple():
    return jsonify(docs.list_doctors()), 200

@doctor_bp.post("/api/doctor/request")
def request_doctor():
    data = request.get_json(silent=True) or {}
    doctor_id = data.get("doctorId")
    user_id = data.get("userId")
    summary = data.get("summary", "")

    # (Optional) Ensure requested doctor exists
    if doctor_id is not None and docs.get(doctor_id) is None:
        return jsonify({"error": f"Doctor {doctor_id} not found"}), 404

    jitsi_domain = os.getenv("JITSI_DOMAIN", "meet.jit.si")
    room = f"slc-{uuid.uuid4().hex[:10]}"
    meeting_url = f"https://{jitsi_domain}/{room}"

    return jsonify({
        "doctorId": doctor_id,
        "userId": user_id,
        "meetingUrl": meeting_url,
        "summary": summary
    }), 200
