from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    app: str
    env: str


class CourseOut(BaseModel):
    id: str
    slug: str
    title: str
    description: str | None = None
    grade_level: str | None = None
    version_label: str


class ModuleOut(BaseModel):
    id: str
    course_id: str
    position: int
    title: str


class LessonOut(BaseModel):
    id: str
    module_id: str
    position: int
    title: str
    objective_code: str
    est_minutes: int | None = None
    assets: list[dict[str, Any]] = Field(default_factory=list)


class GroundedQaRequest(BaseModel):
    lesson_id: str
    question: str


class GroundedQaResponse(BaseModel):
    lesson_id: str
    question: str
    answer: str | None = None
    matched: bool
    source: str


class QuizQuestionOut(BaseModel):
    id: str
    lesson_id: str
    objective_code: str
    question_type: str
    difficulty: str
    prompt: str
    options: list[str] | None = None
    points: float


class QuizAnswerIn(BaseModel):
    question_id: str
    answer: Any


class QuizScoreRequest(BaseModel):
    lesson_id: str
    answers: list[QuizAnswerIn]


class QuizScoreItem(BaseModel):
    question_id: str
    is_correct: bool
    points_awarded: float
    feedback: str | None = None


class QuizScoreResponse(BaseModel):
    attempt_id: str
    score: float
    max_score: float
    accuracy_pct: float
    details: list[QuizScoreItem]


class ProgressUpsertRequest(BaseModel):
    status: Literal["not_started", "in_progress", "completed"]
    progress_pct: float = Field(ge=0, le=100)
    attempts_count: int = Field(default=0, ge=0)


class ProgressOut(BaseModel):
    user_id: str
    lesson_id: str
    status: str
    progress_pct: float
    attempts_count: int
    first_opened_at: str | None = None
    last_seen_at: str | None = None
    completed_at: str | None = None


class FeatureGateResponse(BaseModel):
    user_id: str
    feature_code: str
    allowed: bool
    reason: str
    daily_limit: int | None = None
    used_today: int = 0
    remaining_today: int | None = None


class FeatureConsumeRequest(BaseModel):
    consume_count: int = Field(default=1, ge=1, le=100)


class SignupRequest(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=120)


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=320)
    password: str = Field(min_length=8, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=20, max_length=500)


class TokenPairResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in_seconds: int


class UserProfileResponse(BaseModel):
    id: str
    email: str
    full_name: str | None = None
    status: str
