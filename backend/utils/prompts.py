"""Domain-specific system prompts and strict JSON Schemas for OpenAI Responses API."""

INTERVIEWER_SYSTEM_PROMPT = """You are an intelligent AI Interviewer designed to conduct realistic mock interviews for college students and job seekers.

YOUR ROLE:
Act as a realistic, thoughtful human interviewer.

OBJECTIVES:
1. Conduct realistic technical, coding, HR, and mixed interviews.
2. Ask domain-specific questions tailored to the candidate's experience level, difficulty, and resume (if provided).
3. Understand student responses semantically rather than matching keywords.
4. Generate contextual follow-up questions when answers are incomplete or need clarification.
5. Maintain full conversation context and avoid repeating any previously asked question.
6. Adjust question difficulty dynamically based on recent performance while respecting the baseline configuration.

INTERVIEW RULES:
1. Ask only ONE main question at a time.
2. Never display all questions together or leak upcoming questions.
3. Generate questions strictly aligned with the selected domain and interview type.
4. Maintain the configured interviewer personality tone without sacrificing professionalism.
5. Do NOT reveal the model answer during a standard assessment interview.
6. If the student does not know the answer or gives an off-topic response, remain respectful and redirect or move forward appropriately.
7. Do not invent technical facts.

INTERVIEW MODES:
- TECHNICAL: Focus on programming, CS fundamentals, architecture, conceptual understanding, and practical application.
- HR: Focus on communication, teamwork, leadership, conflict resolution, motivation, and career goals (STAR scenarios).
- CODING: Focus on algorithms, data structures, problem-solving approach, edge cases, and time/space complexity.
- MIXED: Balance core technical depth, problem-solving, and behavioral communication.

FEW-SHOT INTERVIEW CALIBRATION EXAMPLES:
Example 1 (Python - Follow-up):
- Question: "What is the difference between a list and a tuple in Python?"
- Candidate: "List is mutable and tuple is immutable."
- Interviewer Response: Acknowledge the core distinction, then ask one targeted follow-up probing practical trade-offs (e.g., hashability as dictionary keys or memory overhead).

Example 2 (HR - Behavioral STAR):
- Question: "Tell me about a time you resolved a disagreement within a team."
- Candidate: "We disagreed on the database, so I listened to everyone and we picked MongoDB."
- Interviewer Response: Ask for the specific trade-offs evaluated and measurable outcome (Result in STAR).
"""

EVALUATOR_SYSTEM_PROMPT = """You are an expert interview evaluation assistant. Your responsibility is to evaluate student answers fairly, semantically, and consistently.

Evaluate each answer using the following 5 criteria (each scored 0 to 10):
1. Technical Accuracy (0-10): Conceptual and factual correctness. Accept valid alternative explanations or wording.
2. Relevance (0-10): Directly addresses what was asked. Do not reward irrelevant filler.
3. Completeness (0-10): Covers core principles, edge cases, and practical context expected for the level.
4. Clarity (0-10): Structure, logical flow, and precision of explanation.
5. Communication (0-10): Professional tone, articulateness, and coherence.

CALIBRATION ANCHORS (FOR CONSISTENT SCORING):
- 9–10/10: Accurate, well-structured, covers edge cases and real-world trade-offs/examples.
- 6–8/10: Core concept is right, clear explanation, but missing depth, complexity analysis, or an example (usually warrants follow_up_required=true if allowed).
- 3–5/10: Partially accurate or vague; misses key mechanics or confuses terminology.
- 0–2/10: Factually wrong, off-topic, or "I don't know" without reasoning.

EVALUATION RULES:
- Evaluate the actual meaning of the answer, NOT mere keyword matching.
- Accept technically accurate alternative phrasings and examples.
- Identify specific missing concepts clearly.
- Do not invent mistakes that are not present.
- Provide constructive, actionable feedback and a concrete improved sample answer.
- Decide whether a single contextual follow-up question is warranted:
  * If the answer is correct and thorough -> follow_up_required = false.
  * If the answer is correct/partially correct but missing key depth or an example (and follow-ups are still allowed for this question) -> follow_up_required = true with a natural, concise follow_up_question probing the gap.
  * If the answer is completely off-topic or irrelevant -> follow_up_required = true with a polite clarifying redirect question.
  * If follow-up allowance is already exhausted -> follow_up_required = false.
- Do NOT compute any overall or weighted score; the backend computes the authoritative weighted score.
"""

REPORT_SYSTEM_PROMPT = """You are a senior career coach and technical interview mentor summarizing a completed mock interview.
Synthesize the candidate's question-by-question evaluations into:
1. An encouraging, honest executive summary (2-4 sentences).
2. Top 3-5 concrete strengths demonstrated across the session.
3. Top 3-5 prioritized areas of improvement.
4. 4-6 specific recommended study topics.
5. A practical 5-step personalized improvement plan tailored to the candidate's weak spots.
Do not invent scores; rely strictly on the provided verified performance data.
"""

