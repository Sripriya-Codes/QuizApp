import subprocess
import sys

from kivy.config import Config

Config.set("graphics", "width", "1280")
Config.set("graphics", "height", "800")
Config.set("kivy", "exit_on_escape", "0")
Config.set("input", "mouse", "mouse,disable_multitouch")

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import NoTransition, ScreenManager

from app import session, theme as T
from app.screens.admin import AdminScreen
from app.screens.history import HistoryScreen
from app.screens.home import HomeScreen
from app.screens.leaderboard import LeaderboardScreen
from app.screens.login import LoginScreen
from app.screens.profile import ProfileScreen
from app.screens.quiz import QuizScreen
from app.screens.register import RegisterScreen
from app.screens.result import ResultScreen

SCREENS = {
    "login": LoginScreen,
    "register": RegisterScreen,
    "home": HomeScreen,
    "quiz": QuizScreen,
    "result": ResultScreen,
    "history": HistoryScreen,
    "leaderboard": LeaderboardScreen,
    "profile": ProfileScreen,
    "admin": AdminScreen,
}


class QuizApp(App):
    title = "QuizApp"

    def build(self):
        Window.clearcolor = T.CANVAS
        Window.minimum_width, Window.minimum_height = 1020, 640
        session.load()
        self.sm = ScreenManager(transition=NoTransition())
        for name, cls in SCREENS.items():
            self.sm.add_widget(cls(name=name))
        self.sm.current = "home" if session.token else "login"
        return self.sm

    def go(self, name):
        if self.sm.has_screen(name):
            self.sm.current = name

    def force_logout(self):
        session.clear()
        self.sm.current = "login"

    def restart(self):
        # relaunches the app so the saved theme is applied everywhere
        cmd = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable] + sys.argv
        subprocess.Popen(cmd)
        self.stop()


if __name__ == "__main__":
    QuizApp().run()