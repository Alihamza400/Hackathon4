# Gemini Project Context: Course Companion FTE

This document provides essential context and instructions for AI agents working on the Course Companion FTE project.

## Project Overview
Course Companion FTE is an AI-native educational tutor developed as a multi-phase hackathon project. It aims to provide a 24/7 learning experience through a "Digital Full-Time Equivalent" (FTE) AI agent.

### Architecture (Phase 1)
- **Zero-Backend-LLM Constraint:** The backend is strictly deterministic and performs no LLM calls. It serves as a grounded knowledge base.
- **Backend:** Built with FastAPI (Python) and SQLAlchemy (MySQL). It handles content delivery, navigation, quizzes, progress tracking, and skill-based explanations (e.g., Socratic tutor).
- **Frontend:** A ChatGPT App (Custom GPT) that uses the backend APIs as tools. The system prompt enforces that all educational content must be retrieved from the backend.
- **Data Model:** Course content is stored as JSON and Markdown files in `backend/data/courses/`.

## Core Technologies
- **Backend:** Python, FastAPI, SQLAlchemy, Pydantic, Uvicorn.
- **Database:** MySQL.
- **AI Integration:** ChatGPT (Custom GPT) via OpenAPI manifest.

## Building and Running

### Backend Setup
1.  **Environment:**
    ```powershell
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    ```
2.  **Dependencies:**
    ```powershell
    cd backend
    pip install -r requirements.txt
    ```
3.  **Configuration:**
    - Copy `backend/.env.example` to `backend/.env` and configure your database settings.
4.  **Database Initialization:**
    - Run the schema script: `mysql -u root -p < backend/sql/schema_phase1_mysql.sql`
    - Generate seed data (optional): `python backend/scripts/generate_seed_from_courses.py`
    - Import seed data: `mysql -u root -p course_companion < backend/sql/seed_courses_content.sql`
5.  **Execution:**
    ```powershell
    uvicorn app.main:app --reload
    ```
    - API Documentation: `http://localhost:8000/docs`
    - Health Check: `http://localhost:8000/health`

### Frontend Setup
- The Phase 1 frontend is a ChatGPT App. The manifest and system prompt are located in `frontend/chatgpt-app/`.
- To deploy/test, use the developer flow in ChatGPT to load the `openapi.yaml` (served by the backend).

## Development Conventions

### Zero-Backend-LLM (Phase 1)
- **Strict Determinism:** Do not add any OpenAI/Gemini API calls to the `backend/` during Phase 1 tasks.
- **Content Grounding:** All responses provided by the backend must be derived from the `data/` directory or the database.

### Code Structure
- `backend/app/api/`: API endpoint definitions.
- `backend/app/services/`: Business logic and data access.
- `backend/app/router/`: FastAPI routers.
- `backend/data/courses/`: Raw course content (JSON/MD).
- `skills/`: Markdown-based definitions for AI behaviors (e.g., `socratic-tutor.md`).

### Testing
- TODO: Implement unit tests in `backend/tests/`.
- Ensure new API endpoints are documented in the OpenAPI spec.

## Important Files
- `README.md`: General project overview.
- `AGENTS.md`: High-level guidance for AI agents (historical context).
- `CONTEXT.md`: Architectural details and frontend roadmap.
- `backend/app/main.py`: Application entry point.
- `frontend/chatgpt-app/system_prompt.md`: The "brain" of the ChatGPT frontend.
