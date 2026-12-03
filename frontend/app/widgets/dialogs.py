from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.modalview import ModalView
from kivy.uix.widget import Widget

from app import theme as T
from app.widgets.buttons import AppButton
from app.widgets.common import Card, Text


class ConfirmDialog(ModalView):
    def __init__(self, text, on_yes, **kw):
        super().__init__(size_hint=(None, None), size=(dp(450), dp(220)), background="",
                         background_color=T.CLEAR, overlay_color=(0.12, 0.1, 0.29, 0.45), **kw)
        card = Card(padding=dp(22), spacing=dp(12))
        card.add_widget(Text(text="Are you sure?", font_size=sp(24), bold=True))
        card.add_widget(Text(text=text, color=T.MUTED))
        card.add_widget(Widget())
        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(10))
        row.add_widget(Widget())
        row.add_widget(AppButton(text="Cancel", kind="ghost", size_hint_x=None, width=dp(110),
                                 on_release=lambda *_: self.dismiss()))
        row.add_widget(AppButton(text="Delete", kind="danger", size_hint_x=None, width=dp(120),
                                 on_release=lambda *_: (self.dismiss(), on_yes())))
        card.add_widget(row)
        self.add_widget(card)


def confirm(text, on_yes):
    ConfirmDialog(text, on_yes).open()