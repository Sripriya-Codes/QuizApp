from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget

from app import api_client as api, session, theme as T
from app.screens.base import AppScreen
from app.widgets.badges import Pill
from app.widgets.chips import ChipGroup
from app.widgets.common import Card, Text, VBox, mid, scroll_page

PERIODS = [("This Week", "week"), ("Today", "today"), ("All Time", "all")]
TITLES = {1: "REIGNING CHAMPION", 2: "SILVER VANGUARD", 3: "BRONZE MASTER"}
WIDTHS = [70, None, 90, 100, 110, 110]
ALIGNS = ["left", "left", "right", "right", "right", "right"]
WHITE_SOFT = (1, 1, 1, 0.75)


def podium_card(e, place):
    first = place == 1
    card = Card(bg=T.WASH if first else T.SURFACE_CARD, border=T.PRIMARY if first else T.BORDER,
                padding=dp(18), spacing=dp(4))
    card.add_widget(Text(text=f"#{place}  {TITLES[place]}", font_size=sp(14), bold=True,
                         color=T.PURPLE if first else T.MUTED))
    if e:
        card.add_widget(Text(text=e["name"], font_size=sp(25), bold=True))
        card.add_widget(Text(text=f"{e['xp']:,} XP", font_size=sp(34), bold=True, color=T.PRIMARY))
        card.add_widget(Text(text=f"{e['accuracy']}% accuracy  |  {e['streak']} day streak  |  {e['quizzes']} quizzes",
                             font_size=sp(15), color=T.MUTED))
    else:
        card.add_widget(Text(text="Open spot", font_size=sp(25), bold=True, color=T.MUTED))
    card.add_widget(Widget())
    return card


def me_bar(me, total):
    bar = Card(orientation="horizontal", bg=T.hx("#2D2A5B"), border=T.CLEAR, size_hint_y=None,
               height=dp(80), padding=dp(16), spacing=dp(14))
    if not me:
        bar.add_widget(Text(fit=False, color=T.WHITE, text="You are not on this board yet. Finish a quiz to enter the rankings."))
        return bar
    bar.add_widget(mid(Pill(f"#{me['rank']}", bg=T.PRIMARY, fg=T.WHITE)))
    info = BoxLayout(orientation="vertical")
    info.add_widget(Text(fit=False, text=f"{me['name']} (You)", bold=True, color=T.WHITE, font_size=sp(21)))
    info.add_widget(Text(fit=False, text=f"Rank {me['rank']} of {total} active players", color=WHITE_SOFT, font_size=sp(15)))
    bar.add_widget(info)
    for val, lab in ((f"{me['xp']:,}", "XP"), (f"{me['accuracy']}%", "ACCURACY"), (str(me["streak"]), "STREAK")):
        box = BoxLayout(orientation="vertical", size_hint_x=None, width=dp(100))
        box.add_widget(Text(fit=False, text=val, bold=True, color=T.WHITE, font_size=sp(22), halign="center"))
        box.add_widget(Text(fit=False, text=lab, color=WHITE_SOFT, font_size=sp(13), halign="center"))
        bar.add_widget(box)
    return bar


def table_row(values, bg, bold=False, color=T.NEUTRAL, size=16):
    row = Card(orientation="horizontal", bg=bg, border=T.CLEAR, radius=dp(8), size_hint_y=None,
               height=dp(50), padding=[dp(14), 0], spacing=dp(6))
    for text, w, align in zip(values, WIDTHS, ALIGNS):
        kw = {"size_hint_x": None, "width": dp(w)} if w else {}
        row.add_widget(Text(fit=False, text=text, bold=bold, color=color, halign=align, font_size=sp(size), **kw))
    return row


class LeaderboardScreen(AppScreen):
    nav_active = "leaderboard"

    def build(self):
        self.period = "week"
        page = VBox(spacing=dp(16), padding=[0, dp(20), 0, dp(20)])
        hero = Card(auto=True, bg=T.PRIMARY, border=T.CLEAR, radius=dp(18), padding=dp(26), spacing=dp(6))
        hero.add_widget(Text(text="LIVE SEASON   QUIZAPP CIRCUIT", font_size=sp(14), bold=True, color=WHITE_SOFT))
        hero.add_widget(Text(text="The QuizApp Leaderboard", font_size=sp(36), bold=True, color=T.WHITE))
        hero.add_widget(Text(color=(1, 1, 1, 0.85), text="Earn XP with every correct answer. Climb the ranks and keep your streak alive."))
        page.add_widget(hero)
        page.add_widget(Text(text="REAL-TIME GLOBAL RANKINGS", font_size=sp(14), bold=True, color=T.MUTED))
        page.add_widget(Text(text="Apex Intellects", font_size=sp(32), bold=True))
        page.add_widget(ChipGroup(PERIODS, "week", on_change=self.set_period))
        self.podium = BoxLayout(size_hint_y=None, height=dp(190), spacing=dp(16))
        page.add_widget(self.podium)
        self.me_holder = VBox()
        page.add_widget(self.me_holder)
        self.table = Card(auto=True, padding=dp(18), spacing=dp(6))
        page.add_widget(self.table)
        self.error = Text(color=T.ERROR)
        page.add_widget(self.error)
        self.body.add_widget(scroll_page(page))

    def set_period(self, value):
        self.period = value
        self.refresh()

    def refresh(self):
        self.error.text = ""
        api.call("GET", "/leaderboard", params={"period": self.period}, on_ok=self.show, on_err=self.fail)

    def show(self, data):
        top = data["top"]
        self.podium.clear_widgets()
        for place in (2, 1, 3):
            self.podium.add_widget(podium_card(top[place - 1] if len(top) >= place else None, place))
        self.me_holder.clear_widgets()
        self.me_holder.add_widget(me_bar(data["me"], data["total_players"]))
        self.table.clear_widgets()
        self.table.add_widget(Text(text=f"Global Competitors  ({data['total_players']} active)", font_size=sp(22), bold=True))
        self.table.add_widget(table_row(["RANK", "PLAYER", "QUIZZES", "STREAK", "ACCURACY", "TOTAL XP"],
                                        T.SURFACE_LOW, True, T.MUTED, 14))
        me_id = session.user.get("id")
        rest = top[3:]
        for e in rest:
            mine = e["user_id"] == me_id
            self.table.add_widget(table_row(
                [str(e["rank"]), e["name"] + ("  (You)" if mine else ""), str(e["quizzes"]),
                 f"{e['streak']} d", f"{e['accuracy']}%", f"{e['xp']:,}"],
                T.WASH if mine else T.SURFACE_CARD, mine, T.PRIMARY if mine else T.NEUTRAL))
        if not rest:
            self.table.add_widget(Text(text="More players will appear here as they take quizzes.", color=T.MUTED))

    def fail(self, msg):
        self.error.text = msg