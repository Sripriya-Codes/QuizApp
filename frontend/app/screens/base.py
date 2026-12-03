from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen

from app.widgets.footer import Footer
from app.widgets.nav import NavBar


class AppScreen(Screen):
    nav_active = ""
    with_nav = True

    def __init__(self, **kw):
        super().__init__(**kw)
        self.root_box = BoxLayout(orientation="vertical")
        self.add_widget(self.root_box)
        self.nav_holder = BoxLayout(size_hint_y=None, height=dp(66))
        if self.with_nav:
            self.root_box.add_widget(self.nav_holder)
        self.body = BoxLayout(orientation="vertical")
        self.root_box.add_widget(self.body)
        self.root_box.add_widget(Footer())
        self.build()

    def build(self):
        pass

    def refresh(self):
        pass

    def rebuild_nav(self):
        if self.with_nav:
            self.nav_holder.clear_widgets()
            self.nav_holder.add_widget(NavBar(self.nav_active))

    def on_pre_enter(self, *args):
        self.rebuild_nav()
        self.refresh()