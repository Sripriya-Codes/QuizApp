from kivy.app import App

from app import api_client as api


def start_quiz(cfg, on_err=None, on_done=None):
    # fetches questions, loads the quiz screen and opens it
    def ok(data):
        app = App.get_running_app()
        app.sm.get_screen("quiz").load(data, cfg)
        app.go("quiz")
        if on_done:
            on_done()

    body = {"category_id": cfg["category_id"], "difficulty": cfg["difficulty"], "count": cfg["count"]}
    api.call("POST", "/quiz/start", json=body, on_ok=ok, on_err=on_err)