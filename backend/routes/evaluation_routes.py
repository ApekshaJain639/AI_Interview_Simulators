"""Performance report retrieval, PDF export, and Explain My Mistake routes."""

from __future__ import annotations

from flask import Blueprint, Response, g, jsonify, request

from models.feedback_model import (
    get_evaluation_by_response,
    get_evaluations_for_interview,
    get_report_by_interview,
    upsert_report,
)
from models.interview_model import (
    get_interview_by_id,
    get_interview_qas,
    get_interview_raw,
    get_qa_by_id,
    update_interview,
)
from services.feedback_generator import explain_mistake_for_question
from services.report_generator import build_report_pdf, generate_final_report
from utils.authentication import token_required

evaluation_bp = Blueprint("evaluation", __name__, url_prefix="/api/interview")


def _build_qa_comparisons(qas: list[dict], evaluations: list[dict]) -> list[dict]:
    eval_map = {e["response_id"]: e for e in evaluations}
    comparisons = []
    for qa in qas:
        if not qa.get("student_answer") and not qa.get("skipped"):
            continue
        ev = eval_map.get(qa["id"]) or {}
        comparisons.append(
            {
                "response_id": qa["id"],
                "question_number": qa.get("question_number"),
                "is_follow_up": qa.get("is_follow_up", False),
                "topic": qa.get("topic", "General"),
                "difficulty": qa.get("difficulty", "Medium"),
                "question": qa.get("question"),
                "student_answer": qa.get("student_answer", ""),
                "skipped": qa.get("skipped", False),
                "score_100": ev.get("weighted_score_100", 0),
                "scores": {
                    "technical_accuracy": ev.get("technical_accuracy", 0),
                    "relevance": ev.get("relevance", 0),
                    "completeness": ev.get("completeness", 0),
                    "clarity": ev.get("clarity", 0),
                    "communication": ev.get("communication", 0),
                },
                "strengths": ev.get("strengths", []),
                "weaknesses": ev.get("weaknesses", []),
                "missing_concepts": ev.get("missing_concepts", []),
                "improved_answer": ev.get("improved_answer", ""),
                "suggestion": ev.get("suggestion", ""),
            }
        )
    return comparisons


def _ensure_report_and_ownership(interview_id: str):
    interview = get_interview_by_id(interview_id)
    if not interview:
        return None, None, None, (jsonify({"error": "Interview not found."}), 404)
    if interview.get("user_id") != g.current_user["id"]:
        return None, None, None, (jsonify({"error": "Access denied."}), 403)

    qas = get_interview_qas(interview_id)
    evaluations = get_evaluations_for_interview(interview_id)
    report = get_report_by_interview(interview_id)

    if not report:
        raw_interview = get_interview_raw(interview_id)
        report_data = generate_final_report(
            interview=raw_interview, qas=qas, evaluations=evaluations
        )
        report = upsert_report(
            user_id=g.current_user["id"],
            interview_id=interview_id,
            report_data=report_data,
        )
        interview = update_interview(
            interview_id, {"overall_score": report["overall_score"]}
        )

    comparisons = _build_qa_comparisons(qas, evaluations)
    return interview, report, comparisons, None


@evaluation_bp.get("/<interview_id>/report")
@token_required
def get_interview_report(interview_id: str):
    """Return the final performance report and question-by-question comparisons."""
    interview, report, comparisons, err = _ensure_report_and_ownership(interview_id)
    if err:
        return err
    return (
        jsonify(
            {
                "interview": interview,
                "report": report,
                "qa_comparisons": comparisons,
            }
        ),
        200,
    )


@evaluation_bp.get("/<interview_id>/report/pdf")
@token_required
def download_report_pdf(interview_id: str):
    """Export the performance report as a downloadable PDF file."""
    interview, report, comparisons, err = _ensure_report_and_ownership(interview_id)
    if err:
        return err

    pdf_bytes = build_report_pdf(
        student_name=g.current_user.get("name", "Student"),
        interview=interview,
        report=report,
        qa_comparisons=comparisons,
    )
    filename = f"interview-report-{interview.get('domain', 'session').lower().replace(' ', '-')}.pdf"
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@evaluation_bp.post("/<interview_id>/explain-mistake")
@token_required
def explain_mistake(interview_id: str):
    """Provide an AI 'Explain My Mistake' deep dive for a single response."""
    raw_interview = get_interview_raw(interview_id)
    if not raw_interview:
        return jsonify({"error": "Interview not found."}), 404
    if raw_interview.get("user_id") != g.current_user["id"]:
        return jsonify({"error": "Access denied."}), 403

    data = request.get_json(silent=True) or {}
    response_id = data.get("response_id")
    if not response_id:
        return jsonify({"error": "response_id is required."}), 400

    qa_doc = get_qa_by_id(response_id)
    if not qa_doc or qa_doc.get("interview_id") != interview_id:
        return jsonify({"error": "Question response not found in this interview."}), 404

    eval_doc = get_evaluation_by_response(response_id)
    explanation = explain_mistake_for_question(
        interview=raw_interview,
        qa_doc=qa_doc,
        evaluation_doc=eval_doc,
    )
    return jsonify({"response_id": response_id, "explanation": explanation}), 200
