"""Student dashboard analytics routes."""

from __future__ import annotations

from collections import Counter
from flask import Blueprint, g, jsonify

from models.feedback_model import list_user_reports
from models.interview_model import list_user_interviews
from utils.authentication import token_required

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api")


@dashboard_bp.get("/dashboard")
@token_required
def get_dashboard():
    """Return KPI stats, performance trend, recent interviews, and recommended topics."""
    user_id = g.current_user["id"]
    interviews = list_user_interviews(user_id, limit=50)
    completed = [i for i in interviews if i.get("status") == "completed"]
    scored = [
        float(i["overall_score"])
        for i in completed
        if i.get("overall_score") is not None
    ]

    total_interviews = len(completed)
    average_score = round(sum(scored) / len(scored), 1) if scored else 0.0
    best_score = round(max(scored), 1) if scored else 0.0
    total_seconds = sum(int(i.get("duration_seconds") or 0) for i in completed)
    practice_hours = round(total_seconds / 3600, 1)

    # Trend ordered chronologically for charts
    chronological = list(reversed(completed))[-10:]
    performance_trend = [
        {
            "label": f"#{idx + 1} {item.get('domain', '')[:10]}",
            "date": (item.get("completed_at") or item.get("started_at") or "")[:10],
            "score": item.get("overall_score") or 0,
            "domain": item.get("domain"),
        }
        for idx, item in enumerate(chronological)
    ]

    reports = list_user_reports(user_id, limit=5)
    topic_counter: Counter[str] = Counter()
    skill_totals: dict[str, list[float]] = {
        "technical_knowledge": [],
        "answer_relevance": [],
        "problem_solving": [],
        "clarity": [],
        "communication": [],
    }
    for rep in reports:
        for topic in rep.get("recommended_topics", []):
            topic_counter[topic] += 1
        cat = rep.get("category_scores") or {}
        for key in skill_totals:
            if key in cat:
                skill_totals[key].append(float(cat[key]))

    recommended_topics = [topic for topic, _ in topic_counter.most_common(5)]
    if not recommended_topics:
        recommended_topics = [
            "Python OOP & Data Structures",
            "DBMS Normalization & SQL Joins",
            "System Design Fundamentals",
        ]

    readiness_breakdown = [
        {
            "skill": key.replace("_", " ").title(),
            "score": round(sum(vals) / len(vals), 1) if vals else 0,
        }
        for key, vals in skill_totals.items()
    ]

    return (
        jsonify(
            {
                "stats": {
                    "total_interviews": total_interviews,
                    "average_score": average_score,
                    "best_score": best_score,
                    "practice_hours": practice_hours,
                    "practice_minutes": round(total_seconds / 60),
                    "in_progress_count": len(interviews) - len(completed),
                },
                "performance_trend": performance_trend,
                "recommended_topics": recommended_topics,
                "readiness_breakdown": readiness_breakdown,
                "recent_interviews": interviews[:5],
            }
        ),
        200,
    )
