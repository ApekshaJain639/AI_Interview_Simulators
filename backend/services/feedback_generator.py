"""Feedback formatter and 'Explain My Mistake' post-interview AI coaching service."""

from __future__ import annotations

from typing import Any, Optional

from config import Config
from services.openai_service import OpenAIService, openai_service
from utils.prompts import EXPLAIN_MISTAKE_JSON_SCHEMA, EXPLAIN_MISTAKE_SYSTEM_PROMPT


def format_feedback_card(
    qa_doc: dict[str, Any], evaluation_doc: dict[str, Any]
) -> dict[str, Any]:
    """Shape an evaluation document into the frontend FeedbackCard contract."""
    return {
        "response_id": qa_doc["id"],
        "question_number": qa_doc["question_number"],
        "is_follow_up": qa_doc.get("is_follow_up", False),
        "question": qa_doc["question"],
        "topic": qa_doc.get("topic", "General"),
        "student_answer": qa_doc.get("student_answer", ""),
        "scores": {
            "technical_accuracy": evaluation_doc["technical_accuracy"],
            "relevance": evaluation_doc["relevance"],
            "completeness": evaluation_doc["completeness"],
            "clarity": evaluation_doc["clarity"],
            "communication": evaluation_doc["communication"],
        },
        "weighted_score_10": evaluation_doc["weighted_score_10"],
        "weighted_score_100": evaluation_doc["weighted_score_100"],
        "strengths": evaluation_doc.get("strengths", []),
        "weaknesses": evaluation_doc.get("weaknesses", []),
        "missing_concepts": evaluation_doc.get("missing_concepts", []),
        "improved_answer": evaluation_doc.get("improved_answer", ""),
        "suggestion": evaluation_doc.get("suggestion", ""),
        "recommended_topics": evaluation_doc.get("recommended_topics", []),
    }


def explain_mistake_for_question(
    *,
    interview: dict[str, Any],
    qa_doc: dict[str, Any],
    evaluation_doc: Optional[dict[str, Any]],
    ai_client: Optional[OpenAIService] = None,
) -> dict[str, Any]:
    """Generate a personalized post-interview coaching explanation for a single question."""
    service = ai_client or openai_service

    eval_summary = ""
    if evaluation_doc:
        eval_summary = (
            f"Score: {evaluation_doc.get('weighted_score_100')}/100\n"
            f"Identified Weaknesses: {', '.join(evaluation_doc.get('weaknesses') or [])}\n"
            f"Missing Concepts: {', '.join(evaluation_doc.get('missing_concepts') or [])}"
        )

    user_prompt = f"""Help the candidate understand how to improve their response to this interview question.

Domain: {interview.get('domain')} ({interview.get('experience_level')} / {qa_doc.get('difficulty')})
Topic: {qa_doc.get('topic')}
Question: {qa_doc.get('question')}
Expected Concepts: {', '.join(qa_doc.get('expected_concepts') or [])}
Candidate Answer: {qa_doc.get('student_answer') or '[Skipped / No answer provided]'}
{eval_summary}
"""

    return service.create_structured_response(
        instructions=EXPLAIN_MISTAKE_SYSTEM_PROMPT,
        user_input=user_prompt,
        schema_name="explain_mistake",
        json_schema=EXPLAIN_MISTAKE_JSON_SCHEMA,
        model=Config.OPENAI_MODEL,
        temperature=0.35,
        max_output_tokens=800,
    )
