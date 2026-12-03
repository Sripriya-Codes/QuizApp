from kivy.graphics import Color, Ellipse, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label

from app import theme as T
from app.widgets.common import Text


class OptionCard(ButtonBehavior, BoxLayout):
    selected = BooleanProperty(False)
    hidden = BooleanProperty(False)

    def __init__(self, letter, text, **kw):
        super().__init__(orientation="horizontal", size_hint_y=None, height=dp(64),
                         padding=[dp(16), dp(10)], spacing=dp(14), **kw)
        with self.canvas.before:
            self._bc = Color()
            self._br = RoundedRectangle(radius=[dp(10)])
            self._fc = Color()
            self._fr = RoundedRectangle(radius=[dp(9)])
        self.badge = Label(text=letter, font_name=T.FONT, bold=True, font_size=sp(17),
                           size_hint=(None, None), size=(dp(32), dp(32)), pos_hint={"center_y": 0.5})
        with self.badge.canvas.before:
            self._ic = Color()
            self._ie = Ellipse()
        self.badge.bind(pos=self._badge_draw, size=self._badge_draw)
        self.label = Text(text=text, font_size=sp(19), pos_hint={"center_y": 0.5})
        self.label.bind(height=lambda w, h: setattr(self, "height", max(dp(64), h + dp(28))))
        self.add_widget(self.badge)
        self.add_widget(self.label)
        self.bind(pos=self._draw, size=self._draw, selected=self._draw, hidden=self._draw)
        self._draw()

    def _badge_draw(self, *_):
        self._ie.pos, self._ie.size = self.badge.pos, self.badge.size

    def _draw(self, *_):
        self.disabled = self.hidden
        a = 0.35 if self.hidden else 1
        sel = self.selected
        border = T.PRIMARY if sel else T.CHIP_BORDER
        fill = T.WASH if sel else T.SURFACE_CARD
        inset = dp(2) if sel else 1
        self._bc.rgba = (*border[:3], border[3] * a)
        self._fc.rgba = (*fill[:3], fill[3] * a)
        self._ic.rgba = T.PRIMARY if sel else T.SURFACE
        self.badge.color = T.WHITE if sel else T.PRIMARY
        x, y = self.pos
        w, h = self.size
        self._br.pos, self._br.size = (x, y), (w, h)
        self._fr.pos, self._fr.size = (x + inset, y + inset), (w - 2 * inset, h - 2 * inset)
        self._badge_draw()