
# # app/routes/symptom_routes.py (only the handler)
# from flask import Blueprint, request, jsonify
# from app.services.nlp_service import DiseasePredictor
# from app.utils.i18n import normalize_for_ml, translate_response_to_user_lang

# symptom_bp = Blueprint("symptom", __name__)
# _predictor = DiseasePredictor()

# EMERGENCY_KEYWORDS = ("chest pain", "seizure", "unconscious", "stroke", "severe breathlessness")

# @symptom_bp.post("/api/symptom/analyze")
# def analyze_symptom():
#     data = request.get_json(silent=True) or {}
#     text = (data.get("text") or "").strip()
#     language = (data.get("language") or "").strip().lower() or None
#     if not text:
#         return jsonify({"error": "text is required"}), 400

#     pipe = normalize_for_ml(text, language_hint=language)
#     res = _predictor.predict(pipe["ml_text"])

#     low = pipe["original_text"].lower()
#     emergency = any(k in low for k in EMERGENCY_KEYWORDS)

#     payload = {
#         "disease": res["disease"],
#         "confidence": res["confidence"],
#         "prescription": res.get("prescription", []),
#         "home_remedies": res.get("home_remedies", []),
#         "emergency_flag": emergency,
#         "explanation": "ML prediction from your symptom text",
#         "original_text": pipe["original_text"],
#         "original_lang": pipe["original_lang"],
#     }

#     # translate back if needed
#     payload = translate_response_to_user_lang(payload, user_lang=pipe["original_lang"])
#     return jsonify(payload)
from flask import Blueprint, request, jsonify
from app.services.diagnosis_service import predict_disease
from app.utils.i18n import normalize_for_ml, translate_response_to_user_lang

symptom_bp = Blueprint("symptom", __name__)

EMERGENCY_KEYWORDS = ("chest pain", "seizure", "unconscious", "stroke", "severe breathlessness")

@symptom_bp.post("/api/symptom/analyze")
def analyze_symptom():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    language = (data.get("language") or "").strip().lower() or None
    if not text:
        return jsonify({"error": "text is required"}), 400

    pipe = normalize_for_ml(text, language_hint=language)
    res = predict_disease(pipe["ml_text"])

    emergency = any(k in pipe["original_text"].lower() for k in EMERGENCY_KEYWORDS)

    payload = {
        "disease": res["disease"],
        "confidence": res["confidence"],
        "prescription": res.get("prescription", []),
        "home_remedies": res.get("home_remedies", []),
        "emergency_flag": emergency,
        "explanation": "ML prediction from your symptom text",
        "original_text": pipe["original_text"],
        "original_lang": pipe["original_lang"],
    }

    payload = translate_response_to_user_lang(payload, user_lang=pipe["original_lang"])
    return jsonify(payload)
