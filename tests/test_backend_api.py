"""Comprehensive pytest suite for the Flask AI Interview Simulator backend."""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from reportlab.pdfgen import canvas

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app
from models.db import reset_db_for_tests
from utils.validators import compute_weighted_scores


def _make_fake_response(payload: dict):
    resp = MagicMock()
    resp.output_text = json.dumps(payload)
    return resp


def _create_sample_pdf_bytes(text: str = "Python Flask MongoDB React Developer") -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(72, 720, text)
    c.save()
    return buf.getvalue()


@pytest.fixture()
def client():
    reset_db_for_tests()
    app = create_app(testing=True)
    with app.test_client() as test_client:
        yield test_client


def _register_and_login(client, email="apeksha@example.com", name="Apeksha Jain"):
    res = client.post(
        "/api/auth/register",
        json={
            "name": name,
            "email": email,
            "password": "Password123",
            "confirm_password": "Password123",
            "college": "MIT World Peace University",
            "branch": "Computer Science",
        },
    )
    assert res.status_code == 201
    data = res.get_json()
    return data["token"], data["user"]


def test_weighted_scoring_formula_enforced_by_backend():
    """Backend must compute 35% Tech + 20% Rel + 20% Comp + 15% Clar + 10% Comm."""
    result = compute_weighted_scores(
        {
            "technical_accuracy": 9,   # * 0.35 = 3.15
            "relevance": 8,            # * 0.20 = 1.60
            "completeness": 7,         # * 0.20 = 1.40
            "clarity": 8,              # * 0.15 = 1.20
            "communication": 10,       # * 0.10 = 1.00
            "total_score": 999,        # Must be ignored!
            "strengths": ["Clear explanation"],
            "weaknesses": ["Missed edge case"],
            "missing_concepts": ["Memory overhead"],
            "improved_answer": "Better answer",
            "suggestion": "Give an example.",
            "recommended_topics": ["Tuples"],
            "follow_up_required": False,
            "follow_up_question": "",
        }
    )
    # 3.15 + 1.60 + 1.40 + 1.20 + 1.00 = 8.35 -> 83.5 / 100
    assert result["weighted_score_10"] == 8.35
    assert result["weighted_score_100"] == 83.5


