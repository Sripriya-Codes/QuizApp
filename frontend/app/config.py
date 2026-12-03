import os

# change the default to your Render URL before building the exe
API_URL = os.getenv("QUIZAPP_API_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 70
APP_NAME = "QuizApp"
COPYRIGHT = "© 2026 QuizApp. All rights reserved. Designed and developed by D. Sripriya."