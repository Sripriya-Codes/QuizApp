from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.properties import NumericProperty
from kivy.uix.widget import Widget

from app import theme as T


class GradientBar(Widget):
    value = NumericProperty(0)

    def __init__(self, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(8))
        super().__init__(**kw)
        with self.canvas:
            Color(*T.TRACK)
            self._track = RoundedRectangle()
            Color(1, 1, 1, 1)
            self._fill = RoundedRectangle(texture=T.gradient(T.PRIMARY, T.CYAN))
        self.bind(pos=self._draw, size=self._draw, value=self._draw)

    def _draw(self, *_):
        r = [self.height / 2]
        self._track.pos, self._track.size, self._track.radius = self.pos, self.size, r
        v = max(0, min(1, self.value))
        width = max(self.width * v, self.height) if v > 0 else 0
        self._fill.pos, self._fill.size, self._fill.radius = self.pos, (width, self.height), r