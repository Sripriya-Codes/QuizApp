from kivy.effects.scroll import ScrollEffect
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import ColorProperty, NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView

from app import theme as T


class Text(Label):
    # wrapping label, grows to fit its text unless fit=False
    def __init__(self, fit=True, **kw):
        self._fit_h = fit
        kw.setdefault("font_name", T.FONT)
        kw.setdefault("color", T.NEUTRAL)
        kw.setdefault("font_size", sp(17))
        kw.setdefault("halign", "left")
        kw.setdefault("valign", "middle")
        if fit:
            kw.setdefault("size_hint_y", None)
        super().__init__(**kw)
        self.bind(size=self._wrap, texture_size=self._grow)

    def _wrap(self, *_):
        self.text_size = (self.width, None if self._fit_h else self.height)

    def _grow(self, *_):
        if self._fit_h:
            self.height = self.texture_size[1] + dp(4)


class Card(BoxLayout):
    bg = ColorProperty(T.SURFACE_CARD)
    border = ColorProperty(T.BORDER)
    radius = NumericProperty(dp(16))

    def __init__(self, auto=False, **kw):
        kw.setdefault("orientation", "vertical")
        super().__init__(**kw)
        with self.canvas.before:
            Color(0.12, 0.1, 0.29, 0.04)
            self._shadow = RoundedRectangle()
            self._bc = Color(*self.border)
            self._br = RoundedRectangle()
            self._fc = Color(*self.bg)
            self._fr = RoundedRectangle()
        self.bind(pos=self._draw, size=self._draw, bg=self._draw, border=self._draw, radius=self._draw)
        self._draw()
        if auto:
            self.size_hint_y = None
            self.bind(minimum_height=self.setter("height"))

    def _draw(self, *_):
        r = [self.radius]
        x, y = self.pos
        w, h = self.size
        self._shadow.pos, self._shadow.size, self._shadow.radius = (x, y - dp(2)), (w, h), r
        self._br.pos, self._br.size, self._br.radius = (x, y), (w, h), r
        self._fr.pos, self._fr.size, self._fr.radius = (x + 1, y + 1), (w - 2, h - 2), r
        self._bc.rgba = self.border
        self._fc.rgba = self.bg


class VBox(BoxLayout):
    # vertical box that sizes itself to its children
    def __init__(self, **kw):
        kw.setdefault("orientation", "vertical")
        kw.setdefault("size_hint_y", None)
        super().__init__(**kw)
        self.bind(minimum_height=self.setter("height"))


def mid(widget):
    widget.pos_hint = {"center_y": 0.5}
    return widget


def scroll_page(content, max_w=1180):
    # web style scrolling: fast wheel and trackpad, draggable bar, no rubber band bounce
    sv = ScrollView(do_scroll_x=False, bar_width=dp(9), bar_color=(0.31, 0.27, 0.9, 0.7),
                    bar_inactive_color=(0.31, 0.27, 0.9, 0.25), scroll_type=["bars", "content"],
                    effect_cls=ScrollEffect, scroll_wheel_distance=dp(90), smooth_scroll_end=10)
    holder = FloatLayout(size_hint_y=None)
    content.size_hint_x = None
    content.pos_hint = {"center_x": 0.5, "top": 1}

    def fit(*_):
        content.width = min(sv.width - dp(32), dp(max_w))
        holder.height = max(content.height, sv.height)

    sv.bind(size=fit)
    content.bind(height=fit)
    holder.add_widget(content)
    sv.add_widget(holder)
    return sv