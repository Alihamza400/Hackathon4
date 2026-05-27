from fastapi import APIRouter

from app.api.endpoints import auth, content, gate, health, progress, qa, quiz, skill

api_router = APIRouter()

api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(content.router, prefix="/content", tags=["content"])
api_router.include_router(qa.router, prefix="/qa", tags=["grounded-qa"])
api_router.include_router(quiz.router, prefix="/quiz", tags=["quiz"])
api_router.include_router(progress.router, prefix="/progress", tags=["progress"])
api_router.include_router(gate.router, prefix="/gate", tags=["freemium-gate"])
api_router.include_router(skill.router, prefix="/skill", tags=["skill"])
