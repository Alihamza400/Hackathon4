from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    normalize_email,
    validate_email,
    verify_password,
)
from app.db.session import db_transaction, get_db
from app.schemas import (
    LoginRequest,
    RefreshRequest,
    SignupRequest,
    TokenPairResponse,
    UserProfileResponse,
)

router = APIRouter()


@router.post("/signup", response_model=TokenPairResponse, status_code=201)
def signup(payload: SignupRequest, db: Session = Depends(get_db)) -> TokenPairResponse:
    email = normalize_email(payload.email)
    if not validate_email(email):
        raise HTTPException(status_code=400, detail="Invalid email format")

    existing = db.execute(
        text("SELECT id FROM users WHERE email = :email LIMIT 1"),
        {"email": email},
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user_id = str(uuid.uuid4())
    password_hash = hash_password(payload.password)

    plan_row = db.execute(
        text("SELECT id FROM plans WHERE code = :code AND is_active = 1 LIMIT 1"),
        {"code": settings.default_plan_code},
    ).first()
    if plan_row is None:
        raise HTTPException(status_code=500, detail="Default plan is not configured")
    plan_id = int(plan_row[0])

    token_pair = _issue_tokens(user_id=user_id, email=email)

    with db_transaction(db):
        db.execute(
            text(
                """
                INSERT INTO users (id, email, password_hash, full_name, status)
                VALUES (:id, :email, :password_hash, :full_name, 'active')
                """
            ),
            {
                "id": user_id,
                "email": email,
                "password_hash": password_hash,
                "full_name": payload.full_name,
            },
        )
        db.execute(
            text(
                """
                INSERT INTO user_plan (user_id, plan_id, source)
                VALUES (:user_id, :plan_id, 'signup_default')
                ON DUPLICATE KEY UPDATE plan_id = VALUES(plan_id), source = VALUES(source)
                """
            ),
            {"user_id": user_id, "plan_id": plan_id},
        )
        _store_refresh_token(
            db=db,
            user_id=user_id,
            raw_refresh_token=token_pair["refresh_token"],
        )

    return TokenPairResponse(**token_pair)


@router.post("/login", response_model=TokenPairResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenPairResponse:
    email = normalize_email(payload.email)
    row = db.execute(
        text(
            """
            SELECT id, email, password_hash, status
            FROM users
            WHERE email = :email
            LIMIT 1
            """
        ),
        {"email": email},
    ).mappings().first()
    if row is None or not verify_password(payload.password, row["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if row["status"] != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is not active")

    token_pair = _issue_tokens(user_id=row["id"], email=row["email"])

    with db_transaction(db):
        db.execute(
            text("UPDATE users SET last_login_at = CURRENT_TIMESTAMP WHERE id = :user_id"),
            {"user_id": row["id"]},
        )
        _store_refresh_token(
            db=db,
            user_id=row["id"],
            raw_refresh_token=token_pair["refresh_token"],
        )
    return TokenPairResponse(**token_pair)


@router.post("/refresh", response_model=TokenPairResponse)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenPairResponse:
    token_hash = hash_refresh_token(payload.refresh_token)
    row = db.execute(
        text(
            """
            SELECT rt.user_id, u.email, rt.expires_at, rt.revoked_at
            FROM refresh_tokens rt
            JOIN users u ON u.id = rt.user_id
            WHERE rt.token_hash = :token_hash
            LIMIT 1
            """
        ),
        {"token_hash": token_hash},
    ).mappings().first()
    if row is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    if row["revoked_at"] is not None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token has been revoked")
    if row["expires_at"] < datetime.now(UTC).replace(tzinfo=None):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token has expired")

    token_pair = _issue_tokens(user_id=row["user_id"], email=row["email"])

    with db_transaction(db):
        db.execute(
            text(
                "UPDATE refresh_tokens SET revoked_at = CURRENT_TIMESTAMP WHERE token_hash = :token_hash"
            ),
            {"token_hash": token_hash},
        )
        _store_refresh_token(
            db=db,
            user_id=row["user_id"],
            raw_refresh_token=token_pair["refresh_token"],
        )
    return TokenPairResponse(**token_pair)


@router.get("/me", response_model=UserProfileResponse)
def me(current_user: dict = Depends(get_current_user)) -> UserProfileResponse:
    return UserProfileResponse(**current_user)


def _issue_tokens(user_id: str, email: str) -> dict:
    access_token, _ = create_access_token(user_id=user_id, email=email)
    refresh_token = create_refresh_token()
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_in_seconds": settings.access_token_exp_minutes * 60,
    }


def _store_refresh_token(db: Session, user_id: str, raw_refresh_token: str) -> None:
    token_hash = hash_refresh_token(raw_refresh_token)
    expires_at = datetime.now(UTC) + timedelta(days=settings.refresh_token_exp_days)
    db.execute(
        text(
            """
            INSERT INTO refresh_tokens (user_id, token_hash, expires_at)
            VALUES (:user_id, :token_hash, :expires_at)
            """
        ),
        {
            "user_id": user_id,
            "token_hash": token_hash,
            "expires_at": expires_at.replace(tzinfo=None),
        },
    )
