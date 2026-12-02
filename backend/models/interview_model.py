"""Interviews and Questions & Answers collection models."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
from bson import ObjectId

from models.db import get_db


def _iso(val: Any) -> Any:
    return val.isoformat() if isinstance(val, datetime) else val


def serialize_interview(doc: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not doc:
        return None
    return {
        "id": str(doc["_id"]),
        "user_id": doc.get("user_id"),
        "domain": doc.get("domain"),
        "interview_type": doc.get("interview_type"),
        "difficulty": doc.get("difficulty"),
        "current_difficulty": doc.get("current_difficulty", doc.get("difficulty")),
        "experience_level": doc.get("experience_level"),
        "total_questions": doc.get("total_questions", 5),
        "current_question_number": doc.get("current_question_number", 1),
        "personality": doc.get("personality", "Professional"),
        "feedback_mode": doc.get("feedback_mode", "assessment"),
        "target_company": doc.get("target_company", ""),
        "has_resume": bool(doc.get("resume_text")),
        "resume_skills": doc.get("resume_skills", []),
        "status": doc.get("status", "in_progress"),
        "overall_score": doc.get("overall_score"),
        "duration_seconds": doc.get("duration_seconds", 0),
        "started_at": _iso(doc.get("started_at")),
        "completed_at": _iso(doc.get("completed_at")),
    }


def serialize_qa(doc: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not doc:
        return None
    return {
        "id": str(doc["_id"]),
        "interview_id": doc.get("interview_id"),
        "question_number": doc.get("question_number"),
        "question": doc.get("question"),
        "topic": doc.get("topic", "General"),
        "difficulty": doc.get("difficulty", "Medium"),
        "expected_concepts": doc.get("expected_concepts", []),
        "interviewer_intro": doc.get("interviewer_intro", ""),
        "is_follow_up": bool(doc.get("is_follow_up", False)),
        "parent_qa_id": doc.get("parent_qa_id"),
        "student_answer": doc.get("student_answer", ""),
        "skipped": bool(doc.get("skipped", False)),
        "created_at": _iso(doc.get("created_at")),
        "answered_at": _iso(doc.get("answered_at")),
    }


def create_interview(
    user_id: str,
    domain: str,
    interview_type: str,
    difficulty: str,
    experience_level: str,
    total_questions: int,
    personality: str = "Professional",
    feedback_mode: str = "assessment",
    target_company: str = "",
    resume_text: str = "",
    resume_skills: Optional[list[str]] = None,
) -> dict[str, Any]:
    """Create a new interview session document."""
    db = get_db()
    now = datetime.now(timezone.utc)
    doc = {
        "user_id": user_id,
        "domain": domain,
        "interview_type": interview_type,
        "difficulty": difficulty,
        "current_difficulty": difficulty,
        "experience_level": experience_level,
        "total_questions": total_questions,
        "current_question_number": 1,
        "personality": personality,
        "feedback_mode": feedback_mode,
        "target_company": target_company.strip(),
        "resume_text": resume_text.strip(),
        "resume_skills": resume_skills or [],
        "status": "in_progress",
        "overall_score": None,
        "duration_seconds": 0,
        "started_at": now,
        "completed_at": None,
    }
    res = db.interviews.insert_one(doc)
    doc["_id"] = res.inserted_id
    return serialize_interview(doc)


def get_interview_raw(interview_id: str) -> Optional[dict[str, Any]]:
    """Get raw interview document (includes resume_text for AI prompts)."""
    db = get_db()
    try:
        oid = ObjectId(interview_id)
    except Exception:
        return None
    return db.interviews.find_one({"_id": oid})


def get_interview_by_id(interview_id: str) -> Optional[dict[str, Any]]:
    """Get serialized interview document."""
    return serialize_interview(get_interview_raw(interview_id))


def update_interview(interview_id: str, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
    """Apply partial updates to an interview document."""
    db = get_db()
    try:
        oid = ObjectId(interview_id)
    except Exception:
        return None
    db.interviews.update_one({"_id": oid}, {"$set": updates})
    return get_interview_by_id(interview_id)


def list_user_interviews(user_id: str, limit: int = 50) -> list[dict[str, Any]]:
    """Return user's interviews sorted newest first."""
    db = get_db()
    docs = (
        db.interviews.find({"user_id": user_id})
        .sort("started_at", -1)
        .limit(limit)
    )
    return [serialize_interview(d) for d in docs]


def add_question(
    interview_id: str,
    question_number: int,
    question: str,
    topic: str,
    difficulty: str,
    expected_concepts: list[str],
    interviewer_intro: str = "",
    is_follow_up: bool = False,
    parent_qa_id: Optional[str] = None,
) -> dict[str, Any]:
    """Store a generated question or contextual follow-up in questions_and_answers."""
    db = get_db()
    doc = {
        "interview_id": interview_id,
        "question_number": question_number,
        "question": question,
        "topic": topic,
        "difficulty": difficulty,
        "expected_concepts": expected_concepts,
        "interviewer_intro": interviewer_intro,
        "is_follow_up": is_follow_up,
        "parent_qa_id": parent_qa_id,
        "student_answer": "",
        "skipped": False,
        "created_at": datetime.now(timezone.utc),
        "answered_at": None,
    }
    res = db.questions_and_answers.insert_one(doc)
    doc["_id"] = res.inserted_id
    return serialize_qa(doc)


def get_qa_by_id(qa_id: str) -> Optional[dict[str, Any]]:
    """Fetch a single question-answer entry by ID."""
    db = get_db()
    try:
        oid = ObjectId(qa_id)
    except Exception:
        return None
    return serialize_qa(db.questions_and_answers.find_one({"_id": oid}))


def get_interview_qas(interview_id: str) -> list[dict[str, Any]]:
    """Fetch all Q&A records for an interview ordered chronologically."""
    db = get_db()
    docs = db.questions_and_answers.find({"interview_id": interview_id}).sort(
        "created_at", 1
    )
    return [serialize_qa(d) for d in docs]


def record_student_answer(
    qa_id: str, student_answer: str, skipped: bool = False
) -> Optional[dict[str, Any]]:
    """Save the student's answer (or skipped flag) on a question record."""
    db = get_db()
    try:
        oid = ObjectId(qa_id)
    except Exception:
        return None
    db.questions_and_answers.update_one(
        {"_id": oid},
        {
            "$set": {
                "student_answer": student_answer,
                "skipped": skipped,
                "answered_at": datetime.now(timezone.utc),
            }
        },
    )
    return get_qa_by_id(qa_id)


def delete_interview_cascade(interview_id: str, user_id: str) -> bool:
    """Delete an interview and all linked Q&As, evaluations, and reports."""
    db = get_db()
    try:
        oid = ObjectId(interview_id)
    except Exception:
        return False
    res = db.interviews.delete_one({"_id": oid, "user_id": user_id})
    if res.deleted_count == 0:
        return False
    db.questions_and_answers.delete_many({"interview_id": interview_id})
    db.evaluations.delete_many({"interview_id": interview_id})
    db.reports.delete_many({"interview_id": interview_id})
    return True
