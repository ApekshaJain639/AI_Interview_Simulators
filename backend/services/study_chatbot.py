"""AI Study Chatbot service that answers any interview, coding, or career question."""

from __future__ import annotations

from typing import Any, Optional

from config import Config
from services.openai_service import OpenAIService, openai_service
from utils.prompts import STUDY_CHATBOT_JSON_SCHEMA, STUDY_CHATBOT_SYSTEM_PROMPT


def ask_study_chatbot(
    *,
    question: str,
    domain: str = "General",
    history: Optional[list[dict[str, str]]] = None,
    ai_client: Optional[OpenAIService] = None,
) -> dict[str, Any]:
    """Answer a student's question with structured explanation, key points, example, and tips."""
    service = ai_client or openai_service
    cleaned_q = question.strip()

    history_lines = []
    for turn in (history or [])[-6:]:
        role = "Student" if turn.get("role") == "user" else "AI Mentor"
        text = str(turn.get("text") or "").strip()
        if text:
            history_lines.append(f"{role}: {text[:500]}")

    user_prompt = f"""DOMAIN FOCUS: {domain}

RECENT CHAT CONTEXT:
{chr(10).join(history_lines) if history_lines else 'New conversation.'}

STUDENT QUESTION:
{cleaned_q}
"""

    result = service.create_structured_response(
        instructions=STUDY_CHATBOT_SYSTEM_PROMPT,
        user_input=user_prompt,
        schema_name="study_chatbot",
        json_schema=STUDY_CHATBOT_JSON_SCHEMA,
        model=Config.OPENAI_MODEL,
        temperature=0.45,
        max_output_tokens=1100,
    )

    status = service.get_provider_status()
    return {
        "answer": str(result.get("answer") or "").strip(),
        "key_points": [str(p).strip() for p in (result.get("key_points") or []) if str(p).strip()][:5],
        "example": str(result.get("example") or "").strip(),
        "interview_tip": str(result.get("interview_tip") or "").strip(),
        "follow_up_suggestions": [
            str(s).strip() for s in (result.get("follow_up_suggestions") or []) if str(s).strip()
        ][:3],
        "provider": status["ai_provider"],
        "model": status["model"],
    }
