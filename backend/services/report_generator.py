"""Final performance report aggregator, AI summary generator, and ReportLab PDF exporter."""

from __future__ import annotations

import io
from typing import Any, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config import Config
from services.openai_service import OpenAIService, openai_service
from utils.prompts import REPORT_SUMMARY_JSON_SCHEMA, REPORT_SYSTEM_PROMPT


def _determine_readiness(overall_score: float) -> str:
    if overall_score >= 85:
        return "Interview Ready"
    if overall_score >= 70:
        return "Strong Progress"
    if overall_score >= 50:
        return "Developing"
    return "Needs Foundation"


def generate_final_report(
    *,
    interview: dict[str, Any],
    qas: list[dict[str, Any]],
    evaluations: list[dict[str, Any]],
    ai_client: Optional[OpenAIService] = None,
) -> dict[str, Any]:
    """Compute backend category averages and synthesize the AI final report."""
    service = ai_client or openai_service

    if evaluations:
        count = len(evaluations)
        avg_tech = round(sum(e["technical_accuracy"] for e in evaluations) / count, 1)
        avg_rel = round(sum(e["relevance"] for e in evaluations) / count, 1)
        avg_comp = round(sum(e["completeness"] for e in evaluations) / count, 1)
        avg_clar = round(sum(e["clarity"] for e in evaluations) / count, 1)
        avg_comm = round(sum(e["communication"] for e in evaluations) / count, 1)
        overall_score = round(
            sum(e["weighted_score_100"] for e in evaluations) / count, 1
        )
    else:
        avg_tech = avg_rel = avg_comp = avg_clar = avg_comm = 0.0
        overall_score = 0.0

    category_scores = {
        "technical_knowledge": round(avg_tech * 10, 1),
        "answer_relevance": round(avg_rel * 10, 1),
        "problem_solving": round(avg_comp * 10, 1),
        "clarity": round(avg_clar * 10, 1),
        "communication": round(avg_comm * 10, 1),
    }
    readiness_level = _determine_readiness(overall_score)

    qa_digest_lines = []
    eval_by_resp = {e["response_id"]: e for e in evaluations}
    for qa in qas:
        ev = eval_by_resp.get(qa["id"])
        score_str = f"{ev['weighted_score_100']}/100" if ev else "Skipped (0/100)"
        weaknesses = ", ".join(ev.get("weaknesses", [])) if ev else "Skipped question"
        qa_digest_lines.append(
            f"- Topic: {qa.get('topic')} | Score: {score_str}\n"
            f"  Q: {qa.get('question')}\n"
            f"  A: {qa.get('student_answer') or '[Skipped]'}\n"
            f"  Gaps: {weaknesses}"
        )

    user_prompt = f"""Synthesize a final mock interview performance report for this candidate.

INTERVIEW SUMMARY:
- Domain: {interview.get('domain')}
- Type: {interview.get('interview_type')}
- Experience Level: {interview.get('experience_level')}
- Difficulty: {interview.get('difficulty')}
- Verified Overall Score (backend-computed): {overall_score}/100 ({readiness_level})
- Category Averages (0-100):
  * Technical Knowledge: {category_scores['technical_knowledge']}
  * Answer Relevance: {category_scores['answer_relevance']}
  * Problem Solving / Completeness: {category_scores['problem_solving']}
  * Clarity: {category_scores['clarity']}
  * Communication: {category_scores['communication']}

QUESTION-BY-QUESTION PERFORMANCE:
{chr(10).join(qa_digest_lines) if qa_digest_lines else 'No questions answered.'}
"""

    ai_summary = service.create_structured_response(
        instructions=REPORT_SYSTEM_PROMPT,
        user_input=user_prompt,
        schema_name="final_interview_report",
        json_schema=REPORT_SUMMARY_JSON_SCHEMA,
        model=Config.OPENAI_MODEL,
        temperature=0.35,
        max_output_tokens=1100,
    )

    return {
        "overall_score": overall_score,
        "category_scores": category_scores,
        "readiness_level": readiness_level,
        "executive_summary": ai_summary["executive_summary"].strip(),
        "strengths": [s.strip() for s in ai_summary["strengths"] if s.strip()][:5],
        "weaknesses": [w.strip() for w in ai_summary["weaknesses"] if w.strip()][:5],
        "recommended_topics": [
            t.strip() for t in ai_summary["recommended_topics"] if t.strip()
        ][:6],
        "improvement_plan": [
            p.strip() for p in ai_summary["improvement_plan"] if p.strip()
        ][:6],
    }


