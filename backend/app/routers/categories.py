from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Category, Question, User
from app.schemas_quiz import CategoryOut

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = db.execute(
        select(Question.category_id, Question.difficulty, func.count())
        .group_by(Question.category_id, Question.difficulty)
    ).all()
    by_cat: dict[int, dict[str, int]] = {}
    for cid, diff, n in rows:
        by_cat.setdefault(cid, {})[diff] = n
    out = []
    for c in db.scalars(select(Category).order_by(Category.name)):
        counts = by_cat.get(c.id, {})
        out.append(CategoryOut(id=c.id, name=c.name, description=c.description,
                               group_tag=c.group_tag, question_count=sum(counts.values()), counts=counts))
    return out