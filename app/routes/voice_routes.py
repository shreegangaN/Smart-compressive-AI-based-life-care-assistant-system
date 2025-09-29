# import os, tempfile
# from flask import Blueprint, request, jsonify
# from app.services.stt_service import SpeechToText
# from app.services.diagnosis_service import predict_disease
# from app.services.translate_service import translate_text

# voice_bp = Blueprint("voice", __name__)
# stt = SpeechToText()

# def _get_upload_file():
#     f = request.files.get("audio") or request.files.get("file")
#     if not f:
#         return None, "Missing file: send FormData with key 'audio' (preferred) or 'file'."
#     return f, None

# def _save_temp_upload(f):
#     fd, tmp_path = tempfile.mkstemp(suffix=os.path.splitext(f.filename or "")[-1] or ".wav")
#     os.close(fd); f.save(tmp_path); return tmp_path

# @voice_bp.post("/api/symptom/voice")
# def symptom_voice():
#     f, err = _get_upload_file()
#     if err:
#         return jsonify({"error": err}), 400

#     lang_hint = (request.form.get("language") or "").lower().strip() or None
#     tmp_path = _save_temp_upload(f)
#     try:
#         # 1) Transcribe (use hint if provided)
#         original_text, detected_lang = stt.transcribe(tmp_path, lang_hint=lang_hint)

#         # 2) If Kannada, translate to EN for ML
#         ml_text = original_text
#         if (detected_lang or "").startswith("kn"):
#             ml_text, _ = translate_text(original_text, src="kn", dest="en")

#         # 3) Predict
#         result = predict_disease(ml_text)

#         # 4) Translate outputs back to Kannada if necessary
#         if (detected_lang or "").startswith("kn"):
#             try:
#                 result["disease"], _ = translate_text(result["disease"], src="en", dest="kn")
#                 result["prescription"]  = [translate_text(p, src="en", dest="kn")[0] for p in result.get("prescription", [])]
#                 result["home_remedies"] = [translate_text(h, src="en", dest="kn")[0] for h in result.get("home_remedies", [])]
#             except Exception:
#                 pass

#         return jsonify({
#             "original_text": original_text,
#             "language": detected_lang or (lang_hint or "en"),
#             "ml_text": ml_text,                      # <— helpful to see what the model saw
#             **result
#         })
#     finally:
#         try: os.remove(tmp_path)
#         except Exception: pass
# app/routes/voice_routes.py
import os, tempfile, traceback
from flask import Blueprint, request, jsonify

from app.services.stt_service import SpeechToText
from app.services.diagnosis_service import predict_disease
from app.services.translate_service import translate_text

voice_bp = Blueprint("voice", __name__)
stt = SpeechToText()

def _get_upload_file():
    f = request.files.get("audio") or request.files.get("file")
    if not f:
        return None, "Missing file: send FormData with key 'audio' (preferred) or 'file'."
    return f, None

def _save_temp_upload(f):
    suffix = os.path.splitext(f.filename or "")[-1] or ".webm"
    fd, tmp_path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    f.save(tmp_path)
    return tmp_path

@voice_bp.post("/api/transcribe")
def transcribe_only():
    f, err = _get_upload_file()
    if err:
        return jsonify({"error": err}), 400
    lang_hint = (request.form.get("language") or "").strip().lower() or None
    path = _save_temp_upload(f)
    try:
        try:
            text, lang = stt.transcribe(path, lang_hint=lang_hint)
            return jsonify({"text": text, "language": lang})
        except Exception as e:
            return jsonify({"error": "STT failed", "details": str(e), "trace": traceback.format_exc()}), 500
    finally:
        try: os.remove(path)
        except Exception: pass

@voice_bp.post("/api/symptom/voice")
def symptom_voice():
    f, err = _get_upload_file()
    if err:
        return jsonify({"error": err}), 400

    lang_hint = (request.form.get("language") or "").strip().lower() or None
    path = _save_temp_upload(f)
    try:
        # 1) STT
        try:
            original_text, detected_lang = stt.transcribe(path, lang_hint=lang_hint)
        except Exception as e:
            return jsonify({"error": "STT failed", "details": str(e), "trace": traceback.format_exc()}), 500

        # 2) Kannada → English for ML
        ml_text = original_text
        if (detected_lang or "").startswith("kn"):
            try:
                ml_text, _ = translate_text(original_text, src="kn", dest="en")
            except Exception:
                ml_text = original_text  # fallback

        # 3) Predict
        try:
            result = predict_disease(ml_text)
        except Exception as e:
            return jsonify({"error": "Prediction failed", "details": str(e), "ml_text": ml_text,
                            "trace": traceback.format_exc()}), 500

        # 4) Translate back to KN for user display
        if (detected_lang or "").startswith("kn"):
            try:
                result["disease"], _ = translate_text(result["disease"], src="en", dest="kn")
                result["prescription"]  = [translate_text(p, src="en", dest="kn")[0] for p in result.get("prescription", [])]
                result["home_remedies"] = [translate_text(h, src="en", dest="kn")[0] for h in result.get("home_remedies", [])]
            except Exception:
                pass

        return jsonify({
            "original_text": original_text,
            "language": detected_lang or (lang_hint or "en"),
            "ml_text": ml_text,
            **result
        })
    finally:
        try: os.remove(path)
        except Exception: pass

# Optional: quick diagnostics
@voice_bp.get("/api/voice/diagnostics")
def voice_diagnostics():
    import shutil
    ffmpeg_on_path = shutil.which("ffmpeg")
    return jsonify({
        "ffmpeg_on_path": bool(ffmpeg_on_path),
        "ffmpeg_path": ffmpeg_on_path,
        "ffmpeg_env": os.getenv("FFMPEG_BIN"),
        "whisper_model": getattr(stt, "cfg", None).WHISPER_MODEL or "base",
        "status": "ok",
    })
