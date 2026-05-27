# AGENTS.md

## Purpose
This repository is for the "Course Companion FTE" hackathon project.
It is an AI-native educational tutor built around the Phase-based requirements from `Course Companion FTE Hackathon IV.pdf`.

## What an AI coding agent should know
- The project is a multi-phase hackathon deliverable:
  1. **Phase 1:** ChatGPT App with a deterministic backend (Zero-Backend-LLM).
  2. **Phase 2:** Add up to 2 selective premium hybrid features.
  3. **Phase 3:** Add a standalone web frontend.
- Phase 1 backend must contain **no LLM API calls**, **no RAG**, **no prompt orchestration**, and **no agent loops**.
- Required Phase 1 features:
  - Content delivery
  - Navigation APIs
  - Grounded Q&A
  - Rule-based quizzes
  - Progress tracking
  - Freemium access gate
- Phase 2 hybrid features must be:
  - feature-scoped
  - premium-gated
  - cost-tracked
  - clearly separated from Phase 1 logic
- Phase 3 should unify into a full web application using the same backend API surface.

## Current workspace status
- Present in workspace:
  - `Course Companion FTE Hackathon IV.pdf`
  - `Course Companion FTE Hackathon IV.txt` (extracted spec)
  - `extract_pdf_text.py` (utility script)
  - `skills/` directory (existing extension-related artifacts)
- No codebase structure, build config, or application source exists yet.

## Recommended repository structure
Use this structure when scaffolding the project:

```
/backend
  app/
  api/
  data/
  skills/
  tests/
  requirements.txt
  Dockerfile
  README.md
/frontend
  chatgpt-app/
  web-app/
/docs
  architecture-diagram.png
  spec.md
  cost-analysis.md
  api.md
README.md
AGENTS.md
```

## Important conventions
- Treat the provided PDF and extracted text as the authoritative spec.
- Do not assume any backend LLM capability exists in Phase 1.
- Keep zero-LLM behavior strict and well-separated from later hybrid logic.
- Prefer simple, deterministic API behavior for the initial backend.
- Document all hybrid decisions and cost assumptions clearly.

## Suggested next tasks for an AI agent
- Scaffold the backend with FastAPI, deterministic API endpoints, and static course content storage.
- Create `SKILL.md` templates for runtime agent skills such as `concept-explainer`, `quiz-master`, `socratic-tutor`, and `progress-motivator`.
- Scaffold the ChatGPT App manifest and a web frontend starter.
- Add repo-level docs describing the hackathon phases and deliverables.
