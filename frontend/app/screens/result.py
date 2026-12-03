from kivy.app import App
from kivy.graphics import Color, Line
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget

from app import theme as T
from app.quiz_flow import start_quiz
from app.screens.base import AppScreen
from app.util import fmt_time
from app.widgets.badges import Pill, StatTile
from app.widgets.buttons import AppButton
from app.widgets.chips import ChipGroup
from app.widgets.common import Card, Text, VBox, mid, scroll_page

GREEN = T.hx("#059669")


class Ring(FloatLayout):
    def __init__(self, pct, correct, total, **kw):
        super().__init__(size_hint=(None, None), size=(dp(150), dp(150)), **kw)
        self.pct = pct
        with self.canvas.before:
            Color(*T.TRACK)
            self._track = Line(width=dp(9))
            Color(*T.PRIMARY)
            self._arc = Line(width=dp(9), cap="round")
        self.add_widget(Text(fit=False, markup=True, halign="center", valign="middle",
                             text=f"[size=36sp][b]{correct}/{total}[/b][/size]\n[size=15sp]{pct}% rate[/size]"))
        self.bind(pos=self._draw, size=self._draw)
        self._draw()

    def _draw(self, *_):
        cx, cy = self.center
        r = min(self.size) / 2 - dp(8)
        self._track.circle = (cx, cy, r, 0, 360)
        self._arc.circle = (cx, cy, r, 0, max(0.5, 3.6 * self.pct))


def answer_box(label, text, bg, label_color):
    box = Card(auto=True, bg=bg, border=T.CLEAR, radius=dp(10), padding=[dp(14), dp(10)], spacing=dp(2))
    box.add_widget(Text(text=label, font_size=sp(13), bold=True, color=label_color))
    box.add_widget(Text(text=text, font_size=sp(18), bold=True))
    return box


class ResultScreen(AppScreen):
    nav_active = "history"

    def build(self):
        self.data, self.cfg, self.filter = None, None, "all"
        self.page = VBox(spacing=dp(16), padding=[0, dp(20), 0, dp(20)])
        self.body.add_widget(scroll_page(self.page))

    def load(self, data, cfg=None):
        self.data, self.cfg, self.filter = data, cfg, "all"

    def refresh(self):
        self.render()

    def retake(self, *_):
        if self.cfg:
            start_quiz(self.cfg)
        else:
            App.get_running_app().go("home")

    def render(self):
        d, p = self.data, self.page
        p.clear_widgets()
        if not d:
            p.add_widget(Text(text="No result to show yet. Finish a quiz first.", color=T.MUTED))
            return
        pct = d["percentage"]
        p.add_widget(Text(text=f"{d['category_name']}  |  {d['difficulty'].title()}".upper(),
                          font_size=sp(14), bold=True, color=T.PRIMARY))
        hero = Card(auto=True, padding=dp(24), spacing=dp(16))
        top = BoxLayout(size_hint_y=None, height=dp(170), spacing=dp(24))
        top.add_widget(mid(Ring(pct, d["correct"], d["total"])))
        col = VBox(spacing=dp(8))
        headline = ("Outstanding!" if pct >= 90 else "Brilliant Performance!" if pct >= 70
                    else "Good Effort!" if pct >= 50 else "Keep Practicing!")
        col.add_widget(Text(text=headline, font_size=sp(36), bold=True))
        col.add_widget(Text(color=T.MUTED, text=f"You answered {d['correct']} of {d['total']} questions "
                                                f"correctly in {fmt_time(d['duration_sec'])}."))
        btns = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(10))
        btns.add_widget(AppButton(text="Retake Quiz", size_hint_x=None, width=dp(160), on_release=self.retake))
        btns.add_widget(AppButton(text="Try Another Category", kind="secondary", size_hint_x=None,
                                  width=dp(240), on_release=lambda *_: App.get_running_app().go("home")))
        btns.add_widget(Widget())
        col.add_widget(btns)
        top.add_widget(mid(col))
        hero.add_widget(top)
        tiles = BoxLayout(size_hint_y=None, height=dp(80), spacing=dp(14))
        tiles.add_widget(StatTile("XP Earned", f"+{d['xp_earned']}", T.PRIMARY))
        tiles.add_widget(StatTile("Accuracy", f"{pct}%", T.CYAN_DARK))
        tiles.add_widget(StatTile("Duration", fmt_time(d["duration_sec"]), T.PURPLE))
        tiles.add_widget(StatTile("Streak", f"{d['streak']} Days", T.PRIMARY))
        hero.add_widget(tiles)
        p.add_widget(hero)

        p.add_widget(Text(text="Question Breakdown & Solutions", font_size=sp(28), bold=True))
        bad = d["total"] - d["correct"]
        p.add_widget(ChipGroup([(f"All Questions ({d['total']})", "all"), (f"Correct ({d['correct']})", "ok"),
                                (f"Incorrect ({bad})", "bad")], self.filter, on_change=self.set_filter))
        self.review_box = VBox(spacing=dp(14))
        p.add_widget(self.review_box)
        self.fill_reviews()

    def set_filter(self, value):
        self.filter = value
        self.fill_reviews()

    def fill_reviews(self):
        self.review_box.clear_widgets()
        for i, r in enumerate(self.data["review"], 1):
            if self.filter == "all" or (self.filter == "ok") == r["is_correct"]:
                self.review_box.add_widget(self.review_card(i, r))

    def review_card(self, i, r):
        ok = r["is_correct"]
        card = Card(auto=True, padding=dp(18), spacing=dp(10))
        head = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(8))
        head.add_widget(Pill(f"Q{i:02d}", bg=T.WASH, fg=T.PRIMARY))
        head.add_widget(Pill(r["difficulty"].title(), bg=T.SURFACE_LOW, fg=T.MUTED))
        head.add_widget(Widget())
        head.add_widget(Pill("Correct" if ok else "Incorrect", bg=T.SUCCESS_BG if ok else T.ERROR_BG,
                             fg=GREEN if ok else T.ERROR))
        card.add_widget(head)
        card.add_widget(Text(text=r["text"], font_size=sp(21), bold=True))
        sel = r["selected_index"]
        yours = r["options"][sel] if sel is not None else "No answer"
        card.add_widget(answer_box("YOUR ANSWER", yours, T.SUCCESS_BG if ok else T.ERROR_BG, GREEN if ok else T.ERROR))
        card.add_widget(answer_box("CORRECT ANSWER", r["options"][r["correct_index"]], T.SURFACE, T.PRIMARY))
        if r["explanation"]:
            card.add_widget(Text(text=f"Insight: {r['explanation']}", color=T.MUTED, font_size=sp(16)))
        return card