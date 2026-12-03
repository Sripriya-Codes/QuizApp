import random

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Attempt, AttemptAnswer, Category, Question, User
from app.schemas_quiz import AttemptOut, ResultOut, ReviewItem, StartIn, StartOut, SubmitIn
from app.services.quiz_engine import pick_questions, update_streak
from app.services.scoring import score_answers

router = APIRouter(prefix="/quiz", tags=["quiz"])


def review_item(q: Question, selected: int | None, ok: bool) -> ReviewItem:
    return ReviewItem(question_id=q.id, text=q.text, options=q.options, difficulty=q.difficulty,
                      selected_index=selected, correct_index=q.correct_index, is_correct=ok,
                      explanation=q.explanation)


def category_name(db: Session, category_id: int | None) -> str:
    cat = db.get(Category, category_id) if category_id else None
    return cat.name if cat else "Mixed Quick Play"


@router.post("/start", response_model=StartOut)
def start(data: StartIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if data.category_id and not db.get(Category, data.category_id):
        raise HTTPException(404, "Category not found")
    questions = pick_questions(db, data.category_id, data.difficulty, data.count)
    if not questions:
        raise HTTPException(404, "No questions available yet")
    return StartOut(category_id=data.category_id, difficulty=data.difficulty, questions=questions)


@router.get("/lifeline/{question_id}")
def lifeline(question_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(404, "Question not found")
    wrong = [i for i in range(len(q.options)) if i != q.correct_index]
    return {"remove": random.sample(wrong, 2)}


@router.post("/submit", response_model=ResultOut)
def submit(data: SubmitIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if data.category_id and not db.get(Category, data.category_id):
        raise HTTPException(400, "Category not found")
    ids = [a.question_id for a in data.answers]
    if len(set(ids)) != len(ids):
        raise HTTPException(400, "Duplicate questions in submission")
    questions = {q.id: q for q in db.scalars(select(Question).where(Question.id.in_(ids)))}
    if len(questions) != len(ids):
        raise HTTPException(400, "Unknown question in submission")

    r = score_answers(questions, data.answers)
    attempt = Attempt(user_id=user.id, category_id=data.category_id, difficulty=data.difficulty,
                      total=r["total"], correct=r["correct"], percentage=r["percentage"],
                      xp_earned=r["xp"], duration_sec=data.duration_sec)
    for q, selected, ok in r["graded"]:
        attempt.answers.append(AttemptAnswer(question_id=q.id, selected_index=selected, is_correct=ok))
    user.xp += r["xp"]
    update_streak(user)
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    db.refresh(user)
    return ResultOut(attempt_id=attempt.id, category_name=category_name(db, data.category_id),
                     difficulty=data.difficulty, total=r["total"], correct=r["correct"],
                     percentage=r["percentage"], xp_earned=r["xp"], duration_sec=data.duration_sec,
                     streak=user.streak, total_xp=user.xp,
                     review=[review_item(q, s, ok) for q, s, ok in r["graded"]])


@router.get("/history", response_model=list[AttemptOut])
def history(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    attempts = db.scalars(
        select(Attempt).where(Attempt.user_id == user.id).order_by(Attempt.created_at.desc()).limit(50)
    ).all()
    return [AttemptOut(id=a.id, category_name=category_name(db, a.category_id), difficulty=a.difficulty,
                       total=a.total, correct=a.correct, percentage=a.percentage, xp_earned=a.xp_earned,
                       duration_sec=a.duration_sec, created_at=a.created_at) for a in attempts]


@router.get("/attempts/{attempt_id}", response_model=ResultOut)
def attempt_detail(attempt_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    a = db.get(Attempt, attempt_id)
    if not a or a.user_id != user.id:
        raise HTTPException(404, "Attempt not found")
    review = []
    for ans in a.answers:
        q = db.get(Question, ans.question_id)
        if q:
            review.append(review_item(q, ans.selected_index, ans.is_correct))
    return ResultOut(attempt_id=a.id, category_name=category_name(db, a.category_id), difficulty=a.difficulty,
                     total=a.total, correct=a.correct, percentage=a.percentage, xp_earned=a.xp_earned,
                     duration_sec=a.duration_sec, streak=user.streak, total_xp=user.xp, review=review)