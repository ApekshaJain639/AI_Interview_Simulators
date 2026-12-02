"""Evaluations and Reports collection models."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from models.db import get_db


def _iso(val: Any) -> Any:
    return val.isoformat() if isinstance(val, datetime) else val


def serialize_evaluation(doc: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not doc:
        return None
    return {
        "id": str(doc["_id"]),
        "interview_id": doc.get("interview_id"),
        "response_id": doc.get("response_id"),
        "technical_accuracy": doc.get("technical_accuracy", 0),
        "relevance": doc.get("relevance", 0),
        "completeness": doc.get("completeness", 0),
        "clarity": doc.get("clarity", 0),
        "communication": doc.get("communication", 0),
        "weighted_score_10": doc.get("weighted_score_10", 0),
        "weighted_score_100": doc.get("weighted_score_100", 0),
        "strengths": doc.get("strengths", []),
        "weaknesses": doc.get("weaknesses", []),
        "missing_concepts": doc.get("missing_concepts", []),
        "improved_answer": doc.get("improved_answer", ""),
        "suggestion": doc.get("suggestion", ""),
        "recommended_topics": doc.get("recommended_topics", []),
        "follow_up_required": bool(doc.get("follow_up_required", False)),
        "follow_up_question": doc.get("follow_up_question", ""),
        "created_at": _iso(doc.get("created_at")),
    }


def serialize_report(doc: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not doc:
        return None
    return {
        "id": str(doc["_id"]),
        "user_id": doc.get("user_id"),
        "interview_id": doc.get("interview_id"),
        "overall_score": doc.get("overall_score", 0),
        "category_scores": doc.get("category_scores", {}),
        "strengths": doc.get("strengths", []),
        "weaknesses": doc.get("weaknesses", []),
        "recommended_topics": doc.get("recommended_topics", []),
        "improvement_plan": doc.get("improvement_plan", []),
        "executive_summary": doc.get("executive_summary", ""),
        "readiness_level": doc.get("readiness_level", "Developing"),
        "created_at": _iso(doc.get("created_at")),
    }


def create_evaluation(payload: dict[str, Any]) -> dict[str, Any]:
    """Insert an evaluation document linked to a question/answer response."""
    db = get_db()
    doc = {
        **payload,
        "created_at": datetime.now(timezone.utc),
    }
    res = db.evaluations.insert_one(doc)
    doc["_id"] = res.inserted_id
    return serialize_evaluation(doc)


def get_evaluations_for_interview(interview_id: str) -> list[dict[str, Any]]:
    """Fetch all evaluation records for an interview session."""
    db = get_db()
    docs = db.evaluations.find({"interview_id": interview_id}).sort("created_at", 1)
    return [serialize_evaluation(d) for d in docs]


def get_evaluation_by_response(response_id: str) -> Optional[dict[str, Any]]:
    """Fetch evaluation for a specific Q&A response ID."""
    db = get_db()
    return serialize_evaluation(db.evaluations.find_one({"response_id": response_id}))


def upsert_report(
    user_id: str, interview_id: str, report_data: dict[str, Any]
) -> dict[str, Any]:
    """Save or update the final performance report for an interview."""
    db = get_db()
    now = datetime.now(timezone.utc)
    doc = {
        "user_id": user_id,
        "interview_id": interview_id,
        "overall_score": report_data["overall_score"],
        "category_scores": report_data["category_scores"],
        "strengths": report_data["strengths"],
        "weaknesses": report_data["weaknesses"],
        "recommended_topics": report_data["recommended_topics"],
        "improvement_plan": report_data["improvement_plan"],
        "executive_summary": report_data["executive_summary"],
        "readiness_level": report_data["readiness_level"],
        "created_at": now,
    }
    db.reports.update_one(
        {"interview_id": interview_id},
        {"$set": doc},
        upsert=True,
    )
    saved = db.reports.find_one({"interview_id": interview_id})
    return serialize_report(saved)


def get_report_by_interview(interview_id: str) -> Optional[dict[str, Any]]:
    """Fetch stored report by interview ID."""
    db = get_db()
    return serialize_report(db.reports.find_one({"interview_id": interview_id}))


def list_user_reports(user_id: str, limit: int = 20) -> list[dict[str, Any]]:
    """List recent reports belonging to a user."""
    db = get_db()
    docs = db.reports.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
    return [serialize_report(d) for d in docs]
