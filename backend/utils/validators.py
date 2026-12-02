"""Request validation, upload security, and backend-enforced weighted scoring."""

from __future__ import annotations

import re
from typing import Any

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

ALLOWED_DOMAINS = {
    "Python",
    "Computer Science",
    "Software Development",
    "Web Development",
    "Data Science",
    "Artificial Intelligence",
    "Database Management",
    "Java",
    "System Design",
    "Human Resources",
}
ALLOWED_TYPES = {"Technical", "HR", "Coding", "Mixed"}
ALLOWED_LEVELS = {"Beginner", "Intermediate", "Advanced", "Fresher"}
ALLOWED_DIFFICULTIES = {"Easy", "Medium", "Hard"}
ALLOWED_QUESTION_COUNTS = {5, 10, 15, 20}
ALLOWED_PERSONALITIES = {"Friendly", "Professional", "Strict", "HR"}
ALLOWED_FEEDBACK_MODES = {"assessment", "practice"}

# Weighted rubric specified in architecture (must sum to 1.0)
EVALUATION_WEIGHTS = {
    "technical_accuracy": 0.35,
    "relevance": 0.20,
    "completeness": 0.20,
    "clarity": 0.15,
    "communication": 0.10,
}


def validate_registration(data: dict[str, Any]) -> tuple[bool, str]:
    """Validate user registration payload."""
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    confirm_password = data.get("confirm_password")

    if len(name) < 2 or len(name) > 80:
        return False, "Full name must be between 2 and 80 characters."
    if not EMAIL_RE.match(email):
        return False, "Please enter a valid email address."
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not any(c.isdigit() for c in password) or not any(c.isalpha() for c in password):
        return False, "Password must contain at least one letter and one number."
    if confirm_password is not None and password != confirm_password:
        return False, "Password and confirm password do not match."
    return True, ""


def validate_login(data: dict[str, Any]) -> tuple[bool, str]:
    """Validate user login payload."""
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not EMAIL_RE.match(email):
        return False, "Please enter a valid email address."
    if not password:
        return False, "Password is required."
    return True, ""


def validate_interview_config(data: dict[str, Any]) -> tuple[bool, str, dict[str, Any]]:
    """Validate and normalize interview setup options."""
    domain = (data.get("domain") or "Python").strip()
    interview_type = (data.get("interview_type") or "Technical").strip()
    experience_level = (data.get("experience_level") or "Intermediate").strip()
    difficulty = (data.get("difficulty") or "Medium").strip()
    personality = (data.get("personality") or "Professional").strip()
    feedback_mode = (data.get("feedback_mode") or "assessment").strip().lower()
    target_company = (data.get("target_company") or "").strip()[:60]
    resume_text = (data.get("resume_text") or "").strip()[:12000]
    raw_skills = data.get("resume_skills") or []
    resume_skills = [str(s).strip()[:40] for s in raw_skills if str(s).strip()][:25]

    try:
        total_questions = int(data.get("total_questions", 5))
    except (TypeError, ValueError):
        return False, "Question count must be a valid number.", {}

    if domain not in ALLOWED_DOMAINS:
        return False, f"Unsupported interview domain: {domain}.", {}
    if interview_type not in ALLOWED_TYPES:
        return False, f"Unsupported interview type: {interview_type}.", {}
    if experience_level not in ALLOWED_LEVELS:
        return False, f"Unsupported experience level: {experience_level}.", {}
    if difficulty not in ALLOWED_DIFFICULTIES:
        return False, f"Unsupported difficulty level: {difficulty}.", {}
    if total_questions not in ALLOWED_QUESTION_COUNTS:
        return False, "Number of questions must be 5, 10, 15, or 20.", {}
    if personality not in ALLOWED_PERSONALITIES:
        personality = "Professional"
    if feedback_mode not in ALLOWED_FEEDBACK_MODES:
        feedback_mode = "assessment"

    return (
        True,
        "",
        {
            "domain": domain,
            "interview_type": interview_type,
            "experience_level": experience_level,
            "difficulty": difficulty,
            "total_questions": total_questions,
            "personality": personality,
            "feedback_mode": feedback_mode,
            "target_company": target_company,
            "resume_text": resume_text,
            "resume_skills": resume_skills,
        },
    )


