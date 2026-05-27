from fastapi import APIRouter, HTTPException
from typing import Dict

from app.services.navigation_service import NavigationService

router = APIRouter()

@router.get("/{course_id}/next", summary="Get next section ID for a course")
async def get_next_section(course_id: str) -> Dict[str, str]:
    try:
        next_id = NavigationService.get_next(course_id)
        return {"next": next_id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/{course_id}/prev", summary="Get previous section ID for a course")
async def get_prev_section(course_id: str) -> Dict[str, str]:
    try:
        prev_id = NavigationService.get_prev(course_id)
        return {"prev": prev_id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
