from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput

from app import theme as T


class AppInput(BoxLayout):
    # the TextInput sits inside a drawn box so the border never covers the text
    __events__ = ("on_text_validate",)

    def __init__(self, hint_text="", password=False, multiline=False, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(48))
        super().__init__(padding=dp(2), **kw)
        with self.canvas.before:
            self._hc = Color(0.31, 0.27, 0.9, 0)
            self._hr = RoundedRectangle(radius=[dp(11)])
            self._bc = Color(*T.OUTLINE)
            self._br = RoundedRectangle(radius=[dp(8)])
            Color(*T.SURFACE_CARD)
            self._fr = RoundedRectangle(radius=[dp(7)])
        self.input = TextInput(
            hint_text=hint_text, password=password, multiline=multiline, write_tab=False,
            font_name=T.FONT, font_size=sp(19), foreground_color=T.NEUTRAL,
            cursor_color=T.PRIMARY, hint_text_color=T.HINT, selection_color=(0.31, 0.27, 0.9, 0.3),
            background_normal="", background_active="", background_color=T.CLEAR,
            padding=[dp(12), dp(10), dp(12), dp(6)])
        self.input.bind(on_text_validate=lambda *_: self.dispatch("on_text_validate"), focus=self._draw)
        self.add_widget(self.input)
        self.bind(pos=self._draw, size=self._draw)
        self._draw()

    @property
    def text(self):
        return self.input.text

    @text.setter
    def text(self, value):
        self.input.text = value

    def on_text_validate(self, *args):
        pass

    def _draw(self, *_):
        x, y = self.pos
        w, h = self.size
        focused = self.input.focus
        inset = dp(2) if focused else 1
        self._hc.a = 0.18 if focused else 0
        self._bc.rgba = T.PRIMARY if focused else T.OUTLINE
        self._hr.pos, self._hr.size = (x - dp(3), y - dp(3)), (w + dp(6), h + dp(6))
        self._br.pos, self._br.size = (x, y), (w, h)
        self._fr.pos, self._fr.size = (x + inset, y + inset), (w - 2 * inset, h - 2 * inset)