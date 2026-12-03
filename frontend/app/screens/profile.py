from kivy.app import App
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout

from app import api_client as api, session, theme as T
from app.screens.base import AppScreen
from app.util import say
from app.widgets.badges import StatTile
from app.widgets.buttons import AppButton
from app.widgets.common import Card, Text, VBox, mid, scroll_page
from app.widgets.inputs import AppInput
from app.widgets.nav import Avatar


class ProfileScreen(AppScreen):
    nav_active = ""

    def build(self):
        page = VBox(spacing=dp(16), padding=[0, dp(20), 0, dp(20)])
        head = Card(orientation="horizontal", size_hint_y=None, height=dp(120), padding=dp(22), spacing=dp(18))
        self.av_box = BoxLayout(size_hint_x=None, width=dp(76))
        head.add_widget(self.av_box)
        info = BoxLayout(orientation="vertical")
        self.name_lbl = Text(fit=False, font_size=sp(30), bold=True)
        self.mail_lbl = Text(fit=False, color=T.MUTED)
        self.rank_lbl = Text(fit=False, color=T.PRIMARY, bold=True)
        for w in (self.name_lbl, self.mail_lbl, self.rank_lbl):
            info.add_widget(w)
        head.add_widget(info)
        page.add_widget(head)

        row = BoxLayout(size_hint_y=None, height=dp(80), spacing=dp(14))
        self.t_xp = StatTile("Total XP", "0", T.PRIMARY)
        self.t_streak = StatTile("Streak", "0 Days", T.CYAN_DARK)
        self.t_quizzes = StatTile("Quizzes Taken", "0", T.PURPLE)
        self.t_acc = StatTile("Average Accuracy", "0%", T.PRIMARY)
        for t in (self.t_xp, self.t_streak, self.t_quizzes, self.t_acc):
            row.add_widget(t)
        page.add_widget(row)

        edit = Card(auto=True, padding=dp(22), spacing=dp(10))
        edit.add_widget(Text(text="Edit profile", font_size=sp(22), bold=True))
        edit.add_widget(Text(text="Display name", font_size=sp(16), bold=True, color=T.MUTED))
        self.name_in = AppInput(hint_text="Your name")
        edit.add_widget(self.name_in)
        self.msg = Text(font_size=sp(16))
        edit.add_widget(self.msg)
        edit.add_widget(AppButton(text="Save Changes", size_hint_x=None, width=dp(180), on_release=self.save))
        page.add_widget(edit)
        page.add_widget(AppButton(text="Log out", kind="danger", size_hint_x=None, width=dp(160),
                                  on_release=lambda *_: App.get_running_app().force_logout()))
        self.body.add_widget(scroll_page(page))

    def refresh(self):
        self.msg.text = ""
        self.fill_name()
        api.call("GET", "/users/me/stats", on_ok=self.show, on_err=lambda m: say(self.msg, m))

    def fill_name(self):
        name = session.user.get("name", "")
        self.name_lbl.text = name
        self.mail_lbl.text = session.user.get("email", "")
        self.name_in.text = name
        self.av_box.clear_widgets()
        av = Avatar(name)
        av.size, av.font_size = (dp(76), dp(76)), sp(34)
        self.av_box.add_widget(mid(av))

    def show(self, d):
        self.rank_lbl.text = f"Rank #{d['rank']} of {d['total_users']} players"
        self.t_xp.value.text = f"{d['xp']:,}"
        self.t_streak.value.text = f"{d['streak']} Days"
        self.t_quizzes.value.text = str(d["quizzes"])
        self.t_acc.value.text = f"{d['avg_accuracy']}%"

    def save(self, *_):
        name = self.name_in.text.strip()
        if len(name) < 2:
            say(self.msg, "Name must be at least 2 characters.")
            return
        api.call("PATCH", "/users/me", json={"name": name}, on_ok=self.saved, on_err=lambda m: say(self.msg, m))

    def saved(self, data):
        session.user.update(name=data["name"])
        session.save(session.token, session.user)
        self.fill_name()
        self.rebuild_nav()
        say(self.msg, "Profile updated.", ok=True)