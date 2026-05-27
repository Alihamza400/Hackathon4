from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas import CourseOut, LessonOut, ModuleOut

router = APIRouter()


@router.get("/courses", response_model=list[CourseOut])
def list_courses(db: Session = Depends(get_db)) -> list[CourseOut]:
    rows = db.execute(
        text(
            """
            SELECT id, slug, title, description, grade_level, version_label
            FROM courses
            WHERE is_published = 1
            ORDER BY title ASC
            """
        )
    ).mappings()
    return [CourseOut(**row) for row in rows]


@router.get("/courses/{course_id}/modules", response_model=list[ModuleOut])
def list_modules(course_id: str, db: Session = Depends(get_db)) -> list[ModuleOut]:
    rows = db.execute(
        text(
            """
            SELECT id, course_id, position, title
            FROM modules
            WHERE course_id = :course_id AND is_published = 1
            ORDER BY position ASC
            """
        ),
        {"course_id": course_id},
    ).mappings()
    return [ModuleOut(**row) for row in rows]


@router.get("/lessons/{lesson_id}", response_model=LessonOut)
def get_lesson(lesson_id: str, db: Session = Depends(get_db)) -> LessonOut:
    lesson = db.execute(
        text(
            """
            SELECT id, module_id, position, title, objective_code, est_minutes
            FROM lessons
            WHERE id = :lesson_id AND is_published = 1
            """
        ),
        {"lesson_id": lesson_id},
    ).mappings().first()
    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    assets = db.execute(
        text(
            """
            SELECT asset_type, r2_bucket, r2_key, mime_type, is_primary
            FROM lesson_assets
            WHERE lesson_id = :lesson_id
            ORDER BY is_primary DESC, id ASC
            """
        ),
        {"lesson_id": lesson_id},
    ).mappings()

    payload = dict(lesson)
    payload["assets"] = [dict(row) for row in assets]
    return LessonOut(**payload)


@router.get("/lessons/{lesson_id}/next", response_model=LessonOut)
def get_next_lesson(lesson_id: str, db: Session = Depends(get_db)) -> LessonOut:
    current = db.execute(
        text(
            """
            SELECT l.id, l.module_id, l.position, m.course_id
            FROM lessons l
            JOIN modules m ON m.id = l.module_id
            WHERE l.id = :lesson_id
            """
        ),
        {"lesson_id": lesson_id},
    ).mappings().first()
    if current is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    nxt = db.execute(
        text(
            """
            SELECT l.id
            FROM lessons l
            JOIN modules m ON m.id = l.module_id
            WHERE m.course_id = :course_id
              AND (m.position > :module_position
                  OR (m.position = :module_position AND l.position > :lesson_position))
              AND l.is_published = 1 AND m.is_published = 1
            ORDER BY m.position ASC, l.position ASC
            LIMIT 1
            """
        ),
        {
            "course_id": current["course_id"],
            "module_position": _module_position(db, current["module_id"]),
            "lesson_position": current["position"],
        },
    ).mappings().first()

    if nxt is None:
        raise HTTPException(status_code=404, detail="No next lesson")
    return get_lesson(nxt["id"], db)


@router.get("/lessons/{lesson_id}/prev", response_model=LessonOut)
def get_prev_lesson(lesson_id: str, db: Session = Depends(get_db)) -> LessonOut:
    current = db.execute(
        text(
            """
            SELECT l.id, l.module_id, l.position, m.course_id
            FROM lessons l
            JOIN modules m ON m.id = l.module_id
            WHERE l.id = :lesson_id
            """
        ),
        {"lesson_id": lesson_id},
    ).mappings().first()
    if current is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    prev = db.execute(
        text(
            """
            SELECT l.id
            FROM lessons l
            JOIN modules m ON m.id = l.module_id
            WHERE m.course_id = :course_id
              AND (m.position < :module_position
                  OR (m.position = :module_position AND l.position < :lesson_position))
              AND l.is_published = 1 AND m.is_published = 1
            ORDER BY m.position DESC, l.position DESC
            LIMIT 1
            """
        ),
        {
            "course_id": current["course_id"],
            "module_position": _module_position(db, current["module_id"]),
            "lesson_position": current["position"],
        },
    ).mappings().first()

    if prev is None:
        raise HTTPException(status_code=404, detail="No previous lesson")
    return get_lesson(prev["id"], db)


def _module_position(db: Session, module_id: str) -> int:
    row = db.execute(
        text("SELECT position FROM modules WHERE id = :module_id"),
        {"module_id": module_id},
    ).first()
    return int(row[0]) if row else 0

