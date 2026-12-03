# QuizApp

A quiz application with a Python Kivy desktop client and a FastAPI backend, backed by one shared cloud PostgreSQL database.

## Features
- Register, login, logout and editable user profile
- Multiple categories, four option questions, easy / medium / hard difficulty
- Optional countdown timer, question map, flag for review, skip, 50:50 lifeline
- Automatic server side scoring, percentage, XP and daily streak
- Final results with your answer next to the correct answer and an explanation
- Quiz history, performance stats and a leaderboard (week, today, all time)
- Admin console to add, edit and delete categories and questions
- Light and dark mode

## Tech stack
Python, Kivy, FastAPI, SQLAlchemy, PostgreSQL (Prisma Postgres), JWT, bcrypt, PyInstaller.

## Structure
- backend/app: main.py, config.py, database.py, models.py, schemas.py, security.py, deps.py, routers/, services/
- frontend/main.py and frontend/app: theme, session, api client, widgets/, screens/

## Run locally
1. Create and activate a virtual environment, then install:
   pip install -r backend/requirements.txt
   pip install -r frontend/requirements.txt
2. Backend: copy backend/.env.example to backend/.env and fill in DATABASE_URL, JWT_SECRET and the admin values.
   From the backend folder run:
   python -m app.seed
   python -m app.seed_data
   uvicorn app.main:app --reload
3. Frontend: from the frontend folder run:
   python main.py
   The app connects to the deployed API by default. To use a local backend, set QUIZAPP_API_URL=http://127.0.0.1:8000 first.
 
## Environment variables (backend/.env)
- DATABASE_URL: PostgreSQL connection string
- JWT_SECRET: secret used to sign login tokens
- JWT_EXPIRE_MINUTES: token lifetime
- ADMIN_NAME, ADMIN_EMAIL, ADMIN_PASSWORD: first admin account created by app.seed

## Build the Windows executable
From the frontend folder:
pyinstaller --noconfirm --onedir --windowed --name QuizApp main.py

## Security notes
- The Kivy app never touches the database, it only calls the API
- Database credentials live only in environment variables
- Passwords are hashed with bcrypt, sessions use signed JWT tokens
- Correct answers are never sent to the client during a quiz, scoring happens on the server
- Admin endpoints require an admin account

© 2026 QuizApp. All rights reserved. Designed and developed by D. Sripriya.