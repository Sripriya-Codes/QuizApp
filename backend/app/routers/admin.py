from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin
from app.models import Attempt, AttemptAnswer, Category, Question
from app.schemas_quiz import CategoryIn, CategoryOut, QuestionAdminOut, QuestionIn

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


def clean_options(options: list[str]) -> list[str]:
    cleaned = [o.strip() for o in options]
    if any(not o for o in cleaned):
        raise HTTPException(400, "All four options are required")
    return cleaned


@router.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(data: CategoryIn, db: Session = Depends(get_db)):
    if db.scalar(select(Category).where(Category.name == data.name.strip())):
        raise HTTPException(409, "Category name already exists")
    cat = Category(name=data.name.strip(), description=data.description, group_tag=data.group_tag)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return CategoryOut(id=cat.id, name=cat.name, description=cat.description,
                       group_tag=cat.group_tag, question_count=0, counts={})


@router.put("/categories/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryIn, db: Session = Depends(get_db)):
    cat = db.get(Category, category_id)
    if not cat:
        raise HTTPException(404, "Category not found")
    cat.name, cat.description, cat.group_tag = data.name.strip(), data.description, data.group_tag
    db.commit()
    return CategoryOut(id=cat.id, name=cat.name, description=cat.description, group_tag=cat.group_tag,
                       question_count=len(cat.questions), counts={})


@router.delete("/categories/{category_id}", status_code=204)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    cat = db.get(Category, category_id)
    if not cat:
        raise HTTPException(404, "Category not found")
    ids = [q.id for q in cat.questions]
    if ids:
        db.execute(delete(AttemptAnswer).where(AttemptAnswer.question_id.in_(ids)))
    db.execute(update(Attempt).where(Attempt.category_id == category_id).values(category_id=None))
    db.delete(cat)
    db.commit()


@router.get("/questions", response_model=list[QuestionAdminOut])
def list_questions(category_id: int | None = None, db: Session = Depends(get_db)):
    stmt = select(Question).order_by(Question.id)
    if category_id:
        stmt = stmt.where(Question.category_id == category_id)
    return db.scalars(stmt).all()


@router.post("/questions", response_model=QuestionAdminOut, status_code=201)
def create_question(data: QuestionIn, db: Session = Depends(get_db)):
    if not db.get(Category, data.category_id):
        raise HTTPException(404, "Category not found")
    q = Question(**{**data.model_dump(), "options": clean_options(data.options)})
    db.add(q)
    db.commit()
    db.refresh(q)
    return q


@router.put("/questions/{question_id}", response_model=QuestionAdminOut)
def update_question(question_id: int, data: QuestionIn, db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(404, "Question not found")
    if not db.get(Category, data.category_id):
        raise HTTPException(404, "Category not found")
    for key, value in {**data.model_dump(), "options": clean_options(data.options)}.items():
        setattr(q, key, value)
    db.commit()
    db.refresh(q)
    return q


@router.delete("/questions/{question_id}", status_code=204)
def delete_question(question_id: int, db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(404, "Question not found")
    db.execute(delete(AttemptAnswer).where(AttemptAnswer.question_id == question_id))
    db.delete(q)
    db.commit()