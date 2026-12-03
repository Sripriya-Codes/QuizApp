from kivy.app import App
from kivy.graphics import Color, Ellipse, Rectangle, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.widget import Widget

from app import session, theme as T
from app.widgets.badges import Pill
from app.widgets.buttons import AppButton
from app.widgets.common import Card, mid

ITEMS = [("Quiz Hub", "home"), ("Active Challenge", "quiz"),
         ("Performance & Results", "history"), ("Leaderboard", "leaderboard")]


def goto(name):
    return lambda *_: App.get_running_app().go(name)


def switch_theme(*_):
    T.toggle_mode()
    App.get_running_app().restart()


class Logo(BoxLayout):
    def __init__(self, box=38, font=26, **kw):
        super().__init__(size_hint=(None, None), height=dp(box), spacing=dp(10), **kw)
        mark = Label(text="Q", font_name=T.FONT, bold=True, color=T.WHITE, font_size=sp(font * 0.75),
                     size_hint=(None, None), size=(dp(box), dp(box)))
        with mark.canvas.before:
            Color(*T.PRIMARY)
            rect = RoundedRectangle(radius=[dp(10)])
        mark.bind(pos=lambda w, v: setattr(rect, "pos", v), size=lambda w, v: setattr(rect, "size", v))
        name = Label(text="QuizApp", font_name=T.FONT, bold=True, color=T.PRIMARY,
                     font_size=sp(font), size_hint=(None, 1))
        name.bind(texture_size=lambda w, v: setattr(w, "width", v[0]))
        name.bind(width=lambda w, v: setattr(self, "width", dp(box) + dp(10) + v))
        self.add_widget(mark)
        self.add_widget(name)


class NavItem(Button):
    def __init__(self, text, active, **kw):
        super().__init__(text=text, font_name=T.FONT, bold=True, font_size=sp(16),
                         size_hint=(None, None), height=dp(40), background_normal="",
                         background_down="", background_color=T.CLEAR,
                         color=T.WHITE if active else T.NEUTRAL, **kw)
        with self.canvas.before:
            Color(*(T.PRIMARY if active else T.CLEAR))
            self._r = RoundedRectangle(radius=[dp(10)])
        self.bind(pos=self._draw, size=self._draw,
                  texture_size=lambda w, v: setattr(w, "width", v[0] + dp(26)))

    def _draw(self, *_):
        self._r.pos, self._r.size = self.pos, self.size


class Avatar(ButtonBehavior, Label):
    def __init__(self, name, **kw):
        super().__init__(text=(name[:1] or "?").upper(), font_name=T.FONT, bold=True, color=T.PURPLE,
                         font_size=sp(19), size_hint=(None, None), size=(dp(40), dp(40)), **kw)
        with self.canvas.before:
            Color(*T.SURFACE)
            self._e = Ellipse()
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self._e.pos, self._e.size = self.pos, self.size


class NavBar(BoxLayout):
    def __init__(self, active="", **kw):
        super().__init__(padding=[dp(20), dp(10)], spacing=dp(12), **kw)
        with self.canvas.before:
            Color(*T.SURFACE_CARD)
            self._bg = Rectangle()
            Color(*T.BORDER)
            self._line = Rectangle()
        self.bind(pos=self._draw, size=self._draw)
        user = session.user or {}

        self.add_widget(mid(Logo()))
        self.add_widget(Widget())
        pill = Card(orientation="horizontal", bg=T.SURFACE_LOW, border=T.CLEAR, radius=dp(14),
                    size_hint=(None, None), height=dp(48), padding=dp(4), spacing=dp(2))
        pill.bind(minimum_width=pill.setter("width"))
        for label, name in ITEMS:
            pill.add_widget(NavItem(label, name == active, on_release=goto(name)))
        self.add_widget(mid(pill))
        self.add_widget(Widget())
        self.add_widget(mid(Pill(f"{user.get('xp', 0):,} XP")))
        if user.get("is_admin"):
            self.add_widget(mid(AppButton(text="Admin", kind="secondary", size_hint_x=None,
                                          width=dp(80), height=dp(38), on_release=goto("admin"))))
        self.add_widget(mid(AppButton(text="Light" if T.DARK else "Dark", kind="secondary", size_hint_x=None,
                                      width=dp(80), height=dp(38), on_release=switch_theme)))
        self.add_widget(mid(Avatar(user.get("name", ""), on_release=goto("profile"))))

    def _draw(self, *_):
        self._bg.pos, self._bg.size = self.pos, self.size
        self._line.pos, self._line.size = self.pos, (self.width, 1)