# app/routes/video_routes.py
from flask import Blueprint, request, jsonify

video_bp = Blueprint("video", __name__)

@video_bp.post("/api/symptom/video")
def analyze_video():
    if "file" not in request.files:
        return {"error": "video file required"}, 400
    file = request.files["file"]

    # TODO: extract audio, transcribe, run emotion analysis
    return jsonify({
        "inputText": "chest pain",
        "diagnosis": "possible angina",
        "prescription": "immediate hospital visit",
        "remedies": None,
        "emergency": True
    })
