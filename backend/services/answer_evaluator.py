"""AI-powered semantic answer evaluator with backend-enforced weighted scoring."""

from __future__ import annotations

from typing import Any, Optional

from config import Config
from services.openai_service import OpenAIService, openai_service
from utils.prompts import EVALUATION_JSON_SCHEMA, EVALUATOR_SYSTEM_PROMPT
from utils.validators import compute_weighted_scores


def evaluate_student_answer(
    *,
    interview: dict[str, Any],
    question_doc: dict[str, Any],
    student_answer: str,
    previous_qas: list[dict[str, Any]],
    allow_follow_up: bool,
    ai_client: Optional[OpenAIService] = None,
) -> dict[str, Any]:
    """Evaluate a student's response using OpenAI Structured Outputs and compute weighted score."""
    service = ai_client or openai_service

    history_snippet = "\n".join(
        f"Q{qa.get('question_number')}: {qa.get('question')}\n"
        f"A: {qa.get('student_answer') or '[Skipped]'}"
        for qa in previous_qas[-4:]
        if qa.get("id") != question_doc.get("id")
    )

    user_prompt = f"""Evaluate the following candidate interview response.

INTERVIEW CONTEXT:
- Domain: {interview.get('domain')}
- Interview Type: {interview.get('interview_type')}
- Experience Level: {interview.get('experience_level')}
- Question Difficulty: {question_doc.get('difficulty')}
- Topic: {question_doc.get('topic')}
- Expected Concepts: {', '.join(question_doc.get('expected_concepts') or []) or 'Domain-appropriate core concepts'}
- Follow-up Allowed For This Turn: {'YES' if allow_follow_up else 'NO (set follow_up_required=false and follow_up_question="" )'}

RECENT CONVERSATION CONTEXT:
{history_snippet or 'Opening turn.'}

INTERVIEWER QUESTION:
{question_doc.get('question')}

CANDIDATE ANSWER:
{student_answer}

Evaluate fairly based on semantic understanding rather than exact wording.
If Follow-up Allowed is NO, you MUST return follow_up_required=false and follow_up_question="".
"""

    raw = service.create_structured_response(
        instructions=EVALUATOR_SYSTEM_PROMPT,
        user_input=user_prompt,
        schema_name="answer_evaluation",
        json_schema=EVALUATION_JSON_SCHEMA,
        model=Config.OPENAI_EVAL_MODEL,
        temperature=0.2,
        max_output_tokens=1100,
    )

    validated = compute_weighted_scores(raw)

    if not allow_follow_up or not validated["follow_up_question"]:
        validated["follow_up_required"] = False
        validated["follow_up_question"] = ""
        validated["follow_up_topic"] = ""
        validated["follow_up_expected_concepts"] = []
    else:
        validated["follow_up_topic"] = (
            str(raw.get("follow_up_topic") or question_doc.get("topic") or "Follow-up").strip()
        )
        validated["follow_up_expected_concepts"] = [
            str(c).strip()
            for c in (raw.get("follow_up_expected_concepts") or [])
            if str(c).strip()
        ][:5]

    return validated
