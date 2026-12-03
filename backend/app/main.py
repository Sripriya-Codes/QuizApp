from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.routers import admin, auth, categories, leaderboard, quiz, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    # creates missing tables only, existing data is never touched
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="QuizApp API", lifespan=lifespan)
for r in (auth, users, categories, quiz, leaderboard, admin):
    app.include_router(r.router)


@app.get("/health")
def health():
    return {"status": "ok"}