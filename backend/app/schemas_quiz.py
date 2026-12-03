from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Difficulty = Literal["easy", "medium", "hard"]


class CategoryOut(BaseModel):
    id: int
    name: str
    description: str
    group_tag: str
    question_count: int
    counts: dict[str, int]


class QuestionPublic(BaseModel):
    id: int
    category_id: int
    text: str
    options: list[str]
    difficulty: str

    model_config = {"from_attributes": True}


class StartIn(BaseModel):
    category_id: int | None = None
    difficulty: Literal["easy", "medium", "hard", "mixed"] = "mixed"
    count: int = Field(default=10, ge=1, le=20)


class StartOut(BaseModel):
    category_id: int | None
    difficulty: str
    questions: list[QuestionPublic]


class AnswerIn(BaseModel):
    question_id: int
    selected_index: int | None = Field(default=None, ge=0, le=3)


class SubmitIn(BaseModel):
    category_id: int | None = None
    difficulty: str = "mixed"
    duration_sec: int = Field(default=0, ge=0)
    answers: list[AnswerIn] = Field(min_length=1, max_length=30)


class ReviewItem(BaseModel):
    question_id: int
    text: str
    options: list[str]
    difficulty: str
    selected_index: int | None
    correct_index: int
    is_correct: bool
    explanation: str


class ResultOut(BaseModel):
    attempt_id: int
    category_name: str
    difficulty: str
    total: int
    correct: int
    percentage: int
    xp_earned: int
    duration_sec: int
    streak: int
    total_xp: int
    review: list[ReviewItem]


class AttemptOut(BaseModel):
    id: int
    category_name: str
    difficulty: str
    total: int
    correct: int
    percentage: int
    xp_earned: int
    duration_sec: int
    created_at: datetime


class StatsOut(BaseModel):
    name: str
    email: str
    xp: int
    streak: int
    quizzes: int
    today_quizzes: int
    avg_accuracy: float
    rank: int
    total_users: int


class NameIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)


class LeaderRow(BaseModel):
    rank: int
    user_id: int
    name: str
    xp: int
    quizzes: int
    accuracy: float
    streak: int


class LeaderboardOut(BaseModel):
    period: str
    total_players: int
    top: list[LeaderRow]
    me: LeaderRow | None


class CategoryIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = ""
    group_tag: str = Field(default="General", max_length=50)


class QuestionIn(BaseModel):
    category_id: int
    text: str = Field(min_length=5)
    options: list[str] = Field(min_length=4, max_length=4)
    correct_index: int = Field(ge=0, le=3)
    difficulty: Difficulty = "easy"
    explanation: str = ""


class QuestionAdminOut(QuestionIn):
    id: int

    model_config = {"from_attributes": True}