"""OpenAI Responses API integration service with strict Structured JSON Outputs."""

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

logger = logging.getLogger(__name__)


class AIConfigurationError(Exception):
    """Raised when the OpenAI API key is missing or invalid."""


class AIServiceError(Exception):
    """Raised when an upstream OpenAI API call fails or returns invalid data."""


class OpenAIService:
    """Wrapper around the official OpenAI Python SDK using the Responses API."""

    def __init__(self, client: Optional[OpenAI] = None):
        self._injected_client = client

    def _get_client(self) -> OpenAI:
        if self._injected_client is not None:
            return self._injected_client
        api_key = Config.OPENAI_API_KEY
        if not api_key:
            raise AIConfigurationError(
                "OPENAI_API_KEY is not configured in backend/.env. "
                "Please add a valid OpenAI API key to run live AI interviews."
            )
        return OpenAI(api_key=api_key)

    def _select_provider(self) -> str:
        if Config.AI_PROVIDER in {"openai", "gemini", "ollama"}:
            if Config.AI_PROVIDER == "openai" and not Config.OPENAI_API_KEY:
                if Config.GEMINI_API_KEY:
                    return "gemini"
                if Config.OLLAMA_API_KEY:
                    return "ollama"
            return Config.AI_PROVIDER
        if Config.OPENAI_API_KEY:
            return "openai"
        if Config.GEMINI_API_KEY:
            return "gemini"
        if Config.OLLAMA_API_KEY:
            return "ollama"
        return "openai"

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
                "GEMINI_API_KEY is not configured. Set OPENAI_API_KEY, GEMINI_API_KEY, or OLLAMA_API_KEY in backend environment variables."
            )
        try:
            import google.generativeai as genai

            genai.configure(api_key=Config.GEMINI_API_KEY)
            model_client = genai.GenerativeModel(
                model_name=Config.GEMINI_MODEL,
                system_instruction=instructions,
            )
            prompt = (
                f"{user_input}\n\n"
                f"Return ONLY valid JSON matching this JSON schema:\n{json.dumps(json_schema)}"
            )
            resp = model_client.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_output_tokens,
                    response_mime_type="application/json",
                ),
            )
            raw_text = getattr(resp, "text", "") or ""
            return json.loads(raw_text)
        except json.JSONDecodeError as exc:
            logger.error("Malformed JSON from Gemini: %s", exc)
            raise AIServiceError("AI returned malformed structured output.") from exc
        except Exception as exc:
            logger.exception("Gemini API error")
            raise AIServiceError(f"Gemini service error: {exc}") from exc

    def _call_ollama(
        self,
        *,
        instructions: str,
        user_input: str,
        json_schema: dict[str, Any],
        temperature: float,
        max_output_tokens: int,
    ) -> dict[str, Any]:
        if not Config.OLLAMA_API_KEY and "localhost" not in Config.OLLAMA_BASE_URL and "127.0.0.1" not in Config.OLLAMA_BASE_URL:
            raise AIConfigurationError(
                "OLLAMA_API_KEY is not configured for remote Ollama endpoint."
            )
        try:
            ollama_client = OpenAI(
                api_key=Config.OLLAMA_API_KEY or "ollama",
                base_url=Config.OLLAMA_BASE_URL,
            )
            completion = ollama_client.chat.completions.create(
                model=Config.OLLAMA_MODEL,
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
            return json.loads(raw_text)
        except json.JSONDecodeError as exc:
            logger.error("Malformed JSON from Ollama: %s", exc)
            raise AIServiceError("Ollama returned malformed structured output.") from exc
        except Exception as exc:
            logger.exception("Ollama API error")
            raise AIServiceError(f"Ollama service error: {exc}") from exc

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
        """Call OpenAI Responses API (or Gemini/Ollama if configured) with strict JSON output."""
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
                "OpenAI API key was rejected. Please verify OPENAI_API_KEY in backend/.env."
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
