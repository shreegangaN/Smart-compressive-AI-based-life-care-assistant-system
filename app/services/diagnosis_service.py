# import json
# import re
# import joblib
# from pathlib import Path

# BASE_DIR = Path(__file__).resolve().parents[1]   # .../app
# ML_DIR   = BASE_DIR / "ml" / "models"
# DATA_DIR = BASE_DIR / "data"

# CLF_PATH   = ML_DIR / "clf.pkl"
# TFIDF_PATH = ML_DIR / "tfidf.pkl"
# PRESC_PATH = DATA_DIR / "prescriptions.json"

# _model = None
# _vectorizer = None
# _prescriptions = None

# # --- Synonym/normalization map (EN + basic KN) ---
# _SYNONYMS = {
#     # English
#     r"\bhigh temperature\b": "fever",
#     r"\btemperature\b": "fever",
#     r"\bthroat\s*pain\b": "sore throat",
#     r"\bbody\s*ache\b": "body pain",
#     r"\baches?\b": "pain",
#     r"\bbreathlessness\b": "shortness of breath",
#     r"\bdyspnea\b": "shortness of breath",
#     r"\bphlegm\b": "mucus",
#     r"\bhead\s*ache\b": "headache",

#     # Kannada → English (basic)
#     "ಜ್ವರ": "fever",
#     "ಕೆಮ್ಮು": "cough",
#     "ಗಂಟಲು ನೋವು": "sore throat",
#     "ದೇಹದ ನೋವು": "body pain",
#     "ಉಸಿರಾಟದ ತೊಂದರೆ": "shortness of breath",
#     "ತಲೆ ನೋವು": "headache",
#     "ಅತಿಸಾರ": "diarrhea",
#     "ಓಕು": "vomiting",
# }

# # --- Rule helpers ---
# def _count_present(norm_text: str, keywords: list[str]) -> int:
#     words = set(norm_text.split())
#     return sum(1 for k in keywords if k in words or k in norm_text)

# _RULES = [
#     # Common Cold: any 2+ typical symptoms
#     (["sneezing", "sore throat", "runny nose", "mild fever", "body pain"], "Common Cold", 0.62),

#     # Pneumonia
#     (["fever", "cough", "shortness of breath", "mucus", "chest pain"], "Pneumonia", 0.60),

#     # Tonsillitis
#     (["sore throat", "fever", "pain", "swallow"], "Tonsillitis", 0.58),

#     # Heart attack - keep strong rule
#     (["chest pain", "shortness of breath", "sweating"], "Heart Attack", 0.85),
# ]

# def _normalize_en(text: str) -> str:
#     if not isinstance(text, str):
#         return ""
#     t = text.lower()
#     t = re.sub(r"[;,\|/]+", " ", t)
#     t = re.sub(r"\s+", " ", t).strip()
#     for src, dst in _SYNONYMS.items():
#         t = re.sub(src, dst, t)
#     return t

# def get_model():
#     global _model
#     if _model is None:
#         if not CLF_PATH.exists():
#             raise FileNotFoundError(f"Model not found at {CLF_PATH}")
#         _model = joblib.load(CLF_PATH)
#     return _model

# def get_vectorizer():
#     global _vectorizer
#     if _vectorizer is None:
#         if not TFIDF_PATH.exists():
#             raise FileNotFoundError(f"Vectorizer not found at {TFIDF_PATH}")
#         _vectorizer = joblib.load(TFIDF_PATH)
#     return _vectorizer

# def get_prescriptions():
#     global _prescriptions
#     if _prescriptions is None:
#         if PRESC_PATH.exists():
#             raw = json.loads(PRESC_PATH.read_text(encoding="utf-8"))
#             if isinstance(raw, dict):
#                 _prescriptions = raw
#             elif isinstance(raw, list):
#                 _prescriptions = {entry["disease"]: entry for entry in raw if "disease" in entry}
#             else:
#                 _prescriptions = {}
#         else:
#             _prescriptions = {}
#     return _prescriptions

# def _rule_fallback(norm_text: str):
#     for keys, label, conf in _RULES:
#         # if at least 2 symptoms present (or all, for short rules)
#         required = 2 if len(keys) >= 3 else 1
#         if _count_present(norm_text, keys) >= required:
#             return label, conf
#     return None, None

# def predict_disease(text: str):
#     """
#     Input: English ideally (routes translate Kannada -> English).
#     Output: dict with disease, confidence %, emergency_flag, prescription[], home_remedies[], normalized.
#     """
#     model = get_model()
#     vec = get_vectorizer()
#     presc = get_prescriptions()

#     norm = _normalize_en(text)

#     # model prediction
#     X = vec.transform([norm])
#     proba = model.predict_proba(X)[0]
#     classes = model.classes_
#     i = int(proba.argmax())
#     pred = classes[i]
#     prob = float(proba[i])  # 0..1

#     # emergency keywords (after normalization)
#     emergency_flag = any(k in norm for k in [
#         "chest pain", "shortness of breath", "unconscious", "severe bleeding"
#     ])

#     # rule fallback when confidence is low
#     if prob < 0.45:
#         r_label, r_conf = _rule_fallback(norm)
#         if r_label:
#             pred, prob = r_label, r_conf

#     # final “uncertain” fallback only if still very low
#     if prob < 0.25:
#         pred = "Uncertain diagnosis"

#     info = presc.get(pred, {
#         "prescription": ["Please consult a doctor"],
#         "home_remedies": ["—"],
#     })

