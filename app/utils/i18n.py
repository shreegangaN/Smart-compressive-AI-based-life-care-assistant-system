# # app/utils/i18n.py
# # app/utils/i18n.py
# from typing import Dict

# from app.services.translate_service import detect_language, translate_text

# SUPPORTED = {"en", "kn"}

# def normalize_for_ml(text: str, language_hint: str | None = None) -> Dict:
#     """
#     If Kannada, translate -> English for ML.
#     Returns dict with fields to include in your API response.
#     """
#     text = text.strip()
#     lang = language_hint or detect_language(text)
#     lang = lang if lang in SUPPORTED else "en"

#     if lang == "kn":
#         en_text, _ = translate_text(text, src="kn", dest="en")
#         return {
#             "original_text": text,
#             "original_lang": "kn",
#             "ml_text": en_text,
#             "ml_lang": "en",
#             "translated_back_to_user_lang": None,  # fill later if needed
#         }
#     else:
#         return {
#             "original_text": text,
#             "original_lang": "en",
#             "ml_text": text,
#             "ml_lang": "en",
#             "translated_back_to_user_lang": None,
#         }

# def translate_response_to_user_lang(payload: Dict, user_lang: str) -> Dict:
#     """
#     If user_lang is 'kn', translate textual fields back.
#     """
#     if user_lang != "kn":
#         return payload

#     out = payload.copy()
#     fields = ["disease", "explanation"]
#     for f in fields:
#         if f in out and isinstance(out[f], str) and out[f]:
#             kn, _ = translate_text(out[f], src="en", dest="kn")
#             out[f] = kn

#     # lists: prescription, home_remedies
#     for f in ["prescription", "home_remedies"]:
#         if f in out and isinstance(out[f], list):
#             kn_list = []
#             for item in out[f]:
#                 kn_item, _ = translate_text(str(item), src="en", dest="kn")
#                 kn_list.append(kn_item)
#             out[f] = kn_list
#     return out
from typing import Dict
from app.services.translate_service import detect_language, translate_text

SUPPORTED = {"en", "kn"}

def normalize_for_ml(text: str, language_hint: str | None = None) -> Dict:
    text = text.strip()
    lang = language_hint or detect_language(text)
    lang = lang if lang in SUPPORTED else "en"

    if lang == "kn":
        en_text, _ = translate_text(text, src="kn", dest="en")
        return {
            "original_text": text,
            "original_lang": "kn",
            "ml_text": en_text,
            "ml_lang": "en",
        }
    else:
        return {
            "original_text": text,
            "original_lang": "en",
            "ml_text": text,
            "ml_lang": "en",
        }

def translate_response_to_user_lang(payload: Dict, user_lang: str) -> Dict:
    if user_lang != "kn":
        return payload

    out = payload.copy()
    fields = ["disease", "explanation"]
    for f in fields:
        if f in out and isinstance(out[f], str) and out[f]:
            kn, _ = translate_text(out[f], src="en", dest="kn")
            out[f] = kn

    for f in ["prescription", "home_remedies"]:
        if f in out and isinstance(out[f], list):
            out[f] = [translate_text(str(item), src="en", dest="kn")[0] for item in out[f]]

    return out
