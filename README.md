# AI Interview Simulator – Intelligent Mock Interview & Performance Evaluation Platform

A full-stack, AI-powered mock interview platform built with **React + Vite + Tailwind CSS + Recharts**, **Python Flask REST API**, **MongoDB Atlas (PyMongo)**, and the **OpenAI Responses API** with Structured JSON Outputs.

## Key Features
- **Genuine OpenAI Intelligence**: Uses `client.responses.create` with strict `json_schema` Structured Outputs for dynamic question generation, semantic answer evaluation, contextual follow-up probes, report synthesis, and "Explain My Mistake" coaching.
- **Backend-Enforced Weighted Scoring**: Computes the authoritative `0–100` score on the Flask server (`35% Technical Accuracy + 20% Relevance + 20% Completeness + 15% Clarity + 10% Communication`).
- **5 MongoDB Collections**: `users`, `interviews`, `questions_and_answers`, `evaluations`, `reports` with automatic index creation.
- **Resume-Personalized Interviews**: Secure PDF upload (`<= 5 MB`, magic-byte validated) extracts skills & projects to tailor questions.
- **Modern SaaS UI (Light & Dark Themes)**: Landing page, JWT-secured Auth, Student Dashboard, Interview Setup, AI Interview Room (with live timer, voice dictation, TTS readout, Practice/Assessment modes), Performance Report (Radar/Bar charts + ReportLab PDF download), and Interview History.

## Quick Start

### 1. Backend Setup (Flask + MongoDB + OpenAI)
```bash
cd backend
pip install -r requirements.txt
```
Edit `backend/.env` and set your real keys:
```env
OPENAI_API_KEY=sk-your-openai-api-key
MONGO_URI=mongodb+srv://<user>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
JWT_SECRET_KEY=your-strong-random-secret
```
Run the Flask API server:
```bash
python app.py
```
The backend starts at `http://127.0.0.1:5000`. Health check: `GET http://127.0.0.1:5000/api/health`.

### 2. Frontend Setup (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

### 3. Running Automated Tests
```bash
python -m pytest tests/test_backend_api.py -v
```
