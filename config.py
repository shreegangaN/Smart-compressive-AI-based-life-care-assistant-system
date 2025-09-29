# app/config.py
import os
from typing import List


def _split_csv(val: str | None) -> List[str]:
    if not val:
        return []
    return [v.strip() for v in val.split(",") if v.strip()]


def _as_bool(val: str | None, default: bool = False) -> bool:
    if val is None:
        return default
    return val.strip().lower() in {"1", "true", "yes", "y", "on"}


def _as_int(val: str | None, default: int) -> int:
    try:
        return int(val) if val is not None else default
    except ValueError:
        return default


class AppConfig:
    """Central config loaded from environment variables."""

    def __init__(self):
        # --- Flask ---
        self.FLASK_ENV = os.getenv("FLASK_ENV", "development")
        self.FLASK_DEBUG = _as_bool(os.getenv("FLASK_DEBUG"), default=False)
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = _as_int(os.getenv("PORT"), 5000)

        # Optional: flasgger tweaks (Swagger UI at /apidocs)
        self.SWAGGER = {
            "uiversion": 3,
            "title": "Smart Life Care API",
        }

        # --- CORS ---
        self.CORS_ORIGINS = os.getenv(
            "CORS_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000"
        )
        self.CORS_ORIGINS_LIST = _split_csv(self.CORS_ORIGINS)

        # --- Security ---
        self.JWT_SECRET = os.getenv("JWT_SECRET", "changeme")
        self.JWT_EXPIRE_MIN = _as_int(os.getenv("JWT_EXPIRE_MIN"), 1440)

        # --- Database toggle ---
        # sqlite (default) or mongo
        self.DB_BACKEND = os.getenv("DB_BACKEND", "sqlite").lower()

        # SQLite
        self.SQLITE_PATH = os.getenv("SQLITE_PATH", "app/data/smart_life_care.db")

        # Mongo (Atlas)
        # self.MONGO_URI = os.getenv("MONGO_URI")
        # self.MONGO_DB = os.getenv("MONGO_DB", "smart_life_care")

        # --- ML artifacts ---
        self.ML_TFIDF_PATH = os.getenv("ML_TFIDF_PATH", "app/ml/models/tfidf.pkl")
        self.ML_CLF_PATH = os.getenv("ML_CLF_PATH", "app/ml/models/clf.pkl")
        self.ML_LABEL_INDEX = os.getenv("ML_LABEL_INDEX", "app/ml/label_index.json")

        # --- Speech-to-Text ---
        self.STT_ENGINE = os.getenv("STT_ENGINE", "faster-whisper")  # or "vosk"
        self.WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
        self.VOSK_MODEL_DIR = os.getenv("VOSK_MODEL_DIR", "./models/vosk/kn-en")

        # --- Translation ---
        # "libretranslate" or "googletrans"
        self.TRANSLATE_ENGINE = os.getenv("TRANSLATE_ENGINE", "googletrans")
        self.LIBRETRANSLATE_URL = os.getenv("LIBRETRANSLATE_URL", "http://localhost:5005")
        self.LIBRETRANSLATE_API_KEY = os.getenv("LIBRETRANSLATE_API_KEY")

        # --- PDF ---
        self.PDF_ENGINE = os.getenv("PDF_ENGINE", "reportlab")

        # --- Scheduler ---
        # "memory" (default) or "mongo" if you later add a MongoJobStore
        self.SCHEDULER_STORE = os.getenv("SCHEDULER_STORE", "memory")

        # --- External Integrations (placeholders) ---
        self.GOOGLE_MAPS_KEY = os.getenv("GOOGLE_MAPS_KEY")
        self.OSM_BASE_URL = os.getenv("OSM_BASE_URL", "https://overpass-api.de/api/interpreter")
        self.JITSI_BASE_URL = os.getenv("JITSI_BASE_URL", "https://meet.jit.si")

        self.SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.SMTP_PORT = _as_int(os.getenv("SMTP_PORT"), 587)
        self.SMTP_USER = os.getenv("SMTP_USER")
        self.SMTP_PASS = os.getenv("SMTP_PASS")
        self.ALERT_EMAIL_TO = os.getenv("ALERT_EMAIL_TO")

        self.TWILIO_SID = os.getenv("TWILIO_SID")
        self.TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
        self.TWILIO_FROM = os.getenv("TWILIO_FROM")
        self.ALERT_SMS_TO = os.getenv("ALERT_SMS_TO")
