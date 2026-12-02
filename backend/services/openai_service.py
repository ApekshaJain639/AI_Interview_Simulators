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
        """Call OpenAI Responses API with strict JSON Schema output and parse the result."""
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
