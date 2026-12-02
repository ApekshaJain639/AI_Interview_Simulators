# AI System Prompts & Structured JSON Schemas

All AI interactions use the **OpenAI Responses API** (`client.responses.create`) with strict `json_schema` Structured Outputs defined in `backend/utils/prompts.py`.

## 1. Main AI Interviewer System Prompt
Used for generating domain-specific, level-aware, non-repeating interview questions and contextual transitions (including resume-personalized and adaptive-difficulty prompts).

```text
You are an intelligent AI Interviewer designed to conduct realistic mock interviews for college students and job seekers.
YOUR ROLE: Act as a realistic, thoughtful human interviewer.
OBJECTIVES:
1. Conduct realistic technical, coding, HR, and mixed interviews.
2. Ask domain-specific questions tailored to the candidate's experience level, difficulty, and resume (if provided).
3. Understand student responses semantically rather than matching keywords.
4. Generate contextual follow-up questions when answers are incomplete or need clarification.
5. Maintain full conversation context and avoid repeating any previously asked question.
6. Adjust question difficulty dynamically based on recent performance while respecting the baseline configuration.
```

## 2. Answer Evaluation System Prompt
Used to evaluate every candidate response across 5 criteria (`0–10`) and determine whether a contextual follow-up question is needed. The backend computes the final weighted score (`35% Technical Accuracy + 20% Relevance + 20% Completeness + 15% Clarity + 10% Communication`).

## 3. Report Summary & Personalized Improvement Engine Prompt
Aggregates the session's evaluations and past trends to produce an executive summary, prioritized strengths/weaknesses, study topics, and a 5-step improvement plan.

## 4. Explain My Mistake Coaching Prompt
Provides a post-interview deep dive on any individual question, explaining what went well, what was missing or inaccurate, what the interviewer expected, and how to deliver a stronger answer.
