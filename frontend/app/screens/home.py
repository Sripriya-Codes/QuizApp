from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget

from app import api_client as api, session, theme as T
from app.quiz_flow import start_quiz
from app.screens.base import AppScreen
from app.widgets.badges import Pill, StatTile
from app.widgets.buttons import AppButton
from app.widgets.chips import ChipGroup
from app.widgets.common import Card, Text, VBox, scroll_page
from app.widgets.inputs import AppInput
from app.widgets.progress_bar import GradientBar
from app.widgets.start_dialog import StartDialog

XP = {"easy": 10, "medium": 20, "hard": 30}
GRADS = {
    "Science & Tech": (T.PRIMARY, T.CYAN),
    "History & Culture": (T.LAVENDER, T.PRIMARY),
    "Logic & Math": (T.CYAN_DARK, T.PRIMARY),
    "Art & Design": (T.LAVENDER, T.CYAN),
    "Pop Culture": (T.PRIMARY, T.LAVENDER),
    "default": (T.PRIMARY, T.CYAN),
}
FILTERS = [("All Quizzes", "all"), ("Science & Tech", "Science & Tech"), ("History & Culture", "History & Culture"),
           ("Logic & Math", "Logic & Math"), ("Art & Design", "Art & Design"), ("Pop Culture", "Pop Culture")]


class Tile(FloatLayout):
    def __init__(self, tag, initial, **kw):
        super().__init__(size_hint_y=None, height=dp(100), **kw)
        c1, c2 = GRADS.get(tag, GRADS["default"])
        with self.canvas.before:
            Color(1, 1, 1, 1)
            self._r = RoundedRectangle(texture=T.gradient(c1, c2), radius=[dp(10)])
        self.bind(pos=self._draw, size=self._draw)
        self.add_widget(Label(text=initial, font_name=T.FONT, bold=True, font_size=sp(72),
                              color=(1, 1, 1, 0.28), size_hint=(None, None), size=(dp(80), dp(90)),
                              pos_hint={"right": 0.98, "center_y": 0.5}))
        self.add_widget(Pill(tag, bg=(0.12, 0.1, 0.29, 0.6), fg=T.WHITE, pos_hint={"x": 0.03, "top": 0.88}))

    def _draw(self, *_):
        self._r.pos, self._r.size = self.pos, self.size


def category_card(cat, on_start):
    card = Card(padding=dp(14), spacing=dp(8))
    card.add_widget(Tile(cat["group_tag"], cat["name"][:1]))
    card.add_widget(Text(text=cat["name"], font_size=sp(22), bold=True, max_lines=2))
    card.add_widget(Text(text=cat["description"] or "No description yet.", font_size=sp(16),
                         color=T.MUTED, max_lines=3))
    counts, n = cat["counts"], cat["question_count"]
    levels = [k for k in XP if counts.get(k)]
    level = "All Levels" if len(levels) > 1 else (levels[0].title() if levels else "No questions")
    minutes = max(1, round(n * 45 / 60))
    card.add_widget(Text(text=f"{n} Questions  |  {minutes} min  |  {level}", font_size=sp(14), color=T.MUTED))
    card.add_widget(Widget())
    xp = sum(XP[k] * counts.get(k, 0) for k in XP) + (50 if n else 0)
    bottom = BoxLayout(size_hint_y=None, height=dp(44))
    bottom.add_widget(Text(fit=False, text=f"Up to +{xp} XP", bold=True, color=T.PRIMARY, font_size=sp(16)))
    btn = AppButton(text="Start Quiz", size_hint_x=None, width=dp(140), height=dp(42),
                    on_release=lambda *_: on_start(cat))
    btn.disabled = n == 0
    bottom.add_widget(btn)
    card.add_widget(bottom)
    return card


def league_row(rank, name, xp, me=False):
    row = BoxLayout(size_hint_y=None, height=dp(30))
    row.add_widget(Text(fit=False, text=f"#{rank}  {name}", bold=me, font_size=sp(16),
                        color=T.PRIMARY if me else T.NEUTRAL))
    row.add_widget(Text(fit=False, text=f"{xp:,} XP", halign="right", size_hint_x=None, width=dp(100),
                        color=T.MUTED, font_size=sp(15)))
    return row


