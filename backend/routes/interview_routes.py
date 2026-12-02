"""Interview lifecycle, resume upload, Q&A submission, and history routes."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from flask import Blueprint, g, jsonify, request

from config import Config
from models.feedback_model import (
    create_evaluation,
    get_evaluations_for_interview,
    list_user_reports,
    upsert_report,
)
from models.interview_model import (
    add_question,
    create_interview,
    delete_interview_cascade,
    get_interview_by_id,
    get_interview_qas,
    get_interview_raw,
    list_user_interviews,
    record_student_answer,
    update_interview,
)
from services.answer_evaluator import evaluate_student_answer
from services.feedback_generator import format_feedback_card
from services.question_generator import (
    compute_adaptive_difficulty,
    generate_interview_question,
)
from services.report_generator import generate_final_report
from services.resume_parser import extract_resume_text_and_skills
from utils.authentication import token_required
from utils.validators import (
    validate_interview_config,
    validate_pdf_upload,
    validate_student_answer,
)

interview_bp = Blueprint("interview", __name__, url_prefix="/api/interview")


def _require_owned_interview(interview_id: str, raw: bool = False):
    doc = get_interview_raw(interview_id) if raw else get_interview_by_id(interview_id)
    if not doc:
        return None, (jsonify({"error": "Interview session not found."}), 404)
    if doc.get("user_id") != g.current_user["id"]:
        return None, (jsonify({"error": "Access denied to this interview session."}), 403)
    return doc, None


def _get_recent_weak_topics(user_id: str) -> list[str]:
    reports = list_user_reports(user_id, limit=5)
    counter: Counter[str] = Counter()
    for rep in reports:
        for t in rep.get("recommended_topics", []):
            counter[t] += 1
    return [t for t, _ in counter.most_common(5)]


@interview_bp.post("/resume")
@token_required
def upload_resume():
    """Validate and parse an optional PDF resume for personalized interview questions."""
    if "resume" not in request.files:
        return jsonify({"error": "No resume file provided."}), 400

    file = request.files["resume"]
    raw_bytes = file.read()
    valid, error = validate_pdf_upload(
        file.filename or "", raw_bytes, Config.MAX_RESUME_SIZE_MB
    )
    if not valid:
        return jsonify({"error": error}), 400

    try:
        parsed = extract_resume_text_and_skills(raw_bytes)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify(parsed), 200


@interview_bp.post("/start")
@token_required
def start_interview():
    """Create a new interview session and generate Question 1 via OpenAI."""
    data = request.get_json(silent=True) or {}
    valid, error, cfg = validate_interview_config(data)
    if not valid:
        return jsonify({"error": error}), 400

    user_id = g.current_user["id"]
    interview = create_interview(user_id=user_id, **cfg)
    raw_interview = get_interview_raw(interview["id"])
    weak_topics = _get_recent_weak_topics(user_id)

    q_payload = generate_interview_question(
        interview=raw_interview,
        previous_qas=[],
        question_number=1,
        recent_scores_100=[],
        historical_weak_topics=weak_topics,
    )

    first_qa = add_question(
        interview_id=interview["id"],
        question_number=1,
        question=q_payload["question"],
        topic=q_payload["topic"],
        difficulty=q_payload["difficulty"],
        expected_concepts=q_payload["expected_concepts"],
        interviewer_intro=q_payload["interviewer_intro"],
        is_follow_up=False,
    )

    return (
        jsonify(
            {
                "interview": interview,
                "current_question": first_qa,
                "qas": [first_qa],
            }
        ),
        201,
    )


@interview_bp.get("/history")
@token_required
def interview_history():
    """Fetch past and active interview sessions for the authenticated student."""
    interviews = list_user_interviews(g.current_user["id"], limit=50)
    return jsonify({"interviews": interviews}), 200


@interview_bp.get("/<interview_id>")
@token_required
def get_interview(interview_id: str):
    """Retrieve full interview state, Q&A transcript, and evaluations."""
    interview, err = _require_owned_interview(interview_id)
    if err:
        return err

    qas = get_interview_qas(interview_id)
    evaluations = get_evaluations_for_interview(interview_id)
    eval_map = {e["response_id"]: e for e in evaluations}

    pending = [qa for qa in qas if not qa.get("student_answer") and not qa.get("skipped")]
    current_question = pending[-1] if pending else (qas[-1] if qas else None)

    return (
        jsonify(
            {
                "interview": interview,
                "qas": qas,
                "evaluations": evaluations,
                "evaluations_by_response": eval_map,
                "current_question": current_question,
            }
        ),
        200,
    )


@interview_bp.post("/<interview_id>/answer")
@token_required
def submit_answer(interview_id: str):
    """Submit a student's answer, evaluate via OpenAI, and determine follow-up/next step."""
    raw_interview, err = _require_owned_interview(interview_id, raw=True)
    if err:
        return err
    if raw_interview.get("status") == "completed":
        return jsonify({"error": "This interview session is already completed."}), 400

    data = request.get_json(silent=True) or {}
    valid, error, cleaned_answer = validate_student_answer(data.get("answer"))
    if not valid:
        return jsonify({"error": error}), 400

    qas = get_interview_qas(interview_id)
    target_qa_id = data.get("question_id")
    active_qa = None
    if target_qa_id:
        active_qa = next((qa for qa in qas if qa["id"] == target_qa_id), None)
    if not active_qa:
        pending = [qa for qa in qas if not qa.get("student_answer") and not qa.get("skipped")]
        active_qa = pending[-1] if pending else None

    if not active_qa:
        return jsonify({"error": "No pending question found to answer."}), 400
    if active_qa.get("student_answer") or active_qa.get("skipped"):
        return jsonify({"error": "This question has already been answered."}), 400

    updated_qa = record_student_answer(active_qa["id"], cleaned_answer, skipped=False)

    # Allow at most one contextual follow-up per main question
    has_existing_followup = any(
        qa.get("parent_qa_id") == active_qa["id"] for qa in qas
    )
    allow_follow_up = (not active_qa.get("is_follow_up")) and (not has_existing_followup)

    eval_result = evaluate_student_answer(
        interview=raw_interview,
        question_doc=updated_qa,
        student_answer=cleaned_answer,
        previous_qas=qas,
        allow_follow_up=allow_follow_up,
    )

    saved_eval = create_evaluation(
        {
            "interview_id": interview_id,
            "response_id": updated_qa["id"],
            "technical_accuracy": eval_result["technical_accuracy"],
            "relevance": eval_result["relevance"],
            "completeness": eval_result["completeness"],
            "clarity": eval_result["clarity"],
            "communication": eval_result["communication"],
            "weighted_score_10": eval_result["weighted_score_10"],
            "weighted_score_100": eval_result["weighted_score_100"],
            "strengths": eval_result["strengths"],
            "weaknesses": eval_result["weaknesses"],
            "missing_concepts": eval_result["missing_concepts"],
            "improved_answer": eval_result["improved_answer"],
            "suggestion": eval_result["suggestion"],
            "recommended_topics": eval_result["recommended_topics"],
            "follow_up_required": eval_result["follow_up_required"],
            "follow_up_question": eval_result["follow_up_question"],
        }
    )

    # Adaptive difficulty update
    all_evals = get_evaluations_for_interview(interview_id)
    recent_scores = [e["weighted_score_100"] for e in all_evals]
    next_diff = compute_adaptive_difficulty(
        raw_interview.get("current_difficulty") or raw_interview.get("difficulty", "Medium"),
        recent_scores,
    )
    update_interview(interview_id, {"current_difficulty": next_diff})

    feedback_card = format_feedback_card(updated_qa, saved_eval)

    if eval_result["follow_up_required"] and eval_result["follow_up_question"]:
        follow_up_qa = add_question(
            interview_id=interview_id,
            question_number=updated_qa["question_number"],
            question=eval_result["follow_up_question"],
            topic=eval_result.get("follow_up_topic") or updated_qa.get("topic", "Follow-up"),
            difficulty=next_diff,
            expected_concepts=eval_result.get("follow_up_expected_concepts") or [],
            interviewer_intro="",
            is_follow_up=True,
            parent_qa_id=updated_qa["id"],
        )
        return (
            jsonify(
                {
                    "answered_qa": updated_qa,
                    "evaluation": feedback_card,
                    "next_action": "follow_up",
                    "next_question": follow_up_qa,
                    "interview": get_interview_by_id(interview_id),
                }
            ),
            200,
        )

    current_num = int(raw_interview.get("current_question_number", 1))
    total_num = int(raw_interview.get("total_questions", 5))
    next_action = "ready_for_next" if current_num < total_num else "ready_to_complete"

    return (
        jsonify(
            {
                "answered_qa": updated_qa,
                "evaluation": feedback_card,
                "next_action": next_action,
                "next_question": None,
                "interview": get_interview_by_id(interview_id),
            }
        ),
        200,
    )


