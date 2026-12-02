"""Dynamic, context-aware, non-repeating AI interview question generator."""

from __future__ import annotations

from typing import Any, Optional

from config import Config
from services.openai_service import OpenAIService, openai_service
from utils.prompts import INTERVIEWER_SYSTEM_PROMPT, QUESTION_JSON_SCHEMA


DIFFICULTY_ORDER = ["Easy", "Medium", "Hard"]


def compute_adaptive_difficulty(
    base_difficulty: str, recent_scores_100: list[float]
) -> str:
    """Adjust next question difficulty dynamically based on recent answer scores."""
    if not recent_scores_100:
        return base_difficulty
    last_score = recent_scores_100[-1]
    idx = DIFFICULTY_ORDER.index(base_difficulty) if base_difficulty in DIFFICULTY_ORDER else 1
    if last_score >= 82.0 and idx < 2:
        return DIFFICULTY_ORDER[idx + 1]
    if last_score <= 45.0 and idx > 0:
        return DIFFICULTY_ORDER[idx - 1]
    return base_difficulty


def generate_interview_question(
    *,
    interview: dict[str, Any],
    previous_qas: list[dict[str, Any]],
    question_number: int,
    recent_scores_100: list[float],
    historical_weak_topics: Optional[list[str]] = None,
    ai_client: Optional[OpenAIService] = None,
) -> dict[str, Any]:
    """Generate the next non-repeating question tailored to domain, context, and resume."""
    service = ai_client or openai_service
    target_difficulty = compute_adaptive_difficulty(
        interview.get("current_difficulty") or interview.get("difficulty", "Medium"),
        recent_scores_100,
    )

    asked_questions = [qa["question"] for qa in previous_qas if qa.get("question")]
    transcript_lines = []
    for qa in previous_qas[-6:]:
        ans = qa.get("student_answer") or ("[Skipped]" if qa.get("skipped") else "[Pending]")
        transcript_lines.append(
            f"Q{qa.get('question_number')}{' (Follow-up)' if qa.get('is_follow_up') else ''}: {qa.get('question')}\n"
            f"Candidate: {ans}"
        )

    resume_block = ""
    if interview.get("resume_text"):
        skills = ", ".join(interview.get("resume_skills") or [])
        resume_block = (
            f"\nCANDIDATE RESUME SKILLS: {skills or 'See resume excerpt'}\n"
            f"CANDIDATE RESUME EXCERPT:\n{interview['resume_text'][:3500]}\n"
            "Incorporate at least some questions grounded in the candidate's listed projects, internships, or skills when relevant to the domain.\n"
        )

    company_block = (
        f"\nSTYLE INSPIRATION: Simulate the style of a {interview['target_company']} interview (practice inspired by public interview patterns, not an official test).\n"
        if interview.get("target_company")
        else ""
    )

    weak_block = (
        f"\nPERSONALIZED IMPROVEMENT FOCUS (topics the candidate struggled with in recent sessions): {', '.join(historical_weak_topics[:5])}\n"
        if historical_weak_topics
        else ""
    )

    personality = interview.get("personality", "Professional")
    personality_note = {
        "Friendly": "Warm, encouraging, conversational tone while keeping technical rigor.",
        "Professional": "Polite, structured, realistic hiring-panel tone.",
        "Strict": "Concise, direct, high-bar senior interviewer tone.",
        "HR": "Empathetic, probing behavioral & cultural-fit interviewer tone.",
    }.get(personality, "Polite, structured, realistic hiring-panel tone.")

    user_prompt = f"""Generate Question #{question_number} of {interview.get('total_questions', 5)} for an active mock interview.

CONFIGURATION:
- Domain: {interview.get('domain')}
- Interview Type: {interview.get('interview_type')}
- Experience Level: {interview.get('experience_level')}
- Target Difficulty for this Question: {target_difficulty}
- Interviewer Personality: {personality} ({personality_note})
{company_block}{resume_block}{weak_block}
PREVIOUSLY ASKED QUESTIONS (DO NOT REPEAT OR PARAPHRASE THESE):
{chr(10).join(f'- {q}' for q in asked_questions) if asked_questions else '- None yet (this is the opening question).'}

RECENT CONVERSATION CONTEXT:
{chr(10).join(transcript_lines) if transcript_lines else 'Session just started.'}

INSTRUCTIONS:
- If this is Question #1, include a brief, natural welcome greeting in `interviewer_intro` mentioning the domain and level.
- Otherwise, include a smooth 1-sentence transition in `interviewer_intro` acknowledging the flow into the next question.
- Ask exactly ONE clear, realistic interview question in `question`.
- Never reveal the answer in the question.
"""

    result = service.create_structured_response(
        instructions=INTERVIEWER_SYSTEM_PROMPT,
        user_input=user_prompt,
        schema_name="interview_question",
        json_schema=QUESTION_JSON_SCHEMA,
        model=Config.OPENAI_MODEL,
        temperature=0.65,
        max_output_tokens=700,
    )

    return {
        "interviewer_intro": result["interviewer_intro"].strip(),
        "question": result["question"].strip(),
        "topic": result["topic"].strip(),
        "difficulty": result["difficulty"],
        "expected_concepts": [c.strip() for c in result["expected_concepts"] if c.strip()],
    }
