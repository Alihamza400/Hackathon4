# Course Companion Backend (Phase 1)

Deterministic FastAPI backend for the Course Companion FTE hackathon.

## What is implemented

1. Content APIs (`/courses`, modules, lesson detail, next/prev navigation)
2. Grounded Q&A lookup from seeded deterministic Q&A table
3. Rule-based quiz fetch and scoring with DB persistence
4. Lesson progress upsert/read APIs
5. Freemium feature gate check and quota consume APIs
6. Health endpoint with DB connectivity check
7. Auth APIs (signup/login/refresh/me) with bearer-token authorization for user routes

## Run locally

1. Create and activate a Python environment.
2. Install dependencies:

```bash
pip install -r backend/requirements.txt
```

3. Copy env file and set values:

```bash
cp backend/.env.example backend/.env
```

4. Start server:

```bash
uvicorn app.main:app --reload --app-dir backend
```

5. Open docs:

`http://127.0.0.1:8000/docs`

## Important

1. This backend expects the MySQL schema in `backend/sql/schema_phase1_mysql.sql`.
2. Seed content can be generated from `courses/` with:

```bash
python backend/scripts/generate_seed_from_courses.py
```

3. Then import:

```bash
mysql -u <user> -p course_companion < backend/sql/seed_courses_content.sql
```

## Auth flow

1. Sign up: `POST /api/v1/auth/signup`
2. Login: `POST /api/v1/auth/login`
3. Add `Authorization: Bearer <access_token>` for protected endpoints.
4. Refresh token: `POST /api/v1/auth/refresh`