def build_report_pdf(
    *,
    student_name: str,
    interview: dict[str, Any],
    report: dict[str, Any],
    qa_comparisons: list[dict[str, Any]],
) -> bytes:
    """Render a clean downloadable PDF performance report using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=44,
        rightMargin=44,
        topMargin=44,
        bottomMargin=44,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#312E81"),
        spaceAfter=6,
    )
    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#4338CA"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#1F2937"),
    )

    story = [
        Paragraph("AI Interview Simulator – Performance Report", title_style),
        Paragraph(
            f"Candidate: <b>{student_name}</b> &nbsp;|&nbsp; Domain: <b>{interview.get('domain')}</b> "
            f"({interview.get('interview_type')} • {interview.get('difficulty')})",
            body_style,
        ),
        Paragraph(
            f"Overall Score: <b>{report.get('overall_score')}/100</b> &nbsp;|&nbsp; "
            f"Readiness Indicator: <b>{report.get('readiness_level')}</b>",
            body_style,
        ),
        Spacer(1, 10),
        Paragraph("Executive Summary", section_style),
        Paragraph(report.get("executive_summary", ""), body_style),
        Spacer(1, 8),
        Paragraph("Category-Wise Scores (0–100)", section_style),
    ]

    cat = report.get("category_scores", {})
    table_data = [
        ["Category", "Score"],
        ["Technical Knowledge", f"{cat.get('technical_knowledge', 0)}/100"],
        ["Answer Relevance", f"{cat.get('answer_relevance', 0)}/100"],
        ["Problem Solving / Completeness", f"{cat.get('problem_solving', 0)}/100"],
        ["Clarity", f"{cat.get('clarity', 0)}/100"],
        ["Communication", f"{cat.get('communication', 0)}/100"],
    ]
    tbl = Table(table_data, colWidths=[300, 120])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4F46E5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(tbl)

    story.append(Paragraph("Key Strengths", section_style))
    for item in report.get("strengths", []):
        story.append(Paragraph(f"• {item}", body_style))

    story.append(Paragraph("Areas for Improvement", section_style))
    for item in report.get("weaknesses", []):
        story.append(Paragraph(f"• {item}", body_style))

    story.append(Paragraph("Recommended Study Topics", section_style))
    story.append(
        Paragraph(", ".join(report.get("recommended_topics", [])), body_style)
    )

    story.append(Paragraph("Personalized Improvement Plan", section_style))
    for idx, step in enumerate(report.get("improvement_plan", []), start=1):
        story.append(Paragraph(f"{idx}. {step}", body_style))

    if qa_comparisons:
        story.append(Paragraph("Question-by-Question Review", section_style))
        for item in qa_comparisons:
            story.append(
                Paragraph(
                    f"<b>Q{item.get('question_number')}: {item.get('question')}</b> "
                    f"(Score: {item.get('score_100', 0)}/100)",
                    body_style,
                )
            )
            story.append(
                Paragraph(
                    f"<i>Your Answer:</i> {item.get('student_answer') or '[Skipped]'}",
                    body_style,
                )
            )
            if item.get("improved_answer"):
                story.append(
                    Paragraph(
                        f"<i>Improved Sample Answer:</i> {item['improved_answer']}",
                        body_style,
                    )
                )
            story.append(Spacer(1, 6))

    doc.build(story)
    return buffer.getvalue()
