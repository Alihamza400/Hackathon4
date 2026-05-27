from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas import GroundedQaRequest, GroundedQaResponse
from app.utils import normalize_text

router = APIRouter()


@router.post("/grounded", response_model=GroundedQaResponse)
def grounded_qa(payload: GroundedQaRequest, db: Session = Depends(get_db)) -> GroundedQaResponse:
    normalized = normalize_text(payload.question)
    exact = db.execute(
        text(
            """
            SELECT answer_text
            FROM grounded_qa_pairs
            WHERE lesson_id = :lesson_id
              AND question_normalized = :normalized
              AND is_active = 1
            LIMIT 1
            """
        ),
        {"lesson_id": payload.lesson_id, "normalized": normalized[:255]},
    ).first()

    if exact:
        return GroundedQaResponse(
            lesson_id=payload.lesson_id,
            question=payload.question,
            answer=exact[0],
            matched=True,
            source="exact-question-match",
        )

    closest = db.execute(
        text(
            """
            SELECT question_text, answer_text
            FROM grounded_qa_pairs
            WHERE lesson_id = :lesson_id
              AND is_active = 1
            ORDER BY LENGTH(question_text) ASC
            LIMIT 1
            """
        ),
        {"lesson_id": payload.lesson_id},
    ).first()

    if closest:
        return GroundedQaResponse(
            lesson_id=payload.lesson_id,
            question=payload.question,
            answer=closest[1],
            matched=False,
            source=f"fallback-nearest-seeded:{closest[0]}",
        )

    return GroundedQaResponse(
        lesson_id=payload.lesson_id,
        question=payload.question,
        answer=None,
        matched=False,
        source="no-seeded-qa-found",
    )

