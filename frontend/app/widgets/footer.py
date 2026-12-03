from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout

from app import theme as T
from app.config import COPYRIGHT
from app.widgets.common import Text


class Footer(BoxLayout):
    def __init__(self, **kw):
        super().__init__(size_hint_y=None, height=dp(44), padding=[dp(20), 0], **kw)
        with self.canvas.before:
            Color(*T.SURFACE_LOW)
            self._bg = Rectangle()
            Color(*T.BORDER)
            self._line = Rectangle()
        self.bind(pos=self._draw, size=self._draw)
        self.add_widget(Text(fit=False, text=COPYRIGHT, halign="center", color=T.MUTED, font_size=sp(15)))

    def _draw(self, *_):
        self._bg.pos, self._bg.size = self.pos, self.size
        self._line.pos = (self.x, self.top - 1)
        self._line.size = (self.width, 1)