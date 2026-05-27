from fastapi import APIRouter, HTTPException
from pathlib import Path
from typing import List

from app.services.content_service import ContentService

router = APIRouter()

@router.get("/list", summary="List available courses")
async def list_courses() -> List[str]:
    return ContentService.list_courses()

@router.get("/{course_id}", summary="Get course content (markdown)")
async def get_course(course_id: str) -> str:
    try:
        return ContentService.get_course_markdown(course_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Course not found")