@interview_bp.post("/<interview_id>/next")
@token_required
def generate_next_question(interview_id: str):
    """Generate and persist the next main interview question."""
    raw_interview, err = _require_owned_interview(interview_id, raw=True)
    if err:
        return err
    if raw_interview.get("status") == "completed":
        return jsonify({"error": "Interview is already completed."}), 400

    qas = get_interview_qas(interview_id)
    pending = [qa for qa in qas if not qa.get("student_answer") and not qa.get("skipped")]
    if pending:
        return jsonify({"question": pending[-1], "interview": get_interview_by_id(interview_id)}), 200

    current_num = int(raw_interview.get("current_question_number", 1))
    total_num = int(raw_interview.get("total_questions", 5))
    if current_num >= total_num:
        return jsonify({"error": "All configured questions have been asked.", "completed_ready": True}), 400

    next_num = current_num + 1
    all_evals = get_evaluations_for_interview(interview_id)
    recent_scores = [e["weighted_score_100"] for e in all_evals]
    weak_topics = _get_recent_weak_topics(g.current_user["id"])

    q_payload = generate_interview_question(
        interview=raw_interview,
        previous_qas=qas,
        question_number=next_num,
        recent_scores_100=recent_scores,
        historical_weak_topics=weak_topics,
    )

    next_qa = add_question(
        interview_id=interview_id,
        question_number=next_num,
        question=q_payload["question"],
        topic=q_payload["topic"],
        difficulty=q_payload["difficulty"],
        expected_concepts=q_payload["expected_concepts"],
        interviewer_intro=q_payload["interviewer_intro"],
        is_follow_up=False,
    )

    updated_interview = update_interview(
        interview_id,
        {
            "current_question_number": next_num,
            "current_difficulty": q_payload["difficulty"],
        },
    )

    return jsonify({"question": next_qa, "interview": updated_interview}), 201