def test_health_and_auth_validation(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.get_json()["status"] == "ok"

    bad_reg = client.post(
        "/api/auth/register",
        json={"name": "A", "email": "bad-email", "password": "short"},
    )
    assert bad_reg.status_code == 400

    token, user = _register_and_login(client)
    assert user["name"] == "Apeksha Jain"

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.get_json()["user"]["email"] == "apeksha@example.com"

    unauth = client.get("/api/dashboard")
    assert unauth.status_code == 401


def test_resume_upload_validation_and_parsing(client):
    token, _ = _register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Reject non-PDF
    bad = client.post(
        "/api/interview/resume",
        headers=headers,
        data={"resume": (io.BytesIO(b"hello"), "resume.txt")},
        content_type="multipart/form-data",
    )
    assert bad.status_code == 400

    # Accept valid PDF (falls back cleanly to keyword extraction if no OpenAI key)
    pdf_bytes = _create_sample_pdf_bytes("Skills: Python, Flask, MongoDB, React, Docker")
    with patch("services.openai_service.OpenAIService.create_structured_response") as mock_ai:
        mock_ai.return_value = {
            "skills": ["Python", "Flask", "MongoDB", "React", "Docker"],
            "summary": "Full-stack developer experienced in Python, Flask, MongoDB, and React.",
        }
        good = client.post(
            "/api/interview/resume",
            headers=headers,
            data={"resume": (io.BytesIO(pdf_bytes), "resume.pdf")},
            content_type="multipart/form-data",
        )
    assert good.status_code == 200
    payload = good.get_json()
    assert "Python" in payload["skills"]
    assert payload["char_count"] > 10


def test_full_interview_lifecycle_followup_report_pdf_and_ownership(client):
    token_1, _ = _register_and_login(client, "student1@example.com", "Student One")
    token_2, _ = _register_and_login(client, "student2@example.com", "Student Two")
    h1 = {"Authorization": f"Bearer {token_1}"}
    h2 = {"Authorization": f"Bearer {token_2}"}

    q1_ai = {
        "interviewer_intro": "Hello! Welcome to your Python technical interview.",
        "question": "What is the difference between a list and a tuple in Python?",
        "topic": "Python Data Structures",
        "difficulty": "Medium",
        "expected_concepts": ["Mutability", "Memory efficiency", "Hashability"],
    }
    eval1_ai = {
        "technical_accuracy": 8,
        "relevance": 9,
        "completeness": 6,
        "clarity": 8,
        "communication": 8,
        "strengths": ["Correctly identified mutability difference"],
        "weaknesses": ["Did not mention practical use case or hashability"],
        "missing_concepts": ["Hashability as dictionary keys"],
        "improved_answer": "Lists are mutable dynamic arrays while tuples are immutable, faster to iterate, and hashable when containing hashable elements.",
        "suggestion": "Include a practical use case such as dictionary keys.",
        "recommended_topics": ["Python Tuples", "Hashing"],
        "follow_up_required": True,
        "follow_up_question": "Great. Can you explain one situation where using a tuple is better than a list?",
        "follow_up_topic": "Tuple Use Cases",
        "follow_up_expected_concepts": ["Dictionary keys", "Immutability guarantee"],
    }
    eval_followup_ai = {
        "technical_accuracy": 9,
        "relevance": 9,
        "completeness": 8,
        "clarity": 9,
        "communication": 9,
        "strengths": ["Good real-world dictionary key example"],
        "weaknesses": [],
        "missing_concepts": [],
        "improved_answer": "Tuples can serve as dictionary keys or represent fixed records like coordinates.",
        "suggestion": "Mention fixed-schema data integrity too.",
        "recommended_topics": [],
        "follow_up_required": False,
        "follow_up_question": "",
        "follow_up_topic": "",
        "follow_up_expected_concepts": [],
    }
    q2_ai = {
        "interviewer_intro": "Let's move to memory management.",
        "question": "How does Python's garbage collector handle reference cycles?",
        "topic": "Python Internals",
        "difficulty": "Hard",
        "expected_concepts": ["Reference counting", "Generational GC"],
    }
    report_ai = {
        "executive_summary": "Solid foundational understanding of Python data structures with strong follow-up reasoning.",
        "strengths": ["Clear distinction of mutability", "Strong practical examples"],
        "weaknesses": ["Include deeper memory internals upfront"],
        "recommended_topics": ["Python Memory Management", "Hashing & Sets"],
        "improvement_plan": [
            "Review CPython reference counting and generational GC",
            "Practice explaining trade-offs with concrete use cases",
        ],
    }
    explain_ai = {
        "what_went_well": "You accurately stated that lists are mutable and tuples are immutable.",
        "what_was_incorrect_or_missing": "You omitted hashability and memory footprint differences.",
        "what_interviewer_expected": "A comparison covering mutability, performance, and dictionary-key usage.",
        "how_to_answer_better": "Lead with mutability, then give one memory benefit and one practical example.",
    }

    with patch("services.openai_service.OpenAIService.create_structured_response") as mock_ai:
        mock_ai.side_effect = [q1_ai, eval1_ai, eval_followup_ai, q2_ai, report_ai, explain_ai]

        # 1. Start interview
        start_res = client.post(
            "/api/interview/start",
            headers=h1,
            json={
                "domain": "Python",
                "interview_type": "Technical",
                "experience_level": "Intermediate",
                "difficulty": "Medium",
                "total_questions": 5,
                "personality": "Professional",
                "feedback_mode": "practice",
            },
        )
        assert start_res.status_code == 201
        interview_id = start_res.get_json()["interview"]["id"]
        q1_id = start_res.get_json()["current_question"]["id"]

        # Empty answer rejected
        empty_res = client.post(
            f"/api/interview/{interview_id}/answer",
            headers=h1,
            json={"question_id": q1_id, "answer": "   "},
        )
        assert empty_res.status_code == 400

        # 2. Submit answer 1 -> triggers contextual follow-up
        ans1 = client.post(
            f"/api/interview/{interview_id}/answer",
            headers=h1,
            json={
                "question_id": q1_id,
                "answer": "A list is mutable whereas a tuple is immutable.",
            },
        )
        assert ans1.status_code == 200
        ans1_data = ans1.get_json()
        assert ans1_data["next_action"] == "follow_up"
        assert ans1_data["evaluation"]["weighted_score_100"] == 78.0
        followup_id = ans1_data["next_question"]["id"]

        # 3. Submit follow-up answer -> ready for next question
        ans_fu = client.post(
            f"/api/interview/{interview_id}/answer",
            headers=h1,
            json={
                "question_id": followup_id,
                "answer": "Tuples can be used as dictionary keys because they are immutable and hashable.",
            },
        )
        assert ans_fu.status_code == 200
        assert ans_fu.get_json()["next_action"] == "ready_for_next"

        # 4. Generate next main question (adaptive difficulty stepped up to Hard!)
        next_res = client.post(f"/api/interview/{interview_id}/next", headers=h1)
        assert next_res.status_code == 201
        assert next_res.get_json()["question"]["question_number"] == 2
        assert next_res.get_json()["interview"]["current_difficulty"] == "Hard"

        # 5. Ownership isolation check (user 2 cannot view or complete user 1's session)
        forbidden = client.get(f"/api/interview/{interview_id}", headers=h2)
        assert forbidden.status_code == 403

        # 6. Complete interview & generate report
        comp_res = client.post(
            f"/api/interview/{interview_id}/complete",
            headers=h1,
            json={"duration_seconds": 420},
        )
        assert comp_res.status_code == 200
        comp_data = comp_res.get_json()
        assert comp_data["interview"]["status"] == "completed"
        assert comp_data["report"]["overall_score"] > 75

        # 7. Fetch report & download PDF
        rep_res = client.get(f"/api/interview/{interview_id}/report", headers=h1)
        assert rep_res.status_code == 200
        assert len(rep_res.get_json()["qa_comparisons"]) == 2

        pdf_res = client.get(f"/api/interview/{interview_id}/report/pdf", headers=h1)
        assert pdf_res.status_code == 200
        assert pdf_res.data.startswith(b"%PDF")

        # 8. Explain My Mistake endpoint
        exp_res = client.post(
            f"/api/interview/{interview_id}/explain-mistake",
            headers=h1,
            json={"response_id": q1_id},
        )
        assert exp_res.status_code == 200
        assert "hashability" in exp_res.get_json()["explanation"]["what_was_incorrect_or_missing"]

    # 9. Dashboard & History reflect the completed interview
    dash = client.get("/api/dashboard", headers=h1).get_json()
    assert dash["stats"]["total_interviews"] == 1
    assert dash["stats"]["best_score"] > 75

    hist = client.get("/api/interview/history", headers=h1).get_json()
    assert len(hist["interviews"]) == 1

    # 10. Delete interview cascade
    del_res = client.delete(f"/api/interview/{interview_id}", headers=h1)
    assert del_res.status_code == 200
    assert client.get(f"/api/interview/{interview_id}", headers=h1).status_code == 404


def test_ai_provider_selection_gemini_and_ollama(monkeypatch):
    """Verify automatic provider selection and Gemini/Ollama structured JSON handling."""
    from config import Config
    from services.openai_service import OpenAIService

    svc = OpenAIService()

    monkeypatch.setattr(Config, "AI_PROVIDER", "openai")
    monkeypatch.setattr(Config, "OPENAI_API_KEY", "")
    monkeypatch.setattr(Config, "GEMINI_API_KEY", "fake-gemini-key")
    monkeypatch.setattr(Config, "OLLAMA_API_KEY", "")
    assert svc._select_provider() == "gemini"

    monkeypatch.setattr(Config, "GEMINI_API_KEY", "")
    monkeypatch.setattr(Config, "OLLAMA_API_KEY", "fake-ollama-key")
    assert svc._select_provider() == "ollama"

    # Verify Ollama chat completions path parses structured JSON cleanly
    fake_completion = MagicMock()
    fake_completion.choices = [MagicMock(message=MagicMock(content='{"question": "Explain REST."}'))]
    with patch("services.openai_service.OpenAI") as mock_openai_cls:
        mock_openai_cls.return_value.chat.completions.create.return_value = fake_completion
        res = svc.create_structured_response(
            instructions="Interviewer",
            user_input="Ask a question",
            schema_name="q",
            json_schema={"type": "object"},
        )
        assert res["question"] == "Explain REST."

    # Verify Gemini path parses structured JSON cleanly
    monkeypatch.setattr(Config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(Config, "GEMINI_API_KEY", "fake-gemini-key")
    fake_gemini_completion = MagicMock()
    fake_gemini_completion.choices = [
        MagicMock(message=MagicMock(content='{"question": "What is polymorphism?"}'))
    ]
    with patch("services.openai_service.OpenAI") as mock_gem_cls:
        mock_gem_cls.return_value.chat.completions.create.return_value = fake_gemini_completion
        res_gem = svc.create_structured_response(
            instructions="Interviewer",
            user_input="Ask a question",
            schema_name="q",
            json_schema={"type": "object"},
        )
        assert res_gem["question"] == "What is polymorphism?"


def test_local_trained_nlp_interview_and_study_chatbot(client, monkeypatch):
    """Ensure Start Interview, Evaluation, and AI Study Chatbot work even with zero API keys."""
    from config import Config

    monkeypatch.setattr(Config, "AI_PROVIDER", "openai")
    monkeypatch.setattr(Config, "OPENAI_API_KEY", "")
    monkeypatch.setattr(Config, "GEMINI_API_KEY", "")
    monkeypatch.setattr(Config, "OLLAMA_API_KEY", "")
    monkeypatch.setattr(Config, "ALLOW_LOCAL_TRAINED_FALLBACK", True)

    token, _ = _register_and_login(client, "localtest@example.com", "Local Tester")
    headers = {"Authorization": f"Bearer {token}"}

    # AI status reports local_nlp cleanly
    status_res = client.get("/api/ai/status", headers=headers)
    assert status_res.status_code == 200
    assert status_res.get_json()["ai_provider"] == "local_nlp"

    # Start interview without external key -> succeeds using Local Trained NLP
    start_res = client.post(
        "/api/interview/start",
        headers=headers,
        json={
            "domain": "Python",
            "interview_type": "Technical",
            "experience_level": "Intermediate",
            "difficulty": "Medium",
            "total_questions": 5,
        },
    )
    assert start_res.status_code == 201
    interview_id = start_res.get_json()["interview"]["id"]
    q1_id = start_res.get_json()["current_question"]["id"]

    # Submit answer -> evaluates semantically with weighted formula
    ans_res = client.post(
        f"/api/interview/{interview_id}/answer",
        headers=headers,
        json={
            "question_id": q1_id,
            "answer": "A list is mutable and can be modified, whereas a tuple is immutable and can be used as a dictionary key.",
        },
    )
    assert ans_res.status_code == 200
    assert ans_res.get_json()["evaluation"]["weighted_score_100"] > 50

    # AI Study Chatbot answers student questions
    chat_res = client.post(
        "/api/assistant/chat",
        headers=headers,
        json={
            "domain": "Python",
            "message": "What is the Global Interpreter Lock (GIL)?",
            "history": [],
        },
    )
    assert chat_res.status_code == 200
    chat_data = chat_res.get_json()
    assert "GIL" in chat_data["answer"] or "mutex" in chat_data["answer"].lower()
    assert len(chat_data["key_points"]) >= 1
