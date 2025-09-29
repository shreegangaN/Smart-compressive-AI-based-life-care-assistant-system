# import warnings, logging
# from flask import Flask
# from flask_cors import CORS
# from config import AppConfig
# from app.models.repo import Repo

# # Suppress noisy logs
# warnings.filterwarnings("ignore")
# for lg in ["werkzeug", "ctranslate2", "huggingface_hub", "faster_whisper"]:
#     logging.getLogger(lg).setLevel(logging.ERROR)


# def create_app():
#     app = Flask(__name__)
#     CORS(app)  # allow frontend requests
#     cfg = AppConfig()              # must provide SQLITE_PATH
#     Repo.init(cfg)  
#     # ---- Register Blueprints (routes) ----
#     from app.routes.diagnose import diagnose_bp
#     from app.routes.doctor_routes import doctor_bp
#     from app.routes.voice_routes import voice_bp
#     from app.routes.chat_routes import chat_bp
#     from app.routes.emergency_routes import emergency_bp
#     from app.routes.video_routes import video_bp
#     from app.routes.reminder_routes import reminder_bp
#     from app.routes.symptom_routes import symptom_bp
#     from app.routes.history_routes import history_bp
#     from app.routes.report_routes import report_bp
    
#     from app.routes.emotion_routes import emotion_bp


#     app.register_blueprint(diagnose_bp)
#     app.register_blueprint(doctor_bp)
#     app.register_blueprint(voice_bp)
#     app.register_blueprint(chat_bp)
#     app.register_blueprint(emergency_bp)
#     app.register_blueprint(video_bp)
#     app.register_blueprint(reminder_bp)
#     app.register_blueprint(symptom_bp)
#     app.register_blueprint(history_bp)
#     app.register_blueprint(report_bp)
    
#     app.register_blueprint(emotion_bp)

#     @app.route("/ping")
#     def ping():
#         return {"status": "ok", "message": "Backend running"}

#     return app


# if __name__ == "__main__":
#     app = create_app()
#     app.run(host="127.0.0.1", port=5000, debug=True)
# run.py
import warnings, logging
from app import create_app  # <-- uses the factory that already calls register_all

# Suppress noisy logs (optional)
warnings.filterwarnings("ignore")
for lg in ["werkzeug", "ctranslate2", "huggingface_hub", "faster_whisper"]:
    logging.getLogger(lg).setLevel(logging.ERROR)

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
