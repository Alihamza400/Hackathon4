# Course Companion FTE — Phase 1 (Deterministic Backend)

This repository implements the Phase 1 deterministic backend and ChatGPT App manifest for the Course Companion FTE hackathon.

## Quick start (Windows / PowerShell)

1. Create a Python virtual environment and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install backend dependencies:

```powershell
cd backend
pip install -r requirements.txt
```

3. Configure environment variables:
- Copy `backend/.env.example` to `backend/.env` and update values (DB connection, JWT secret, etc.).

4. Prepare the database:
- This project expects a MySQL-compatible database. Use the SQL scripts in `backend/sql/` to create schema and seed content.

Example (MySQL CLI):

```powershell
mysql -u root -p < backend/sql/schema_phase1_mysql.sql
mysql -u root -p course_companion < backend/sql/seed_courses_content.sql
```

5. Run the backend (development):

```powershell
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

6. Verify endpoints:
- Health: `http://localhost:8000/api/v1/health`
- OpenAPI YAML for ChatGPT app: `http://localhost:8000/openapi.yaml`

## ChatGPT App testing
- The ChatGPT App manifest is at `frontend/chatgpt-app/manifest.yaml`. The backend URLs are configured to `http://localhost:8000` for local testing.
- Use the ChatGPT Apps developer flow to load the manifest and test conversations.

## Notes
- Phase 1 enforces a Zero-Backend-LLM constraint: backend performs no LLM calls. All tutoring/answering is performed client-side (ChatGPT App) using the seeded content and deterministic endpoints.
- For Phase 2/3, hybrid endpoints and a web frontend can be added while keeping Phase 1 APIs stable.

## Next steps (suggested)
- Add a small test script to exercise key endpoints.
- Add CI to run linting and unit tests.
- Scaffold Phase 3 Next.js web frontend.
