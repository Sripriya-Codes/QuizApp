from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.label import Label

from app import theme as T
from app.widgets.common import Card, Text


class Pill(Label):
    # fully rounded badge that sizes to its text
    def __init__(self, text="", bg=T.CYAN_BG, fg=T.CYAN_DARK, **kw):
        super().__init__(text=text, font_name=T.FONT, bold=True, color=fg, font_size=sp(16),
                         size_hint=(None, None), height=dp(34), **kw)
        with self.canvas.before:
            self._c = Color(*bg)
            self._r = RoundedRectangle(radius=[dp(17)])
        self.bind(pos=self._draw, size=self._draw, texture_size=self._fit)

    def _fit(self, *_):
        self.width = self.texture_size[0] + dp(28)

    def _draw(self, *_):
        self._r.pos, self._r.size = self.pos, self.size


class StatTile(Card):
    def __init__(self, label, value, accent=T.PRIMARY, **kw):
        super().__init__(padding=[dp(16), dp(10)], spacing=dp(2), size_hint_y=None,
                         height=dp(80), radius=dp(14), **kw)
        self.add_widget(Text(text=label, font_size=sp(15), color=T.MUTED))
        self.value = Text(text=value, font_size=sp(27), bold=True, color=accent)
        self.add_widget(self.value)