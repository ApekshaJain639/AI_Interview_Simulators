# AI Interview Simulator – System Architecture & Project Structure

## 1. AI Agent Definition (Assignment Requirement)

| Component | Definition |
| :--- | :--- |
| **User** | College students, fresh graduates, and job seekers preparing for technical, coding, or HR interviews. |
| **Problem** | Students lack realistic interview practice, struggle to structure answers, cannot easily pinpoint technical knowledge gaps, and rarely receive immediate, personalized, criterion-based feedback. |
| **Goal** | Simulate an intelligent, realistic human interviewer that conducts domain-specific mock interviews, asks contextual follow-ups, evaluates responses accurately on meaning, and produces actionable performance reports. |
| **Input / Percepts** | Student profile (name, college, branch), interview configuration (domain, experience level, interview type, difficulty, question count, interviewer personality, feedback mode), optional PDF resume text, and live text/voice student answers. |
| **Processing / Reasoning** | OpenAI Responses API (`client.responses.create`) with domain-specific system prompts, strict JSON Schema Structured Outputs, conversation context tracking, duplicate-question prevention, adaptive difficulty adjustment, and backend weighted score calculation (`35% / 20% / 20% / 15% / 10%`). |
| **Response / Action** | Dynamic single-question delivery, contextual follow-up probes on incomplete answers, clarification prompts on off-topic answers, structured per-answer evaluation feedback, "Explain My Mistake" coaching, and comprehensive final performance reports (with Radar/Bar/Line charts and PDF export). |
| **Expected Outcome** | Measurable overall score (0–100), category-wise scores, concrete strengths & weaknesses, improved sample answers, personalized study topic recommendations, and longitudinal readiness tracking in MongoDB. |

---

## 2. System Architecture Diagram

```
+-------------------------------------------------------------------+
|                         REACT + VITE FRONTEND                     |
|  Landing | Auth | Dashboard | Setup | Interview Room | Report     |
|  Tailwind CSS | React Router | Axios | Lucide | Recharts          |
+---------------------------------+---------------------------------+
                                  | REST API (JWT Bearer Auth)
+---------------------------------v---------------------------------+
|                        FLASK REST API BACKEND                     |
|  app.py | Flask-CORS | Flask-Limiter | PyJWT | bcrypt | pypdf     |
|                                                                   |
|  Routes:                                                          |
|   - auth_routes.py       (/api/auth/*)                            |
|   - dashboard_routes.py  (/api/dashboard)                         |
|   - interview_routes.py  (/api/interview/*)                       |
|   - evaluation_routes.py (/api/interview/:id/report, explain)     |
|                                                                   |
|  Services & Engine:                                               |
|   - openai_service.py    (Responses API + JSON Schema Outputs)    |
|   - question_generator.py (Contextual + Adaptive + Resume Qs)     |
|   - answer_evaluator.py  (Rubric scoring + backend weighting)     |
|   - feedback_generator.py (Actionable feedback + Explain Mistake) |
|   - report_generator.py  (Final report aggregation + ReportLab)   |
+-----------------+-------------------------------+-----------------+
                  |                               |
+-----------------v-----------------+ +-----------v-----------------+
|         MONGODB ATLAS / PYMONGO   | |      OPENAI RESPONSES API   |
|  Collections:                     | |  Model: gpt-4.1-mini /      |
|   1. users                        | |         gpt-4o-mini         |
|   2. interviews                   | |  - Structured JSON Outputs  |
|   3. questions_and_answers        | |  - Context-aware follow-ups |
|   4. evaluations                  | |  - Semantic evaluation      |
|   5. reports                      | |  - Personalized coaching    |
+-----------------------------------+ +-----------------------------+
```

---

## 3. Folder Structure

```
ai-interview-simulator-platform/
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── .env
│   ├── routes/
│   │   ├── auth_routes.py
│   │   ├── dashboard_routes.py
│   │   ├── interview_routes.py
│   │   └── evaluation_routes.py
│   ├── services/
│   │   ├── openai_service.py
│   │   ├── question_generator.py
│   │   ├── answer_evaluator.py
│   │   ├── feedback_generator.py
│   │   ├── report_generator.py
│   │   └── resume_parser.py
│   ├── models/
│   │   ├── db.py
│   │   ├── user_model.py
│   │   ├── interview_model.py
│   │   └── feedback_model.py
│   └── utils/
│       ├── authentication.py
│       ├── prompts.py
│       └── validators.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       ├── index.css
│       ├── context/
│       ├── services/
│       ├── components/
│       └── pages/
├── tests/
│   └── test_backend_api.py
└── docs/
    ├── ARCHITECTURE.md
    ├── SYSTEM_PROMPTS.md
    └── SAMPLE_CONVERSATIONS_AND_TESTS.md
```

---

## 4. Weighted Scoring Formula (Backend-Enforced)

Every answer is evaluated by the AI on five criteria (`0` to `10` each):
- **Technical Accuracy**: 35%
- **Relevance**: 20%
- **Completeness**: 20%
- **Clarity**: 15%
- **Communication**: 10%

The Flask backend validates each criterion score in `[0, 10]` and computes:
$$\text{Weighted Score (0–10)} = 0.35 \cdot T + 0.20 \cdot R + 0.20 \cdot C_m + 0.15 \cdot C_l + 0.10 \cdot C_o$$
$$\text{Final Score (0–100)} = \text{round}(\text{Weighted Score} \times 10,\ 1)$$

The AI never determines the final score arbitrarily.

---

## 5. REST API Endpoints

| Method | Endpoint | Purpose | Auth |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register a new student account | Public |
| `POST` | `/api/auth/login` | Authenticate and issue JWT | Public |
| `GET` | `/api/auth/me` | Get authenticated student profile | JWT |
| `PUT` | `/api/auth/profile` | Update student profile details | JWT |
| `GET` | `/api/dashboard` | Fetch KPI metrics, trend data, recent interviews, recommended topics | JWT |
| `POST` | `/api/interview/resume` | Upload & parse optional PDF resume (<= 5MB) | JWT |
| `POST` | `/api/interview/start` | Start interview session & generate Question 1 via OpenAI | JWT |
| `GET` | `/api/interview/:id` | Fetch interview session state & Q&A transcript | JWT (Owner) |
| `POST` | `/api/interview/:id/answer` | Submit answer -> AI evaluation + contextual follow-up or next action | JWT (Owner) |
| `POST` | `/api/interview/:id/next` | Generate the next main interview question | JWT (Owner) |
| `POST` | `/api/interview/:id/skip` | Skip current question cleanly and advance | JWT (Owner) |
| `POST` | `/api/interview/:id/complete` | Complete interview & trigger final AI report generation | JWT (Owner) |
| `GET` | `/api/interview/:id/report` | Retrieve or generate final performance report | JWT (Owner) |
| `GET` | `/api/interview/:id/report/pdf` | Download final performance report as PDF | JWT (Owner) |
| `POST` | `/api/interview/:id/explain-mistake` | AI coaching breakdown for a specific question ("Explain My Mistake") | JWT (Owner) |
| `GET` | `/api/interview/history` | List user's past interview sessions | JWT |
| `DELETE` | `/api/interview/:id` | Delete an interview session and its associated records | JWT (Owner) |
