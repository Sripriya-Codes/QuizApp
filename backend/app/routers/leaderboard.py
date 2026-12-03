from datetime import datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Attempt, User
from app.schemas_quiz import LeaderboardOut, LeaderRow

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("", response_model=LeaderboardOut)
def leaderboard(period: Literal["today", "week", "all"] = "week",
                db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    now = datetime.utcnow()
    join_cond = Attempt.user_id == User.id
    if period == "today":
        join_cond = and_(join_cond, Attempt.created_at >= now.replace(hour=0, minute=0, second=0, microsecond=0))
    elif period == "week":
        join_cond = and_(join_cond, Attempt.created_at >= now - timedelta(days=7))

    xp_col = func.coalesce(func.sum(Attempt.xp_earned), 0)
    rows = db.execute(
        select(User.id, User.name, User.streak, xp_col.label("xp"),
               func.count(Attempt.id).label("quizzes"),
               func.coalesce(func.avg(Attempt.percentage), 0).label("acc"))
        .outerjoin(Attempt, join_cond)
        .group_by(User.id)
        .having(func.count(Attempt.id) > 0)
        .order_by(xp_col.desc(), User.name)
    ).all()

    entries = [LeaderRow(rank=i + 1, user_id=r.id, name=r.name, xp=int(r.xp), quizzes=r.quizzes,
                         accuracy=round(float(r.acc), 1), streak=r.streak) for i, r in enumerate(rows)]
    me = next((e for e in entries if e.user_id == user.id), None)
    return LeaderboardOut(period=period, total_players=len(entries), top=entries[:50], me=me)