#     return {
#         "disease": pred,
#         "confidence": round(prob * 100, 2),
#         "emergency_flag": emergency_flag,
#         "prescription": info.get("prescription", []),
#         "home_remedies": info.get("home_remedies", []),
#         "normalized": norm,
#     }
import json, re
from pathlib import Path
from typing import Dict, List
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
ML_DIR   = BASE_DIR / "ml" / "models"
CSV_PATH = BASE_DIR / "ml" / "data" / "disease_prescriptions.csv"
JSON_PATH= BASE_DIR / "data" / "prescriptions.json"

CLF_PATH   = ML_DIR / "clf.pkl"
TFIDF_PATH = ML_DIR / "tfidf.pkl"

_model, _vectorizer = None, None
_lookup: Dict[str, Dict] | None = None
_symptom_index: Dict[str, List[str]] | None = None

# Synonyms (EN + KN)
_SYNONYMS = [
    (r"\bhigh temperature\b", "fever"),
    (r"\btemperature\b", "fever"),
    (r"\bbody\s*ache\b", "body pain"),
    (r"\baches?\b", "pain"),
    ("ಜ್ವರ", "fever"),
    ("ಕೆಮ್ಮು", "cough"),
    ("ಗಂಟಲು ನೋವು", "sore throat"),
    ("ದೇಹದ ನೋವು", "body pain"),
    ("ಉಸಿರಾಟದ ತೊಂದರೆ", "shortness of breath"),
    ("ತಲೆ ನೋವು", "headache"),
    ("ವಾಂತಿ", "vomiting"),
    ("ಅತಿಸಾರ", "diarrhea"),
]

EMERGENCY_TERMS = ["chest pain", "shortness of breath", "unconscious", "severe bleeding"]

def _normalize(text: str) -> str:
    t = text.lower()
    t = re.sub(r"[;,\|/]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    for pat, repl in _SYNONYMS:
        t = re.sub(pat, repl, t)
    return t

def _to_tokens(text: str) -> List[str]:
    return re.sub(r"[^a-z\s]", " ", text).split()

def get_model():
    global _model
    if _model is None:
        _model = joblib.load(CLF_PATH)
    return _model

def get_vectorizer():
    global _vectorizer
    if _vectorizer is None:
        _vectorizer = joblib.load(TFIDF_PATH)
    return _vectorizer

def get_lookup():
    global _lookup
    if _lookup: return _lookup
    _lookup = {}

    # JSON bilingual
    if JSON_PATH.exists():
        raw = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        for entry in raw:
            name = entry["disease"].strip()
            _lookup[name] = {
                "symptoms": entry.get("symptoms", {}),
                "prescription": entry.get("prescription", {}),
                "home_remedies": entry.get("home_remedies", {}),
            }

    # CSV fallback
    if CSV_PATH.exists():
        df = pd.read_csv(CSV_PATH, encoding="utf-8")
        for _, row in df.iterrows():
            name = str(row["Disease"]).strip()
            pres = str(row.get("Prescription", ""))
            rems = str(row.get("HomeRemedies", ""))
            if name not in _lookup:
                _lookup[name] = {}
            if "prescription" not in _lookup[name]:
                _lookup[name]["prescription"] = {"en": [s.strip() for s in pres.split(";") if s.strip()]}
            if "home_remedies" not in _lookup[name]:
                _lookup[name]["home_remedies"] = {"en": [s.strip() for s in rems.split(";") if s.strip()]}
    return _lookup

def get_symptom_index():
    global _symptom_index
    if _symptom_index: return _symptom_index
    idx = {}
    if JSON_PATH.exists():
        raw = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        for entry in raw:
            disease = entry["disease"].strip()
            syms = entry.get("symptoms", {}).get("en", [])
            idx[disease] = [_normalize(s) for s in syms]
    _symptom_index = idx
    return _symptom_index

def _symptom_overlap(user_tokens: List[str], disease_tokens: List[str]) -> float:
    A, B = set(user_tokens), set(disease_tokens)
    return len(A & B) / max(1, len(A | B))

def predict_disease(text: str) -> Dict:
    norm = _normalize(text)
    tokens = _to_tokens(norm)

    # ML prediction
    vec, clf = get_vectorizer(), get_model()
    proba = clf.predict_proba(vec.transform([norm]))[0]
    ml_label = clf.classes_[proba.argmax()]
    ml_score = float(proba.max())

    # Symptom overlap
    overlaps = {d: _symptom_overlap(tokens, toks) for d, toks in get_symptom_index().items()}
    best_overlap, best_disease = max(((s, d) for d, s in overlaps.items()), default=(0, None))

    # Ensemble
    final_label, final_score = ml_label, ml_score
    if best_overlap > 0.3 and (best_overlap > ml_score):
        final_label, final_score = best_disease, best_overlap

    # Emergency
    emergency = any(k in norm for k in EMERGENCY_TERMS)

    # Lookup
    lookup = get_lookup().get(final_label, {})
    pres = lookup.get("prescription", {}).get("en", ["Please consult a doctor"])
    rems = lookup.get("home_remedies", {}).get("en", ["—"])

    return {
        "disease": final_label,
        "confidence": round(final_score * 100, 2),
        "emergency_flag": emergency,
        "prescription": pres,
        "home_remedies": rems,
        "normalized": norm,
        "tokens": tokens,
    }
