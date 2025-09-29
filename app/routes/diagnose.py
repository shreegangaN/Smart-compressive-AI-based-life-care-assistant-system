# from flask import Blueprint, request, jsonify
# from app.services.diagnosis_service import predict_disease
# from app.services.translate_service import detect_language, translate_text

# diagnose_bp = Blueprint("diagnose", __name__)

# @diagnose_bp.post("/api/diagnose")
# def diagnose():
#     """
#     Text-only path (no audio):
#     body: { text, language? }
#     """
#     data = request.get_json(silent=True) or {}
#     text = (data.get("text") or "").strip()
#     lang_hint = (data.get("language") or "").strip().lower()

#     if not text:
#         return jsonify({"error": "No symptoms provided"}), 400

#     # 1) detect language (fallback to hint)
#     lang = lang_hint or detect_language(text)

#     # 2) translate to EN for ML if needed
#     ml_text = text
#     if not lang.startswith("en"):
#         ml_text, _ = translate_text(text, src="auto", dest="en")

#     # 3) predict in EN
#     result = predict_disease(ml_text)

#     # 4) translate back if original was Kannada
#     if lang.startswith("kn"):
#         try:
#             result["disease"], _ = translate_text(result["disease"], src="en", dest="kn")
#             result["prescription"]  = [translate_text(p, src="en", dest="kn")[0] for p in result.get("prescription", [])]
#             result["home_remedies"] = [translate_text(h, src="en", dest="kn")[0] for h in result.get("home_remedies", [])]
#         except Exception:
#             pass

#     return jsonify({
#         "original_lang": lang,
#         "ml_text": ml_text,  # what the model actually saw
#         **result
#     }), 200
from flask import Blueprint, request, jsonify
from app.services.diagnosis_service import predict_disease
from app.services.translate_service import detect_language, translate_text

diagnose_bp = Blueprint("diagnose", __name__)

@diagnose_bp.post("/api/diagnose")
def diagnose():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "No symptoms provided"}), 400

    lang = (data.get("language") or detect_language(text)).lower()
    ml_text = text

    if lang.startswith("kn"):
        ml_text, _ = translate_text(text, src="auto", dest="en")

    result = predict_disease(ml_text)

    if lang.startswith("kn"):
        try:
            result["disease"], _ = translate_text(result["disease"], src="en", dest="kn")
            result["prescription"] = [translate_text(p, src="en", dest="kn")[0] for p in result["prescription"]]
            result["home_remedies"] = [translate_text(h, src="en", dest="kn")[0] for h in result["home_remedies"]]
        except Exception:
            pass

    return jsonify({
        "original_lang": lang,
        "ml_text": ml_text,
        **result
    }), 200
