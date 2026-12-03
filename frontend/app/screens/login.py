from kivy.app import App
from kivy.metrics import dp, sp
from kivy.uix.anchorlayout import AnchorLayout

from app import api_client as api, session, theme as T
from app.screens.base import AppScreen
from app.widgets.buttons import AppButton
from app.widgets.common import Card, Text
from app.widgets.inputs import AppInput
from app.widgets.nav import Logo
from app.widgets.progress_bar import GradientBar


def field_label(text):
    return Text(text=text, font_size=sp(16), bold=True, color=T.MUTED)


class LoginScreen(AppScreen):
    with_nav = False

    def build(self):
        holder = AnchorLayout()
        card = Card(auto=True, size_hint_x=None, width=dp(440), padding=dp(32), spacing=dp(10))
        holder.bind(width=lambda w, v: setattr(card, "width", min(dp(440), v - dp(32))))
        card.add_widget(GradientBar(value=1, height=dp(4)))
        card.add_widget(Logo())
        card.add_widget(Text(text="Welcome back", font_size=sp(34), bold=True))
        card.add_widget(Text(text="Sign in to continue your learning streak.", color=T.MUTED))
        card.add_widget(field_label("Email"))
        self.email = AppInput(hint_text="you@example.com")
        card.add_widget(self.email)
        card.add_widget(field_label("Password"))
        self.password = AppInput(hint_text="Your password", password=True)
        self.password.bind(on_text_validate=self.submit)
        card.add_widget(self.password)
        self.error = Text(color=T.ERROR, font_size=sp(16))
        card.add_widget(self.error)
        self.btn = AppButton(text="Sign In", on_release=self.submit)
        card.add_widget(self.btn)
        card.add_widget(AppButton(text="Create an account", kind="ghost",
                                  on_release=lambda *_: App.get_running_app().go("register")))
        holder.add_widget(card)
        self.body.add_widget(holder)

    def on_pre_enter(self, *args):
        self.email.text = self.password.text = self.error.text = ""
        self.reset_button()

    def reset_button(self):
        self.btn.disabled = False
        self.btn.text = "Sign In"

    def submit(self, *_):
        email, pw = self.email.text.strip(), self.password.text
        if not email or not pw:
            self.error.text = "Enter your email and password."
            return
        self.btn.disabled = True
        self.btn.text = "Signing in..."
        self.error.text = ""
        api.call("POST", "/auth/login", json={"email": email, "password": pw}, auth=False,
                 on_ok=self.done, on_err=self.fail)

    def done(self, data):
        session.save(data["access_token"], data["user"])
        App.get_running_app().go("home")

    def fail(self, msg):
        self.error.text = msg
        self.reset_button()