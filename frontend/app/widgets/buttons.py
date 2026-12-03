from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import StringProperty
from kivy.uix.button import Button

from app import theme as T

# bg, bg when pressed, text, border
STYLES = {
    "primary": (T.PRIMARY, T.PRIMARY_DARK, T.WHITE, T.PRIMARY),
    "secondary": (T.CYAN_BG, T.WASH, T.CYAN_DARK, (0.02, 0.71, 0.83, 0.4)),
    "ghost": (T.CLEAR, T.WASH, T.NEUTRAL, T.CLEAR),
    "danger": (T.ERROR_BG, T.SURFACE_LOW, T.ERROR, (0.88, 0.11, 0.28, 0.4)),
}


class AppButton(Button):
    kind = StringProperty("primary")

    def __init__(self, kind="primary", **kw):
        kw.setdefault("font_name", T.FONT)
        kw.setdefault("font_size", sp(17))
        kw.setdefault("bold", True)
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(48))
        kw.update(background_normal="", background_down="", background_color=T.CLEAR)
        super().__init__(**kw)
        with self.canvas.before:
            self._bc = Color()
            self._br = RoundedRectangle(radius=[dp(8)])
            self._fc = Color()
            self._fr = RoundedRectangle(radius=[dp(7)])
        self.kind = kind
        self.bind(pos=self._draw, size=self._draw, state=self._draw, kind=self._draw, disabled=self._draw)
        self._draw()

    def _draw(self, *_):
        bg, down, fg, border = STYLES[self.kind]
        fill = down if self.state == "down" else bg
        a = 0.5 if self.disabled else 1
        self.color = (*fg[:3], fg[3] * a)
        self.disabled_color = self.color
        self._bc.rgba = (*border[:3], border[3] * a)
        self._fc.rgba = (*fill[:3], fill[3] * a)
        x, y = self.pos
        w, h = self.size
        self._br.pos, self._br.size = (x, y), (w, h)
        self._fr.pos, self._fr.size = (x + 1, y + 1), (w - 2, h - 2)