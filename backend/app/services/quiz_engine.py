import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Question, User


def pick_questions(db: Session, category_id: int | None, difficulty: str, count: int) -> list[Question]:
    stmt = select(Question)
    if category_id:
        stmt = stmt.where(Question.category_id == category_id)
    pool = list(db.scalars(stmt))
    random.shuffle(pool)
    if difficulty != "mixed":
        # stable sort puts the chosen difficulty first, others fill the rest
        pool.sort(key=lambda q: q.difficulty != difficulty)
    chosen = pool[:count]
    random.shuffle(chosen)
    return chosen


def update_streak(user: User) -> None:
    now = datetime.now(timezone.utc)
    last = user.last_played.date() if user.last_played else None
    if last == now.date():
        pass
    elif last == now.date() - timedelta(days=1):
        user.streak += 1
    else:
        user.streak = 1
    user.last_played = now.replace(tzinfo=None)