class HomeScreen(AppScreen):
    nav_active = "home"

    def build(self):
        self.categories, self.group = [], "all"
        page = VBox(spacing=dp(18), padding=[0, dp(20), 0, dp(20)])

        hero = Card(auto=True, padding=dp(26), spacing=dp(10))
        hero.add_widget(Text(text="QUIZAPP ARENA   SESSION ACTIVE", font_size=sp(14), bold=True, color=T.PRIMARY))
        self.heading = Text(font_size=sp(34), bold=True)
        hero.add_widget(self.heading)
        hero.add_widget(Text(color=T.MUTED, text="Explore curated disciplines, sharpen your cognitive reflex, "
                                                 "and keep your pulse alive in global ranked tiers."))
        row = BoxLayout(size_hint_y=None, height=dp(80), spacing=dp(14))
        self.streak = StatTile("Streak", "0 Days", T.CYAN_DARK)
        self.accuracy = StatTile("Accuracy", "0%", T.PRIMARY)
        self.goal = StatTile("Daily Goal", "0 / 5 done", T.PURPLE)
        for tile in (self.streak, self.accuracy, self.goal):
            row.add_widget(tile)
        hero.add_widget(row)
        self.progress = GradientBar()
        hero.add_widget(self.progress)
        page.add_widget(hero)

        self.search = AppInput(hint_text="Search topics, subjects, cognitive skills...")
        self.search.input.bind(text=lambda *_: self.render_cards())
        page.add_widget(self.search)
        page.add_widget(ChipGroup(FILTERS, "all", on_change=self.set_group))

        content = BoxLayout(size_hint_y=None, spacing=dp(18))
        self.grid = GridLayout(cols=2, size_hint_y=None, spacing=dp(16),
                               row_default_height=dp(360), row_force_default=True)
        self.grid.bind(minimum_height=self.grid.setter("height"))
        side = VBox(size_hint_x=None, width=dp(300), spacing=dp(16))

        quick = Card(auto=True, padding=dp(18), spacing=dp(10))
        quick.add_widget(Text(text="Quick Play", font_size=sp(22), bold=True))
        quick.add_widget(Text(text="5 randomized rapid questions drawn from all categories.",
                              color=T.MUTED, font_size=sp(16)))
        self.quick_btn = AppButton(text="Roll 5 Questions", kind="secondary", on_release=self.quick_play)
        quick.add_widget(self.quick_btn)
        side.add_widget(quick)

        league = Card(auto=True, padding=dp(18), spacing=dp(6))
        league.add_widget(Text(text="LEAGUE STANDINGS", font_size=sp(14), bold=True, color=T.MUTED))
        self.league_box = VBox(spacing=dp(4))
        league.add_widget(self.league_box)
        side.add_widget(league)

        def fit(*_):
            content.height = max(self.grid.height, side.height)

        self.grid.bind(height=fit)
        side.bind(height=fit)
        content.add_widget(self.grid)
        content.add_widget(side)
        page.add_widget(content)
        self.error = Text(color=T.ERROR)
        page.add_widget(self.error)
        self.body.add_widget(scroll_page(page))

    def refresh(self):
        first = (session.user.get("name") or "there").split(" ")[0]
        self.heading.text = f"Welcome back, {first}! Ready to challenge your intellect today?"
        self.error.text = ""
        self.quick_btn.disabled = False
        self.quick_btn.text = "Roll 5 Questions"
        api.call("GET", "/users/me/stats", on_ok=self.show_stats, on_err=self.fail)
        api.call("GET", "/categories", on_ok=self.show_categories, on_err=self.fail)
        api.call("GET", "/leaderboard", params={"period": "all"}, on_ok=self.show_league, on_err=self.fail)

    def show_stats(self, data):
        session.user.update(xp=data["xp"], streak=data["streak"])
        self.streak.value.text = f"{data['streak']} Days"
        self.accuracy.value.text = f"{data['avg_accuracy']}%"
        self.goal.value.text = f"{min(data['today_quizzes'], 5)} / 5 done"
        self.progress.value = min(data["today_quizzes"], 5) / 5
        self.rebuild_nav()

    def show_categories(self, data):
        self.categories = data
        self.render_cards()

    def show_league(self, data):
        self.league_box.clear_widgets()
        top = data["top"][:3]
        for e in top:
            self.league_box.add_widget(league_row(e["rank"], e["name"], e["xp"], e["user_id"] == session.user.get("id")))
        me = data["me"]
        if me and me["rank"] > 3:
            self.league_box.add_widget(league_row(me["rank"], me["name"] + " (You)", me["xp"], True))
        if not top:
            self.league_box.add_widget(Text(text="Play a quiz to join the board.", color=T.MUTED, font_size=sp(16)))

    def set_group(self, value):
        self.group = value
        self.render_cards()

    def render_cards(self):
        term = self.search.text.strip().lower()
        shown = [c for c in self.categories
                 if (self.group == "all" or c["group_tag"] == self.group)
                 and (not term or term in c["name"].lower() or term in c["description"].lower())]
        self.grid.clear_widgets()
        if not shown:
            self.grid.add_widget(Text(text="No quizzes match your search.", color=T.MUTED))
        for cat in shown:
            self.grid.add_widget(category_card(cat, lambda c: StartDialog(c).open()))

    def quick_play(self, *_):
        self.quick_btn.disabled = True
        self.quick_btn.text = "Loading..."
        cfg = {"category_id": None, "name": "Quick Play", "difficulty": "mixed", "count": 5, "timed": True}
        start_quiz(cfg, on_err=self.fail_quick)

    def fail_quick(self, msg):
        self.error.text = msg
        self.quick_btn.disabled = False
        self.quick_btn.text = "Roll 5 Questions"

    def fail(self, msg):
        self.error.text = msg