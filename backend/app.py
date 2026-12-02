"""Main Flask application factory and API server entry point."""

from __future__ import annotations

import logging
from flask import Flask, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.exceptions import RequestEntityTooLarge

from config import Config
from models.db import get_db, is_using_mock
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.evaluation_routes import evaluation_bp
from routes.interview_routes import interview_bp
from services.openai_service import AIConfigurationError, AIServiceError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def create_app(testing: bool = False) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = Config.MAX_CONTENT_LENGTH
    app.config["TESTING"] = testing

    CORS(
        app,
        resources={r"/api/*": {"origins": Config.CORS_ORIGINS}},
        supports_credentials=True,
    )

    Limiter(
        get_remote_address,
        app=app,
        default_limits=[Config.RATELIMIT_DEFAULT] if not testing else [],
        storage_uri="memory://",
    )

    # Initialize database connection & indexes on startup
    get_db(force_mock=testing)

    # Register modular blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(interview_bp)
    app.register_blueprint(evaluation_bp)

    @app.get("/api/health")
    def health():
        active_provider = "openai"
        if Config.AI_PROVIDER in {"gemini", "ollama"}:
            active_provider = Config.AI_PROVIDER
        elif not Config.OPENAI_API_KEY:
            if Config.GEMINI_API_KEY:
                active_provider = "gemini"
            elif Config.OLLAMA_API_KEY:
                active_provider = "ollama"

        ai_configured = (
            bool(Config.GEMINI_API_KEY)
            if active_provider == "gemini"
            else (
                bool(Config.OLLAMA_API_KEY) or "localhost" in Config.OLLAMA_BASE_URL
                if active_provider == "ollama"
                else bool(Config.OPENAI_API_KEY)
            )
        )
        model_name = (
            Config.GEMINI_MODEL
            if active_provider == "gemini"
            else (Config.OLLAMA_MODEL if active_provider == "ollama" else Config.OPENAI_MODEL)
        )
        return (
            jsonify(
                {
                    "status": "ok",
                    "ai_provider": active_provider,
                    "ai_configured": ai_configured,
                    "openai_configured": bool(Config.OPENAI_API_KEY),
                    "database_mode": "mongomock" if is_using_mock() else "mongodb",
                    "model": model_name,
                }
            ),
            200,
        )

    @app.errorhandler(AIConfigurationError)
    def handle_ai_config_error(exc):
        return jsonify({"error": str(exc), "code": "AI_NOT_CONFIGURED"}), 503

    @app.errorhandler(AIServiceError)
    def handle_ai_service_error(exc):
        return jsonify({"error": str(exc), "code": "AI_SERVICE_ERROR"}), 502

    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(_exc):
        return (
            jsonify(
                {
                    "error": f"Uploaded file exceeds the {Config.MAX_RESUME_SIZE_MB} MB limit."
                }
            ),
            413,
        )

    @app.errorhandler(429)
    def handle_rate_limit(_exc):
        return jsonify({"error": "Too many requests. Please slow down and try again."}), 429

    @app.errorhandler(404)
    def handle_not_found(_exc):
        return jsonify({"error": "Endpoint not found."}), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.FLASK_ENV == "development")
