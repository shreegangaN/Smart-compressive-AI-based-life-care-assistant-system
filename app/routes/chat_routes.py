# app/routes/chat_routes.py
from flask import Blueprint, request, jsonify
from langdetect import detect
from app.services.translate_service import translate_text

chat_bp = Blueprint("chat", __name__)

@chat_bp.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    msg = (data.get("message") or "").strip()
    lang = (data.get("language") or "").strip().lower()  # <-- from client if provided
    if not msg:
        return jsonify({"error": "Message required"}), 400

    # Detect if not provided by client
    if not lang:
        try:
            lang = detect(msg)
        except Exception:
            lang = "en"

    # Very simple rules; expand as you like
    low = msg.lower()
    if "fever" in low or "ಜ್ವರ" in msg:
        reply_en = "Take paracetamol and rest well."
    elif "headache" in low or "ತಲೆ ನೋವು" in msg:
        reply_en = "Drink water and take adequate rest."
    else:
        reply_en = "I think you should drink more water."

    # Translate reply if user language is Kannada
    reply = reply_en
    if lang.startswith("kn"):
        try:
            reply, _ = translate_text(reply_en, src="en", dest="kn")
        except Exception:
            pass

    return jsonify({"message": msg, "language": lang, "reply": reply})
