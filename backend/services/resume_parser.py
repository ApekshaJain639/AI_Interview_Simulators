"""Secure PDF resume parser and AI skill extractor."""

from __future__ import annotations

import io
import re
from typing import Any, Optional

from pypdf import PdfReader

from config import Config
from services.openai_service import AIConfigurationError, AIServiceError, OpenAIService, openai_service
from utils.prompts import RESUME_SKILLS_JSON_SCHEMA

COMMON_TECH_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "React", "Node.js", "Flask",
    "FastAPI", "Django", "MongoDB", "SQL", "PostgreSQL", "MySQL", "Docker",
    "Kubernetes", "AWS", "Machine Learning", "Deep Learning", "TensorFlow",
    "PyTorch", "Pandas", "NumPy", "Git", "REST API", "HTML", "CSS", "C++",
    "Data Structures", "Algorithms", "System Design",
]


def extract_resume_text_and_skills(
    raw_bytes: bytes, ai_client: Optional[OpenAIService] = None
) -> dict[str, Any]:
    """Extract clean text from a PDF resume and identify technical skills."""
    reader = PdfReader(io.BytesIO(raw_bytes))
    pages_text = []
    for page in reader.pages[:8]:
        txt = page.extract_text() or ""
        if txt.strip():
            pages_text.append(txt.strip())

    full_text = "\n".join(pages_text).strip()
    full_text = re.sub(r"\s+\n", "\n", full_text)[:12000]

    if not full_text:
        raise ValueError(
            "Could not extract readable text from the PDF. Please upload a text-based PDF resume."
        )

    service = ai_client or openai_service
    try:
        parsed = service.create_structured_response(
            instructions=(
                "Extract key technical skills, tools, frameworks, and a 2-sentence candidate "
                "background summary from the resume text."
            ),
            user_input=f"RESUME TEXT:\n{full_text[:6000]}",
            schema_name="resume_skills",
            json_schema=RESUME_SKILLS_JSON_SCHEMA,
            model=Config.OPENAI_MODEL,
            temperature=0.1,
            max_output_tokens=400,
        )
        skills = [s.strip() for s in parsed.get("skills", []) if s.strip()][:20]
        summary = parsed.get("summary", "").strip()
    except (AIConfigurationError, AIServiceError):
        lower = full_text.lower()
        skills = [s for s in COMMON_TECH_SKILLS if s.lower() in lower][:15]
        summary = full_text[:280]

    return {
        "resume_text": full_text,
        "skills": skills,
        "summary": summary,
        "char_count": len(full_text),
    }
