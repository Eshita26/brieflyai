# BrieflyAI – AI-Powered Project Requirements Analyzer

BrieflyAI transforms vague client project descriptions into structured, evidence-backed project briefs using AI.

## Features

- AI-powered project requirement analysis using Groq.
- Identifies confirmed, needs-confirmation, and missing requirements.
- Generates client clarification questions.
- Verifies evidence against the original client description.
- Stores project briefs and client responses in MongoDB Atlas.
- Generates downloadable PDF project briefs.

## Tech Stack

- Python
- FastAPI
- Groq API
- MongoDB Atlas
- Pydantic
- ReportLab

## Project Structure

```text
brieflyai-backend/
├── database/
├── pdf/
├── routers/
├── services/
├── tests/
├── main.py
├── schemas.py
├── prompts.py
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file using `.env.example`.
5. Add your Groq API key and MongoDB connection string.

## Run the Backend

```bash
uvicorn main:app --reload
```

API documentation:

`http://127.0.0.1:8000/docs`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/analyze` | Analyze a client project description |
| POST | `/answer` | Submit an answer to a clarification question |
| GET | `/export/{brief_id}` | Download the project brief as PDF |
| GET | `/health` | Check API health |

## Team

BrieflyAI – Hackathon Project