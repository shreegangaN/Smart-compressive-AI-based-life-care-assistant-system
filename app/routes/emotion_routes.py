# app/routes/emotion_routes.py
from flask import Blueprint, request, jsonify
from app.services import EmotionAnalyzer
emo = EmotionAnalyzer()
# out = emo.analyze(imageBase64)

emotion_bp = Blueprint("emotion", __name__)

@emotion_bp.post("/api/emotion/analyze")
def analyze_emotion():
    data = request.get_json(silent=True) or {}
    image = data.get("imageBase64")
    if not image:
        return {"error": "imageBase64 required"}, 400

    # TODO: run DeepFace/FER
    return jsonify({
        "emotion": "happy",
        "confidence": 0.95,
        "recommendations": "keep a gratitude journal"
    })
