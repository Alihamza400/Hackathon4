from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import db_transaction, get_db
from app.schemas import ProgressOut, ProgressUpsertRequest

router = APIRouter()


@router.post("/lessons/{lesson_id}", response_model=ProgressOut)
def upsert_lesson_progress(
    lesson_id: str,
    payload: ProgressUpsertRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProgressOut:
    user_id = current_user["id"]
    with db_transaction(db):
        db.execute(
            text(
                """
                INSERT INTO lesson_progress
                (user_id, lesson_id, status, progress_pct, first_opened_at, last_seen_at, completed_at, attempts_count)
                VALUES
                (:user_id, :lesson_id, :status, :progress_pct, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP,
                 CASE WHEN :status = 'completed' THEN CURRENT_TIMESTAMP ELSE NULL END, :attempts_count)
                ON DUPLICATE KEY UPDATE
                  status = VALUES(status),
                  progress_pct = VALUES(progress_pct),
                  last_seen_at = CURRENT_TIMESTAMP,
                  completed_at = CASE WHEN VALUES(status) = 'completed' THEN CURRENT_TIMESTAMP ELSE completed_at END,
                  attempts_count = GREATEST(attempts_count, VALUES(attempts_count))
                """
            ),
            {
                "user_id": user_id,
                "lesson_id": lesson_id,
                "status": payload.status,
                "progress_pct": payload.progress_pct,
                "attempts_count": payload.attempts_count,
            },
        )

    return get_lesson_progress(lesson_id=lesson_id, current_user=current_user, db=db)


@router.get("/lessons/{lesson_id}", response_model=ProgressOut)
def get_lesson_progress(
    lesson_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProgressOut:
    user_id = current_user["id"]
    row = db.execute(
        text(
            """
            SELECT user_id, lesson_id, status, progress_pct, attempts_count,
                   first_opened_at, last_seen_at, completed_at
            FROM lesson_progress
            WHERE user_id = :user_id AND lesson_id = :lesson_id
            """
        ),
        {"user_id": user_id, "lesson_id": lesson_id},
    ).mappings().first()

    if row is None:
        raise HTTPException(status_code=404, detail="Progress record not found")

    payload = dict(row)
    for field in ("first_opened_at", "last_seen_at", "completed_at"):
        if payload.get(field) is not None:
            payload[field] = payload[field].isoformat()
    payload["progress_pct"] = float(payload["progress_pct"])
    payload["attempts_count"] = int(payload["attempts_count"])
    return ProgressOut(**payload)
