"""AI Study Chatbot and runtime AI provider configuration routes."""

from __future__ import annotations

from pathlib import Path
from flask import Blueprint, jsonify, request

from config import BASE_DIR, Config
from services.openai_service import openai_service
from services.study_chatbot import ask_study_chatbot
from utils.authentication import token_required

assistant_bp = Blueprint("assistant", __name__, url_prefix="/api")


def _persist_env_updates(updates: dict[str, str]) -> None:
    """Persist non-empty AI configuration changes to backend/.env in local dev."""
    env_path = Path(BASE_DIR) / ".env"
    if not env_path.exists():
        return
    try:
        lines = env_path.read_text(encoding="utf-8").splitlines()
        seen = set()
        new_lines = []
        for line in lines:
            if "=" in line and not line.lstrip().startswith("#"):
                key = line.split("=", 1)[0].strip()
                if key in updates:
                    new_lines.append(f"{key}={updates[key]}")
                    seen.add(key)
                    continue
            new_lines.append(line)
        for key, val in updates.items():
            if key not in seen:
                new_lines.append(f"{key}={val}")
        env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    except OSError:
        pass


@assistant_bp.post("/assistant/chat")
@token_required
def chat_with_assistant():
    """Answer any technical, coding, CS, or HR student question."""
    data = request.get_json(silent=True) or {}
    question = (data.get("message") or "").strip()
    domain = (data.get("domain") or "General").strip()[:50]
    history = data.get("history") if isinstance(data.get("history"), list) else []

    if not question:
        return jsonify({"error": "Please enter a question to ask the AI Study Chatbot."}), 400
    if len(question) > 4000:
        return jsonify({"error": "Question is too long (max 4,000 characters)."}), 400

    reply = ask_study_chatbot(question=question, domain=domain, history=history)
    return jsonify(reply), 200


@assistant_bp.get("/ai/status")
@token_required
def ai_status():
    """Return current AI provider status without exposing API secrets."""
    return jsonify(openai_service.get_provider_status()), 200


@assistant_bp.post("/ai/configure")
@token_required
def configure_ai():
    """Allow configuring Gemini, OpenAI, Ollama, or Local NLP provider in the running server."""
    data = request.get_json(silent=True) or {}
    provider = (data.get("ai_provider") or "").strip().lower()
    if provider not in {"openai", "gemini", "ollama", "local"}:
        return (
            jsonify({"error": "ai_provider must be one of: openai, gemini, ollama, local."}),
            400,
        )

    env_updates: dict[str, str] = {"AI_PROVIDER": provider}
    Config.AI_PROVIDER = provider

    if "openai_api_key" in data and str(data["openai_api_key"]).strip():
        Config.OPENAI_API_KEY = str(data["openai_api_key"]).strip()
        env_updates["OPENAI_API_KEY"] = Config.OPENAI_API_KEY

    if "gemini_api_key" in data and str(data["gemini_api_key"]).strip():
        Config.GEMINI_API_KEY = str(data["gemini_api_key"]).strip()
        env_updates["GEMINI_API_KEY"] = Config.GEMINI_API_KEY

    if "ollama_api_key" in data and str(data["ollama_api_key"]).strip():
        Config.OLLAMA_API_KEY = str(data["ollama_api_key"]).strip()
        env_updates["OLLAMA_API_KEY"] = Config.OLLAMA_API_KEY

    if "ollama_base_url" in data and str(data["ollama_base_url"]).strip():
        Config.OLLAMA_BASE_URL = str(data["ollama_base_url"]).strip()
        env_updates["OLLAMA_BASE_URL"] = Config.OLLAMA_BASE_URL

    if "ollama_model" in data and str(data["ollama_model"]).strip():
        Config.OLLAMA_MODEL = str(data["ollama_model"]).strip()
        env_updates["OLLAMA_MODEL"] = Config.OLLAMA_MODEL

    if Config.FLASK_ENV == "development":
        _persist_env_updates(env_updates)

    return jsonify(openai_service.get_provider_status()), 200
