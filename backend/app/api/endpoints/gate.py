from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import db_transaction, get_db
from app.schemas import FeatureConsumeRequest, FeatureGateResponse

router = APIRouter()


@router.get("/features/{feature_code}", response_model=FeatureGateResponse)
def check_feature_gate(
    feature_code: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FeatureGateResponse:
    user_id = current_user["id"]
    state = _resolve_feature_state(db=db, user_id=user_id, feature_code=feature_code)
    return FeatureGateResponse(**state)


@router.post("/features/{feature_code}/consume", response_model=FeatureGateResponse)
def consume_feature(
    feature_code: str,
    payload: FeatureConsumeRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FeatureGateResponse:
    user_id = current_user["id"]
    state = _resolve_feature_state(db=db, user_id=user_id, feature_code=feature_code)
    if not state["allowed"]:
        return FeatureGateResponse(**state)

    feature_id = state["feature_id"]
    with db_transaction(db):
        db.execute(
            text(
                """
                INSERT INTO user_feature_usage_daily (user_id, feature_id, usage_date, usage_count)
                VALUES (:user_id, :feature_id, CURRENT_DATE, :consume_count)
                ON DUPLICATE KEY UPDATE usage_count = usage_count + VALUES(usage_count)
                """
            ),
            {"user_id": user_id, "feature_id": feature_id, "consume_count": payload.consume_count},
        )

    new_state = _resolve_feature_state(db=db, user_id=user_id, feature_code=feature_code)
    return FeatureGateResponse(**new_state)


def _resolve_feature_state(db: Session, user_id: str, feature_code: str) -> dict:
    row = db.execute(
        text(
            """
            SELECT
              f.id AS feature_id,
              f.code AS feature_code,
              pf.is_enabled,
              pf.daily_limit,
              COALESCE(u.usage_count, 0) AS used_today
            FROM user_plan up
            JOIN features f ON f.code = :feature_code
            JOIN plan_features pf ON pf.plan_id = up.plan_id AND pf.feature_id = f.id
            LEFT JOIN user_feature_usage_daily u
              ON u.user_id = up.user_id AND u.feature_id = f.id AND u.usage_date = CURRENT_DATE
            WHERE up.user_id = :user_id
              AND (up.ends_at IS NULL OR up.ends_at >= CURRENT_TIMESTAMP)
            LIMIT 1
            """
        ),
        {"user_id": user_id, "feature_code": feature_code},
    ).mappings().first()

    if row is None:
        raise HTTPException(status_code=404, detail="User plan or feature mapping not found")

    is_enabled = bool(row["is_enabled"])
    daily_limit = row["daily_limit"]
    used_today = int(row["used_today"])

    if not is_enabled:
        return {
            "user_id": user_id,
            "feature_id": int(row["feature_id"]),
            "feature_code": feature_code,
            "allowed": False,
            "reason": "Feature disabled for current plan",
            "daily_limit": daily_limit,
            "used_today": used_today,
            "remaining_today": 0 if daily_limit is not None else None,
        }

    if daily_limit is not None and used_today >= int(daily_limit):
        return {
            "user_id": user_id,
            "feature_id": int(row["feature_id"]),
            "feature_code": feature_code,
            "allowed": False,
            "reason": "Daily quota exceeded",
            "daily_limit": int(daily_limit),
            "used_today": used_today,
            "remaining_today": 0,
        }

    remaining = None if daily_limit is None else int(daily_limit) - used_today
    return {
        "user_id": user_id,
        "feature_id": int(row["feature_id"]),
        "feature_code": feature_code,
        "allowed": True,
        "reason": "Allowed",
        "daily_limit": None if daily_limit is None else int(daily_limit),
        "used_today": used_today,
        "remaining_today": remaining,
    }
