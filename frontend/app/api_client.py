import threading

import requests
from kivy.app import App
from kivy.clock import Clock

from app import session
from app.config import API_URL, TIMEOUT


def _message(resp):
    try:
        detail = resp.json().get("detail")
    except ValueError:
        return f"Server error ({resp.status_code})"
    if isinstance(detail, list) and detail:
        field = str(detail[0].get("loc", ["", ""])[-1]).replace("_", " ").capitalize()
        return f"{field}: {detail[0].get('msg', 'invalid value')}"
    return str(detail or f"Error {resp.status_code}")


def call(method, path, json=None, params=None, on_ok=None, on_err=None, auth=True):
    # runs the request in a thread and returns to the UI thread through callbacks
    def worker():
        headers = {"Authorization": f"Bearer {session.token}"} if auth and session.token else {}
        try:
            resp = requests.request(method, API_URL + path, json=json, params=params,
                                    headers=headers, timeout=TIMEOUT)
        except requests.RequestException:
            msg = "Cannot reach the server. Check that the backend is running."
            Clock.schedule_once(lambda dt: on_err(msg) if on_err else None)
            return
        if resp.status_code >= 400:
            msg, code = _message(resp), resp.status_code

            def fail(dt):
                if code == 401 and auth:
                    App.get_running_app().force_logout()
                if on_err:
                    on_err(msg)

            Clock.schedule_once(fail)
            return
        data = None if resp.status_code == 204 else resp.json()
        Clock.schedule_once(lambda dt: on_ok(data) if on_ok else None)

    threading.Thread(target=worker, daemon=True).start()