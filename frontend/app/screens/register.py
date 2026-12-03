from kivy.app import App
from kivy.metrics import dp, sp
from kivy.uix.anchorlayout import AnchorLayout

from app import api_client as api, session, theme as T
from app.screens.base import AppScreen
from app.screens.login import field_label
from app.widgets.buttons import AppButton
from app.widgets.common import Card, Text
from app.widgets.inputs import AppInput
from app.widgets.nav import Logo
from app.widgets.progress_bar import GradientBar


class RegisterScreen(AppScreen):
    with_nav = False

    def build(self):
        holder = AnchorLayout()
        card = Card(auto=True, size_hint_x=None, width=dp(440), padding=dp(28), spacing=dp(8))
        holder.bind(width=lambda w, v: setattr(card, "width", min(dp(440), v - dp(32))))
        card.add_widget(GradientBar(value=1, height=dp(4)))
        card.add_widget(Logo())
        card.add_widget(Text(text="Create your account", font_size=sp(32), bold=True))
        self.full_name = AppInput(hint_text="Full name")
        self.email = AppInput(hint_text="you@example.com")
        self.password = AppInput(hint_text="At least 8 characters", password=True)
        self.confirm = AppInput(hint_text="Repeat password", password=True)
        self.confirm.bind(on_text_validate=self.submit)
        for label, widget in (("Name", self.full_name), ("Email", self.email),
                              ("Password", self.password), ("Confirm password", self.confirm)):
            card.add_widget(field_label(label))
            card.add_widget(widget)
        self.error = Text(color=T.ERROR, font_size=sp(16))
        card.add_widget(self.error)
        self.btn = AppButton(text="Create Account", on_release=self.submit)
        card.add_widget(self.btn)
        card.add_widget(AppButton(text="I already have an account", kind="ghost",
                                  on_release=lambda *_: App.get_running_app().go("login")))
        holder.add_widget(card)
        self.body.add_widget(holder)

    def on_pre_enter(self, *args):
        for w in (self.full_name, self.email, self.password, self.confirm):
            w.text = ""
        self.error.text = ""
        self.reset_button()

    def reset_button(self):
        self.btn.disabled = False
        self.btn.text = "Create Account"

    def submit(self, *_):
        name, email = self.full_name.text.strip(), self.email.text.strip()
        pw = self.password.text
        if len(name) < 2 or "@" not in email:
            self.error.text = "Enter your name and a valid email."
        elif len(pw) < 8:
            self.error.text = "Password must be at least 8 characters."
        elif pw != self.confirm.text:
            self.error.text = "Passwords do not match."
        else:
            self.error.text = ""
            self.btn.disabled = True
            self.btn.text = "Creating..."
            api.call("POST", "/auth/register", json={"name": name, "email": email, "password": pw},
                     auth=False, on_ok=self.done, on_err=self.fail)

    def done(self, data):
        session.save(data["access_token"], data["user"])
        App.get_running_app().go("home")

    def fail(self, msg):
        self.error.text = msg
        self.reset_button()