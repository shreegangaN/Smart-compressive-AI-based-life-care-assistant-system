# # app/__init__.py
# import os
# from flask import Flask, jsonify
# from flask_cors import CORS
# from dotenv import load_dotenv
# from flasgger import Swagger
# from config import AppConfig  
# from app.models.repo import Repo

# from .utils.logger import configure_logging

# def create_app() -> Flask:
#     # env + logging
#     load_dotenv()
#     configure_logging()

#     app = Flask(__name__)
#     cfg = AppConfig()
#     app.config.from_object(cfg)
#     Repo.init(cfg)

#     # CORS
#     CORS(app, resources={
#         r"/api/*": {"origins": cfg.CORS_ORIGINS_LIST},
#         r"/ping": {"origins": cfg.CORS_ORIGINS_LIST},
#     })

#     # Swagger (reads app/docs/openapi.yml)
#     BASE_DIR = os.path.abspath(os.path.dirname(__file__))
#     swagger_path = os.path.join(BASE_DIR, "docs", "openapi.yml")

#     Swagger(app, template_file=swagger_path)

#     # Register all routes
#     from .routes import register_all
#     register_all(app)

#     # ✅ Print all registered routes (for debugging)
#     print("✅ Registered routes:")
#     for r in app.url_map.iter_rules():
#         print(" -", r.rule)

#     # Errors
#     @app.errorhandler(404)
#     def not_found(_):
#         return jsonify({"error": "Not found"}), 404

#     @app.errorhandler(500)
#     def server_error(e):
#         app.logger.exception("Server error: %s", e)
#         return jsonify({"error": "Internal server error"}), 500

#     return app
# app/__init__.py
import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from flasgger import Swagger
from config import AppConfig  
from .utils.logger import configure_logging

def create_app() -> Flask:
    # Load env + logging
    load_dotenv()
    configure_logging()

    app = Flask(__name__)
    cfg = AppConfig()
    app.config.from_object(cfg)

    # --- Init DB inside factory ---
    from app.models.repo import Repo
    Repo.init(cfg)

    # --- CORS ---
    CORS(app, resources={
        r"/api/*": {"origins": cfg.CORS_ORIGINS_LIST},
        r"/ping": {"origins": cfg.CORS_ORIGINS_LIST},
    })

    # --- Swagger docs ---
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    swagger_path = os.path.join(BASE_DIR, "docs", "openapi.yml")
    Swagger(app, template_file=swagger_path)

    # --- Register routes ---
    from .routes import register_all
    register_all(app)

    # Debug: print routes
    # print("✅ Registered routes:")
    # for r in app.url_map.iter_rules():
    #     print(" -", r.rule)

    # --- Error handlers ---
    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception("Server error: %s", e)
        return jsonify({"error": "Internal server error"}), 500

    return app
