import os

# default points to the deployed API, set QUIZAPP_API_URL to use a local backend
API_URL = os.getenv("QUIZAPP_API_URL", "https://quizapp-api-xvud.onrender.com").rstrip("/")
TIMEOUT = 70
APP_NAME = "QuizApp"
COPYRIGHT = "© 2026 QuizApp. All rights reserved. Designed and developed by D. Sripriya."