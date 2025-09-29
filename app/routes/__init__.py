# app/routes/__init__.py
from .health_routes import health_bp
from .dbcheck_routes import dbcheck_bp
from .auth_routes import auth_bp
from .history_routes import history_bp
from .symptom_routes import symptom_bp
from .voice_routes import voice_bp
from .video_routes import video_bp
from .chat_routes import chat_bp
from .emotion_routes import emotion_bp
from .doctor_routes import doctor_bp
from .emergency_routes import emergency_bp
from .report_routes import report_bp
from .reminder_routes import reminder_bp
from .diagnose import diagnose_bp   # ✅ add this
from .faq import faq_bp


ALL_BLUEPRINTS = [
    health_bp,
    dbcheck_bp,
    auth_bp,
    history_bp,
    symptom_bp,
    voice_bp,
    video_bp,
    chat_bp,
    emotion_bp,
    doctor_bp,
    emergency_bp,
    report_bp,
    reminder_bp,
    diagnose_bp, 
    faq_bp, 
                                   # ✅ add this
]

def register_all(app):
    for bp in ALL_BLUEPRINTS:
        app.register_blueprint(bp)