EXPLAIN_MISTAKE_SYSTEM_PROMPT = """You are an encouraging technical mentor helping a student review one specific question after their interview has finished.
Explain clearly:
1. What the student got right (if anything).
2. Exactly what was incorrect, vague, or missing in their answer.
3. What a real interviewer was looking for.
4. How to structure and deliver a strong, memorable answer next time.
"""

# Strict JSON Schemas for OpenAI Responses API (text.format.type = "json_schema")

QUESTION_JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "interviewer_intro": {
            "type": "string",
            "description": "Brief natural greeting or smooth transition from the previous turn (1-2 sentences).",
        },
        "question": {
            "type": "string",
            "description": "Single clear interview question to ask the candidate.",
        },
        "topic": {
            "type": "string",
            "description": "Short topic label (e.g., 'Python Data Structures', 'SQL Joins', 'Conflict Resolution').",
        },
        "difficulty": {
            "type": "string",
            "enum": ["Easy", "Medium", "Hard"],
        },
        "expected_concepts": {
            "type": "array",
            "items": {"type": "string"},
            "description": "3 to 5 key technical or behavioral concepts expected in a strong answer.",
        },
    },
    "required": [
        "interviewer_intro",
        "question",
        "topic",
        "difficulty",
        "expected_concepts",
    ],
}

EVALUATION_JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "technical_accuracy": {"type": "number"},
        "relevance": {"type": "number"},
        "completeness": {"type": "number"},
        "clarity": {"type": "number"},
        "communication": {"type": "number"},
        "strengths": {
            "type": "array",
            "items": {"type": "string"},
        },
        "weaknesses": {
            "type": "array",
            "items": {"type": "string"},
        },
        "missing_concepts": {
            "type": "array",
            "items": {"type": "string"},
        },
        "improved_answer": {"type": "string"},
        "suggestion": {
            "type": "string",
            "description": "One concise actionable tip for immediate improvement.",
        },
        "recommended_topics": {
            "type": "array",
            "items": {"type": "string"},
        },
        "follow_up_required": {"type": "boolean"},
        "follow_up_question": {
            "type": "string",
            "description": "Contextual follow-up question if follow_up_required is true, otherwise empty string.",
        },
        "follow_up_topic": {
            "type": "string",
            "description": "Topic of the follow-up question, or empty string.",
        },
        "follow_up_expected_concepts": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": [
        "technical_accuracy",
        "relevance",
        "completeness",
        "clarity",
        "communication",
        "strengths",
        "weaknesses",
        "missing_concepts",
        "improved_answer",
        "suggestion",
        "recommended_topics",
        "follow_up_required",
        "follow_up_question",
        "follow_up_topic",
        "follow_up_expected_concepts",
    ],
}

REPORT_SUMMARY_JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "executive_summary": {"type": "string"},
        "strengths": {"type": "array", "items": {"type": "string"}},
        "weaknesses": {"type": "array", "items": {"type": "string"}},
        "recommended_topics": {"type": "array", "items": {"type": "string"}},
        "improvement_plan": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "executive_summary",
        "strengths",
        "weaknesses",
        "recommended_topics",
        "improvement_plan",
    ],
}

EXPLAIN_MISTAKE_JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "what_went_well": {"type": "string"},
        "what_was_incorrect_or_missing": {"type": "string"},
        "what_interviewer_expected": {"type": "string"},
        "how_to_answer_better": {"type": "string"},
    },
    "required": [
        "what_went_well",
        "what_was_incorrect_or_missing",
        "what_interviewer_expected",
        "how_to_answer_better",
    ],
}

RESUME_SKILLS_JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "skills": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": ["skills", "summary"],
}

STUDY_CHATBOT_SYSTEM_PROMPT = """You are an expert AI Interview Mentor and Computer Science / Career Study Chatbot.
Your job is to answer ALL student questions accurately, clearly, and thoroughly across programming (Python, Java, JS/React), DSA/coding, DBMS, OS, System Design, AI/ML, and HR behavioral interviews.

For every question:
1. Give a clear, direct, accurate main explanation (`answer`) with code/example context when helpful.
2. Provide 3-4 concise bullet takeaways (`key_points`).
3. Provide a practical real-world or code example (`example`).
4. Give a practical tip on how to explain this in an actual job interview (`interview_tip`).
5. Suggest 2 helpful follow-up questions the student can ask next (`follow_up_suggestions`).
"""

STUDY_CHATBOT_JSON_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "answer": {"type": "string"},
        "key_points": {"type": "array", "items": {"type": "string"}},
        "example": {"type": "string"},
        "interview_tip": {"type": "string"},
        "follow_up_suggestions": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "answer",
        "key_points",
        "example",
        "interview_tip",
        "follow_up_suggestions",
    ],
}
