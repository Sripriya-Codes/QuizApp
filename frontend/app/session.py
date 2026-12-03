import json
from pathlib import Path

FILE = Path.home() / ".quizapp_session.json"
token = None
user = {}


def save(new_token, new_user):
    global token, user
    token, user = new_token, new_user
    FILE.write_text(json.dumps({"token": token, "user": user}))


def load():
    global token, user
    try:
        data = json.loads(FILE.read_text())
        token, user = data["token"], data["user"]
    except (OSError, ValueError, KeyError):
        token, user = None, {}


def clear():
    global token, user
    token, user = None, {}
    try:
        FILE.unlink()
    except OSError:
        pass