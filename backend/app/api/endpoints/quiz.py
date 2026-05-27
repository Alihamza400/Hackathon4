from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.api.deps import get_current_user
from app.db.session import db_transaction, get_db
from app.schemas import (
    QuizQuestionOut,
    QuizScoreItem,
    QuizScoreRequest,
    QuizScoreResponse,
)
from app.utils import evaluate_answer, parse_json_column

router = APIRouter()


@router.get("/lessons/{lesson_id}/questions", response_model=list[QuizQuestionOut])
def list_quiz_questions(
    lesson_id: str,
    limit: int = Query(default=settings.default_quiz_limit, ge=1),
    db: Session = Depends(get_db),
) -> list[QuizQuestionOut]:
    actual_limit = min(limit, settings.max_quiz_limit)
    rows = db.execute(
        text(
            """
            SELECT id, lesson_id, objective_code, question_type, difficulty, prompt, options_json, points
            FROM quiz_questions
            WHERE lesson_id = :lesson_id AND is_active = 1
            ORDER BY difficulty ASC, id ASC
            LIMIT :limit_n
            """
        ),
        {"lesson_id": lesson_id, "limit_n": actual_limit},
    ).mappings()

    results: list[QuizQuestionOut] = []
    for row in rows:
        payload = dict(row)
        payload["options"] = parse_json_column(payload.pop("options_json"))
        payload["points"] = float(payload["points"])
        results.append(QuizQuestionOut(**payload))
    return results


@router.post("/attempts/score", response_model=QuizScoreResponse)
def score_quiz_attempt(
    payload: QuizScoreRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> QuizScoreResponse:
    if not payload.answers:
        raise HTTPException(status_code=400, detail="answers list cannot be empty")

    question_ids = [a.question_id for a in payload.answers]
    placeholders = ", ".join([f":q{i}" for i in range(len(question_ids))])
    params = {"lesson_id": payload.lesson_id}
    for i, qid in enumerate(question_ids):
        params[f"q{i}"] = qid

    rows = db.execute(
        text(
            f"""
            SELECT id, lesson_id, question_type, answer_key_json, points
            FROM quiz_questions
            WHERE lesson_id = :lesson_id
              AND id IN ({placeholders})
              AND is_active = 1
            """
        ),
        params,
    ).mappings()
    question_map = {row["id"]: row for row in rows}

    if len(question_map) == 0:
        raise HTTPException(status_code=404, detail="No quiz questions found for lesson")

    attempt_id = str(uuid.uuid4())
    details: list[QuizScoreItem] = []
    total_score = 0.0
    max_score = 0.0

    for answer in payload.answers:
        q = question_map.get(answer.question_id)
        if q is None:
            continue
        points = float(q["points"])
        max_score += points

        is_correct = evaluate_answer(
            question_type=q["question_type"],
            answer_key=parse_json_column(q["answer_key_json"]),
            submitted=answer.answer,
        )
        awarded = points if is_correct else 0.0
        total_score += awarded
        details.append(
            QuizScoreItem(
                question_id=answer.question_id,
                is_correct=is_correct,
                points_awarded=awarded,
                feedback="Correct" if is_correct else "Review this concept",
            )
        )

    if max_score == 0:
        raise HTTPException(status_code=400, detail="No scorable questions were submitted")

    accuracy_pct = round((total_score / max_score) * 100, 2)

    with db_transaction(db):
        db.execute(
            text(
                """
                INSERT INTO quiz_attempts
                (id, user_id, lesson_id, submitted_at, score, max_score, accuracy_pct, attempt_status)
                VALUES
                (:id, :user_id, :lesson_id, CURRENT_TIMESTAMP, :score, :max_score, :accuracy_pct, 'submitted')
                """
            ),
            {
                "id": attempt_id,
                "user_id": current_user["id"],
                "lesson_id": payload.lesson_id,
                "score": total_score,
                "max_score": max_score,
                "accuracy_pct": accuracy_pct,
            },
        )

        for item in details:
            submitted_answer = next(a.answer for a in payload.answers if a.question_id == item.question_id)
            db.execute(
                text(
                    """
                    INSERT INTO quiz_attempt_answers
                    (attempt_id, question_id, answer_json, is_correct, points_awarded, feedback_text)
                    VALUES
                    (:attempt_id, :question_id, CAST(:answer_json AS JSON), :is_correct, :points_awarded, :feedback_text)
                    """
                ),
                {
                    "attempt_id": attempt_id,
                    "question_id": item.question_id,
                    "answer_json": json.dumps(submitted_answer, ensure_ascii=False),
                    "is_correct": 1 if item.is_correct else 0,
                    "points_awarded": item.points_awarded,
                    "feedback_text": item.feedback,
                },
            )

    return QuizScoreResponse(
        attempt_id=attempt_id,
        score=round(total_score, 2),
        max_score=round(max_score, 2),
        accuracy_pct=accuracy_pct,
        details=details,
    )
