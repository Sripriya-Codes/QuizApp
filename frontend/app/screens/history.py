from kivy.app import App
from kivy.metrics import dp, sp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout

from app import api_client as api, theme as T
from app.screens.base import AppScreen
from app.util import fmt_time
from app.widgets.badges import Pill, StatTile
from app.widgets.common import Card, Text, VBox, mid, scroll_page


class HistoryRow(ButtonBehavior, Card):
    def __init__(self, a, on_open, **kw):
        super().__init__(orientation="horizontal", size_hint_y=None, height=dp(76),
                         padding=[dp(18), dp(8)], spacing=dp(12), **kw)
        left = BoxLayout(orientation="vertical")
        left.add_widget(Text(fit=False, text=a["category_name"], bold=True, font_size=sp(20)))
        left.add_widget(Text(fit=False, color=T.MUTED, font_size=sp(14),
                             text=f"{a['created_at'][:10]}  |  {a['difficulty'].title()}  |  {fmt_time(a['duration_sec'])}"))
        self.add_widget(left)
        pct = a["percentage"]
        bg, fg = ((T.SUCCESS_BG, T.hx("#059669")) if pct >= 70 else (T.WASH, T.PRIMARY) if pct >= 50
                  else (T.ERROR_BG, T.ERROR))
        self.add_widget(mid(Pill(f"{a['correct']}/{a['total']}", bg=T.SURFACE_LOW, fg=T.MUTED)))
        self.add_widget(mid(Pill(f"{pct}%", bg=bg, fg=fg)))
        self.add_widget(mid(Pill(f"+{a['xp_earned']} XP", bg=T.LAV_BG, fg=T.PURPLE)))
        self.bind(on_release=lambda *_: on_open(a["id"]))


class HistoryScreen(AppScreen):
    nav_active = "history"

    def build(self):
        page = VBox(spacing=dp(16), padding=[0, dp(20), 0, dp(20)])
        page.add_widget(Text(text="PERFORMANCE & RESULTS", font_size=sp(14), bold=True, color=T.PRIMARY))
        page.add_widget(Text(text="Your Quiz History", font_size=sp(34), bold=True))
        row = BoxLayout(size_hint_y=None, height=dp(80), spacing=dp(14))
        self.t_quizzes = StatTile("Quizzes Taken", "0", T.PRIMARY)
        self.t_acc = StatTile("Average Accuracy", "0%", T.CYAN_DARK)
        self.t_best = StatTile("Best Score", "0%", T.PURPLE)
        self.t_xp = StatTile("Total XP", "0", T.PRIMARY)
        for t in (self.t_quizzes, self.t_acc, self.t_best, self.t_xp):
            row.add_widget(t)
        page.add_widget(row)
        page.add_widget(Text(text="Click any attempt to review your answers.", color=T.MUTED))
        self.list = VBox(spacing=dp(10))
        page.add_widget(self.list)
        self.error = Text(color=T.ERROR)
        page.add_widget(self.error)
        self.body.add_widget(scroll_page(page))

    def refresh(self):
        self.error.text = ""
        api.call("GET", "/users/me/stats", on_ok=self.show_stats, on_err=self.fail)
        api.call("GET", "/quiz/history", on_ok=self.show_history, on_err=self.fail)

    def show_stats(self, d):
        self.t_quizzes.value.text = str(d["quizzes"])
        self.t_acc.value.text = f"{d['avg_accuracy']}%"
        self.t_xp.value.text = f"{d['xp']:,}"

    def show_history(self, data):
        self.list.clear_widgets()
        self.t_best.value.text = f"{max((a['percentage'] for a in data), default=0)}%"
        if not data:
            self.list.add_widget(Text(text="No quizzes yet. Start one from the Quiz Hub.", color=T.MUTED))
        for a in data:
            self.list.add_widget(HistoryRow(a, self.open_attempt))

    def open_attempt(self, attempt_id):
        api.call("GET", f"/quiz/attempts/{attempt_id}", on_ok=self.show_attempt, on_err=self.fail)

    def show_attempt(self, data):
        app = App.get_running_app()
        app.sm.get_screen("result").load(data, None)
        app.go("result")

    def fail(self, msg):
        self.error.text = msg