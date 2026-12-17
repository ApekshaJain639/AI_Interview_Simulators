"""OpenAI Responses API integration with Gemini, Ollama, and trained local NLP fallback."""

from __future__ import annotations

import json
import logging
from typing import Any, Optional

from openai import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from config import Config
from services.local_ai_engine import local_ai_engine

logger = logging.getLogger(__name__)


GEMINI_FALLBACK_MODELS = [
    "gemini-3-flash-preview",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
]


def _parse_json_text(raw_text: str) -> dict[str, Any]:
    """Strip optional markdown fences and parse JSON safely."""
    cleaned = (raw_text or "").strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return json.loads(cleaned)


class AIConfigurationError(Exception):
    """Raised when an AI provider key is missing or invalid."""


class AIServiceError(Exception):
    """Raised when an upstream AI API call fails or returns invalid data."""


class OpenAIService:
    """Unified AI service supporting OpenAI Responses API, Gemini, Ollama, and Local NLP."""

    def __init__(self, client: Optional[OpenAI] = None):
        self._injected_client = client

    def _get_client(self) -> OpenAI:
        if self._injected_client is not None:
            return self._injected_client
        api_key = Config.OPENAI_API_KEY
        if not api_key:
            raise AIConfigurationError(
                "OPENAI_API_KEY is not configured. Add an OpenAI, Gemini, or Ollama API key in AI Settings."
            )
        return OpenAI(api_key=api_key)

    def _select_provider(self) -> str:
        pref = Config.AI_PROVIDER
        if pref == "local":
            return "local_nlp"
        if pref == "gemini" and Config.GEMINI_API_KEY:
            return "gemini"
        if pref == "ollama" and (
            Config.OLLAMA_API_KEY
            or "localhost" in Config.OLLAMA_BASE_URL
            or "127.0.0.1" in Config.OLLAMA_BASE_URL
        ):
            return "ollama"
        if pref == "openai" and Config.OPENAI_API_KEY:
            return "openai"

        # Auto-fallback to any configured external provider
        if Config.OPENAI_API_KEY:
            return "openai"
        if Config.GEMINI_API_KEY:
            return "gemini"
        if Config.OLLAMA_API_KEY:
            return "ollama"

        if Config.ALLOW_LOCAL_TRAINED_FALLBACK:
            return "local_nlp"
        return pref or "openai"

    def get_provider_status(self) -> dict[str, Any]:
        """Return safe AI provider status metadata without exposing secret keys."""
        provider = self._select_provider()
        model_map = {
            "openai": Config.OPENAI_MODEL,
            "gemini": Config.GEMINI_MODEL,
            "ollama": Config.OLLAMA_MODEL,
            "local_nlp": "tfidf-interview-nlp-v1",
        }
        return {
            "ai_provider": provider,
            "ai_configured": provider in {"openai", "gemini", "ollama"},
            "local_fallback_active": provider == "local_nlp",
            "openai_configured": bool(Config.OPENAI_API_KEY),
            "gemini_configured": bool(Config.GEMINI_API_KEY),
            "ollama_configured": bool(Config.OLLAMA_API_KEY),
            "model": model_map.get(provider, Config.OPENAI_MODEL),
            "ollama_base_url": Config.OLLAMA_BASE_URL,
            "ollama_model": Config.OLLAMA_MODEL,
        }

    def _call_openai_compatible(
        self,
        *,
        provider_label: str,
        api_key: str,
        base_url: str,
        model_name: str,
        instructions: str,
        user_input: str,
        json_schema: dict[str, Any],
        temperature: float,
        max_output_tokens: int,
    ) -> dict[str, Any]:
        """Invoke an OpenAI-compatible chat endpoint (Gemini or Ollama) with JSON output."""
        try:
            compat_client = OpenAI(api_key=api_key, base_url=base_url, timeout=30.0)
            completion = compat_client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": instructions},
                    {
                        "role": "user",
                        "content": (
                            f"{user_input}\n\n"
                            f"Return ONLY valid JSON matching this JSON schema:\n{json.dumps(json_schema)}"
                        ),
                    },
                ],
                response_format={"type": "json_object"},
                temperature=temperature,
                max_tokens=max_output_tokens,
            )
            raw_text = completion.choices[0].message.content or ""
            return _parse_json_text(raw_text)
        except json.JSONDecodeError as exc:
            logger.error("Malformed JSON from %s: %s", provider_label, exc)
            raise AIServiceError(f"{provider_label} returned malformed structured output.") from exc
        except Exception as exc:
            logger.warning("%s API error on model %s: %s", provider_label, model_name, exc)
            raise AIServiceError(f"{provider_label} service error: {exc}") from exc

    def _call_gemini(
        self,
        *,
        instructions: str,
        user_input: str,
        json_schema: dict[str, Any],
        temperature: float,
        max_output_tokens: int,
    ) -> dict[str, Any]:
        if not Config.GEMINI_API_KEY:
            raise AIConfigurationError(
                "GEMINI_API_KEY is not configured. Set OPENAI_API_KEY, GEMINI_API_KEY, or OLLAMA_API_KEY."
            )
        candidates: list[str] = []
        for m in [Config.GEMINI_MODEL, *GEMINI_FALLBACK_MODELS]:
            if m and m not in candidates:
                candidates.append(m)

        # Gemini 3 reasoning models consume tokens for internal thinking; give ample headroom.
        token_budget = max(max_output_tokens, 4096)
        last_error: Optional[Exception] = None
        for model_name in candidates:
            try:
                return self._call_openai_compatible(
                    provider_label="Gemini",
                    api_key=Config.GEMINI_API_KEY,
                    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                    model_name=model_name,
                    instructions=instructions,
                    user_input=user_input,
                    json_schema=json_schema,
                    temperature=temperature,
                    max_output_tokens=token_budget,
                )
            except AIServiceError as exc:
                last_error = exc
                msg = str(exc).lower()
                # Retry on deprecated/unavailable/overloaded models; stop immediately on auth errors.
                if "401" in msg or "403" in msg or "api key not valid" in msg:
                    raise AIConfigurationError(
                        "Gemini API key was rejected. Please verify GEMINI_API_KEY in Profile & AI Keys."
                    ) from exc
                logger.info("Gemini model %s failed (%s); trying fallback model.", model_name, exc)
                continue

        raise last_error or AIServiceError("All Gemini models are currently unavailable.")

    def _call_ollama(
        self,
        *,
        instructions: str,
        user_input: str,
        json_schema: dict[str, Any],
        temperature: float,
        max_output_tokens: int,
    ) -> dict[str, Any]:
        if (
            not Config.OLLAMA_API_KEY
            and "localhost" not in Config.OLLAMA_BASE_URL
            and "127.0.0.1" not in Config.OLLAMA_BASE_URL
        ):
            raise AIConfigurationError(
                "OLLAMA_API_KEY is not configured for remote Ollama endpoint."
            )
        return self._call_openai_compatible(
            provider_label="Ollama",
            api_key=Config.OLLAMA_API_KEY or "ollama",
            base_url=Config.OLLAMA_BASE_URL,
            model_name=Config.OLLAMA_MODEL,
            instructions=instructions,
            user_input=user_input,
            json_schema=json_schema,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
        )

    def create_structured_response(
        self,
        *,
        instructions: str,
        user_input: str,
        schema_name: str,
        json_schema: dict[str, Any],
        model: Optional[str] = None,
        temperature: float = 0.4,
        max_output_tokens: int = 1200,
    ) -> dict[str, Any]:
        """Call OpenAI Responses API (or Gemini/Ollama/Local Trained NLP) with strict JSON output."""
        if self._injected_client is None:
            provider = self._select_provider()
            if provider == "gemini":
                return self._call_gemini(
                    instructions=instructions,
                    user_input=user_input,
                    json_schema=json_schema,
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                )
            if provider == "ollama":
                return self._call_ollama(
                    instructions=instructions,
                    user_input=user_input,
                    json_schema=json_schema,
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                )
            if provider == "local_nlp":
                logger.info("Using local trained TF-IDF NLP engine for schema=%s", schema_name)
                return local_ai_engine.handle_schema_request(schema_name, user_input)

        client = self._get_client()
        target_model = model or Config.OPENAI_MODEL

        try:
            response = client.responses.create(
                model=target_model,
                instructions=instructions,
                input=user_input,
                text={
                    "format": {
                        "type": "json_schema",
                        "name": schema_name,
                        "strict": True,
                        "schema": json_schema,
                    }
                },
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            )
        except AuthenticationError as exc:
            logger.error("OpenAI authentication failed: %s", exc)
            raise AIConfigurationError(
                "OpenAI API key was rejected. Please verify OPENAI_API_KEY."
            ) from exc
        except RateLimitError as exc:
            logger.warning("OpenAI rate limit exceeded: %s", exc)
            raise AIServiceError(
                "OpenAI rate limit reached. Please wait a moment and try again."
            ) from exc
        except APIConnectionError as exc:
            logger.error("OpenAI connection error: %s", exc)
            raise AIServiceError(
                "Unable to reach OpenAI API. Check your internet connection and try again."
            ) from exc
        except APIError as exc:
            logger.error("OpenAI API error: %s", exc)
            raise AIServiceError(f"OpenAI service error: {exc}") from exc
        except Exception as exc:
            logger.exception("Unexpected OpenAI invocation failure")
            raise AIServiceError(f"Unexpected AI error: {exc}") from exc

        raw_text = getattr(response, "output_text", "") or ""
        if not raw_text.strip():
            raise AIServiceError("OpenAI returned an empty response.")

        try:
            return json.loads(raw_text)
        except json.JSONDecodeError as exc:
            logger.error("Malformed JSON from OpenAI: %s", raw_text[:400])
            raise AIServiceError("AI returned malformed structured output.") from exc


openai_service = OpenAIService()