@interview_bp.post("/<interview_id>/skip")
@token_required
def skip_question(interview_id: str):
    """Skip the current pending question without penalizing flow."""
    raw_interview, err = _require_owned_interview(interview_id, raw=True)
    if err:
        return err
    if raw_interview.get("status") == "completed":
        return jsonify({"error": "Interview is already completed."}), 400

    qas = get_interview_qas(interview_id)
    pending = [qa for qa in qas if not qa.get("student_answer") and not qa.get("skipped")]
    if not pending:
        return jsonify({"error": "No pending question to skip."}), 400

    skipped_qa = record_student_answer(pending[-1]["id"], "", skipped=True)
    create_evaluation(
        {
            "interview_id": interview_id,
            "response_id": skipped_qa["id"],
            "technical_accuracy": 0.0,
            "relevance": 0.0,
            "completeness": 0.0,
            "clarity": 0.0,
            "communication": 0.0,
            "weighted_score_10": 0.0,
            "weighted_score_100": 0.0,
            "strengths": [],
            "weaknesses": ["Question was skipped by candidate"],
            "missing_concepts": skipped_qa.get("expected_concepts", []),
            "improved_answer": "",
            "suggestion": "Review the expected concepts for this topic before your next session.",
            "recommended_topics": [skipped_qa.get("topic", raw_interview.get("domain", "Core Concepts"))],
            "follow_up_required": False,
            "follow_up_question": "",
        }
    )

    current_num = int(raw_interview.get("current_question_number", 1))
    total_num = int(raw_interview.get("total_questions", 5))
    next_action = "ready_for_next" if current_num < total_num else "ready_to_complete"

    return (
        jsonify(
            {
                "skipped_qa": skipped_qa,
                "next_action": next_action,
                "interview": get_interview_by_id(interview_id),
            }
        ),
        200,
    )


@interview_bp.post("/<interview_id>/complete")
@token_required
def complete_interview(interview_id: str):
    """Mark interview as completed and generate the final AI performance report."""
    raw_interview, err = _require_owned_interview(interview_id, raw=True)
    if err:
        return err

    data = request.get_json(silent=True) or {}
    now = datetime.now(timezone.utc)
    started_at = raw_interview.get("started_at")
    elapsed = 0
    if isinstance(started_at, datetime):
        if started_at.tzinfo is None:
            started_at = started_at.replace(tzinfo=timezone.utc)
        elapsed = max(1, int((now - started_at).total_seconds()))

    try:
        duration_seconds = max(elapsed, int(data.get("duration_seconds") or 0))
    except (TypeError, ValueError):
        duration_seconds = elapsed

    qas = get_interview_qas(interview_id)
    evaluations = get_evaluations_for_interview(interview_id)

    report_payload = generate_final_report(
        interview=raw_interview,
        qas=qas,
        evaluations=evaluations,
    )

    saved_report = upsert_report(
        user_id=g.current_user["id"],
        interview_id=interview_id,
        report_data=report_payload,
    )

    updated_interview = update_interview(
        interview_id,
        {
            "status": "completed",
            "completed_at": now,
            "duration_seconds": duration_seconds,
            "overall_score": saved_report["overall_score"],
        },
    )

    return jsonify({"interview": updated_interview, "report": saved_report}), 200


@interview_bp.delete("/<interview_id>")
@token_required
def delete_interview(interview_id: str):
    """Delete an interview session and all linked evaluations/reports."""
    deleted = delete_interview_cascade(interview_id, g.current_user["id"])
    if not deleted:
        return jsonify({"error": "Interview session not found or access denied."}), 404
    return jsonify({"message": "Interview deleted successfully."}), 200
