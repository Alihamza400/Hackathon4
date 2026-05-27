from fastapi import APIRouter, HTTPException
from typing import List

from app.services.skill_service import SkillService

router = APIRouter()

@router.get("/list", summary="List available skill explanations")
async def list_skills() -> List[str]:
    return SkillService.list_skills()

@router.get("/explain/{skill_name}", summary="Explain a concept using a deterministic skill")
async def explain_skill(skill_name: str) -> str:
    try:
        return SkillService.get_skill_markdown(skill_name)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Skill not found")
