from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.widget import Widget

from app import theme as T


class Chip(Button):
    selected = BooleanProperty(False)

    def __init__(self, text, **kw):
        super().__init__(text=text, font_name=T.FONT, font_size=sp(16), bold=True,
                         size_hint=(None, None), height=dp(38), background_normal="",
                         background_down="", background_color=T.CLEAR, **kw)
        with self.canvas.before:
            self._bc = Color()
            self._br = RoundedRectangle(radius=[dp(10)])
            self._fc = Color()
            self._fr = RoundedRectangle(radius=[dp(9)])
        self.bind(pos=self._draw, size=self._draw, selected=self._draw,
                  texture_size=lambda w, v: setattr(w, "width", v[0] + dp(30)))
        self._draw()

    def _draw(self, *_):
        sel = self.selected
        self.color = T.WHITE if sel else T.NEUTRAL
        self._bc.rgba = T.PRIMARY if sel else T.CHIP_BORDER
        self._fc.rgba = T.PRIMARY if sel else T.SURFACE_CARD
        x, y = self.pos
        w, h = self.size
        self._br.pos, self._br.size = (x, y), (w, h)
        self._fr.pos, self._fr.size = (x + 1, y + 1), (w - 2, h - 2)


class ChipGroup(BoxLayout):
    # single choice group, options are (label, value) pairs
    def __init__(self, options, value=None, on_change=None, **kw):
        super().__init__(size_hint_y=None, height=dp(40), spacing=dp(8), **kw)
        self.value, self._cb, self._chips = value, on_change, []
        for label, val in options:
            chip = Chip(label)
            chip.val = val
            chip.bind(on_release=lambda c: self.select(c.val))
            self._chips.append(chip)
            self.add_widget(chip)
        self.add_widget(Widget())
        self._mark()

    def select(self, val):
        self.value = val
        self._mark()
        if self._cb:
            self._cb(val)

    def _mark(self):
        for chip in self._chips:
            chip.selected = chip.val == self.value