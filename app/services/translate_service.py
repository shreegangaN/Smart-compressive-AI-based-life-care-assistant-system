# app/services/translate_service.py
from typing import Tuple
from langdetect import detect
from googletrans import Translator

# Initialize Google Translate client
_translator = Translator(service_urls=["translate.googleapis.com"])

def detect_language(text: str) -> str:
    """
    Detect language code (like 'en', 'kn').
    Fallback: 'en'.
    """
    try:
        code = detect(text or "")
        return (code or "en").lower()
    except Exception:
        return "en"

def translate_text(text: str, src: str = "auto", dest: str = "en") -> Tuple[str, str]:
    """
    Translate text from src → dest.
    Returns (translated_text, detected_source_lang).
    If translation fails, return original text and source.
    """
    try:
        if not text:
            return "", (src if src != "auto" else "en")

        # Detect language automatically if needed
        if src == "auto":
            src = detect_language(text)

        # If already same language, skip translation
        if (src or "en").lower().startswith(dest.lower()):
            return text, src

        res = _translator.translate(text, src=src, dest=dest)
        return res.text, src

    except Exception:
        return text, (src if src != "auto" else "en")
