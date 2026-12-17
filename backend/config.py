"""Centralized configuration loader for the AI Interview Simulator backend."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Application configuration loaded from environment variables."""

    FLASK_ENV: str = os.getenv("FLASK_ENV", "development")
    PORT: int = int(os.getenv("PORT", "5000"))
    HOST: str = os.getenv("HOST", "127.0.0.1")

    JWT_SECRET_KEY: str = os.getenv(
        "JWT_SECRET_KEY", "ai-interview-simulator-dev-jwt-secret-change-in-prod-2026"
    )
    JWT_EXPIRES_HOURS: int = int(os.getenv("JWT_EXPIRES_HOURS", "24"))

    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]

    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "openai").strip().lower()
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "").strip()
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip()
    OPENAI_EVAL_MODEL: str = os.getenv("OPENAI_EVAL_MODEL", "gpt-4.1-mini").strip()
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3-flash-preview").strip()
    OLLAMA_API_KEY: str = os.getenv("OLLAMA_API_KEY", "").strip()
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "https://ollama.com/v1").strip()
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2").strip()
    ALLOW_LOCAL_TRAINED_FALLBACK: bool = (
        os.getenv("ALLOW_LOCAL_TRAINED_FALLBACK", "true").lower() == "true"
    )

    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017").strip()
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "ai_interview_simulator").strip()
    USE_MONGOMOCK_FALLBACK: bool = (
        os.getenv("USE_MONGOMOCK_FALLBACK", "true").lower() == "true"
    )

    MAX_RESUME_SIZE_MB: int = int(os.getenv("MAX_RESUME_SIZE_MB", "5"))
    MAX_CONTENT_LENGTH: int = MAX_RESUME_SIZE_MB * 1024 * 1024
    RATELIMIT_DEFAULT: str = os.getenv("RATELIMIT_DEFAULT", "120 per minute")