def validate_student_answer(answer: Any) -> tuple[bool, str, str]:
    """Validate student answer text before sending to OpenAI."""
    if not isinstance(answer, str):
        return False, "Answer must be text.", ""
    cleaned = answer.strip()
    if not cleaned:
        return False, "Please enter your answer before submitting (or click Skip Question).", ""
    if len(cleaned) > 8000:
        return False, "Answer is too long. Please keep responses under 8,000 characters.", ""
    return True, "", cleaned


def validate_pdf_upload(filename: str, raw_bytes: bytes, max_mb: int = 5) -> tuple[bool, str]:
    """Validate uploaded resume file extension, magic header, and size."""
    if not filename or not filename.lower().endswith(".pdf"):
        return False, "Only PDF resume files (.pdf) are allowed."
    if not raw_bytes:
        return False, "Uploaded PDF file is empty."
    if len(raw_bytes) > max_mb * 1024 * 1024:
        return False, f"Resume file exceeds the {max_mb} MB size limit."
    if not raw_bytes.startswith(b"%PDF"):
        return False, "Invalid PDF file content."
    return True, ""


def clamp_score(value: Any) -> float:
    """Clamp an evaluation criterion score strictly into [0.0, 10.0]."""
    try:
        num = float(value)
    except (TypeError, ValueError):
        return 0.0
    return round(max(0.0, min(10.0, num)), 1)


def compute_weighted_scores(raw_eval: dict[str, Any]) -> dict[str, Any]:
    """Validate AI evaluation fields and compute the authoritative backend score.

    Formula:
      Technical Accuracy: 35%
      Relevance:          20%
      Completeness:       20%
      Clarity:            15%
      Communication:      10%
    Final score is strictly calculated on the backend on a 0-100 scale.
    """
    technical_accuracy = clamp_score(raw_eval.get("technical_accuracy"))
    relevance = clamp_score(raw_eval.get("relevance"))
    completeness = clamp_score(raw_eval.get("completeness"))
    clarity = clamp_score(raw_eval.get("clarity"))
    communication = clamp_score(raw_eval.get("communication"))

    weighted_10 = round(
        technical_accuracy * EVALUATION_WEIGHTS["technical_accuracy"]
        + relevance * EVALUATION_WEIGHTS["relevance"]
        + completeness * EVALUATION_WEIGHTS["completeness"]
        + clarity * EVALUATION_WEIGHTS["clarity"]
        + communication * EVALUATION_WEIGHTS["communication"],
        2,
    )
    weighted_100 = round(weighted_10 * 10, 1)

    def _clean_list(items: Any, limit: int = 5) -> list[str]:
        if not isinstance(items, list):
            return []
        return [str(x).strip() for x in items if str(x).strip()][:limit]

    return {
        "technical_accuracy": technical_accuracy,
        "relevance": relevance,
        "completeness": completeness,
        "clarity": clarity,
        "communication": communication,
        "weighted_score_10": weighted_10,
        "weighted_score_100": weighted_100,
        "strengths": _clean_list(raw_eval.get("strengths"), 5),
        "weaknesses": _clean_list(raw_eval.get("weaknesses"), 5),
        "missing_concepts": _clean_list(raw_eval.get("missing_concepts"), 5),
        "improved_answer": str(raw_eval.get("improved_answer") or "").strip(),
        "suggestion": str(raw_eval.get("suggestion") or "").strip(),
        "recommended_topics": _clean_list(raw_eval.get("recommended_topics"), 5),
        "follow_up_required": bool(raw_eval.get("follow_up_required", False)),
        "follow_up_question": str(raw_eval.get("follow_up_question") or "").strip(),
    }
