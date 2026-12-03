from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.modalview import ModalView
from kivy.uix.widget import Widget

from app import theme as T
from app.quiz_flow import start_quiz
from app.widgets.buttons import AppButton
from app.widgets.chips import ChipGroup
from app.widgets.common import Card, Text


def label(text):
    return Text(text=text, font_size=sp(16), bold=True, color=T.MUTED)


class StartDialog(ModalView):
    def __init__(self, category, **kw):
        super().__init__(size_hint=(None, None), size=(dp(470), dp(490)), background="",
                         background_color=T.CLEAR, overlay_color=(0.12, 0.1, 0.29, 0.45), **kw)
        self.cat = category
        card = Card(padding=dp(24), spacing=dp(10))
        card.add_widget(Text(text=category["name"], font_size=sp(26), bold=True))
        card.add_widget(Text(text="Choose how you want to play.", color=T.MUTED))
        card.add_widget(label("Difficulty"))
        self.diff = ChipGroup([("Mixed", "mixed"), ("Easy", "easy"), ("Medium", "medium"), ("Hard", "hard")], "mixed")
        card.add_widget(self.diff)
        card.add_widget(label("Number of questions"))
        self.count = ChipGroup([("5 Questions", 5), ("10 Questions", 10)], 5)
        card.add_widget(self.count)
        card.add_widget(label("Timer"))
        self.timer = ChipGroup([("Timed", "on"), ("Untimed", "off")], "on")
        card.add_widget(self.timer)
        self.error = Text(color=T.ERROR, font_size=sp(16))
        card.add_widget(self.error)
        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(10))
        row.add_widget(Widget())
        row.add_widget(AppButton(text="Cancel", kind="ghost", size_hint_x=None, width=dp(110),
                                 on_release=lambda *_: self.dismiss()))
        self.start_btn = AppButton(text="Start Quiz", size_hint_x=None, width=dp(160), on_release=self.go)
        row.add_widget(self.start_btn)
        card.add_widget(row)
        self.add_widget(card)

    def go(self, *_):
        self.start_btn.disabled = True
        self.start_btn.text = "Loading..."
        self.error.text = ""
        cfg = {"category_id": self.cat["id"], "name": self.cat["name"], "difficulty": self.diff.value,
               "count": self.count.value, "timed": self.timer.value == "on"}
        start_quiz(cfg, on_err=self.fail, on_done=self.dismiss)

    def fail(self, msg):
        self.error.text = msg
        self.start_btn.disabled = False
        self.start_btn.text = "Start Quiz"