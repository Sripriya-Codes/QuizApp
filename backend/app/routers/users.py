from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Attempt, User
from app.schemas_quiz import NameIn, StatsOut
from app.schemas import UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    quizzes, avg = db.execute(
        select(func.count(Attempt.id), func.coalesce(func.avg(Attempt.percentage), 0))
        .where(Attempt.user_id == user.id)
    ).one()
    midnight = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today = db.scalar(
        select(func.count(Attempt.id)).where(Attempt.user_id == user.id, Attempt.created_at >= midnight)
    )
    rank = db.scalar(select(func.count(User.id)).where(User.xp > user.xp)) + 1
    total_users = db.scalar(select(func.count(User.id)))
    return StatsOut(name=user.name, email=user.email, xp=user.xp, streak=user.streak, quizzes=quizzes,
                    today_quizzes=today, avg_accuracy=round(float(avg), 1), rank=rank, total_users=total_users)


@router.patch("/me", response_model=UserOut)
def update_name(data: NameIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    user.name = data.name.strip()
    db.commit()
    db.refresh(user)
    return user