from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.widget import Widget

from app import api_client as api, theme as T
from app.screens.base import AppScreen
from app.util import fmt_time
from app.widgets.badges import Pill
from app.widgets.buttons import AppButton
from app.widgets.common import Card, Text, VBox, mid, scroll_page
from app.widgets.option_card import OptionCard
from app.widgets.progress_bar import GradientBar

SECONDS_PER_QUESTION = 45
LETTERS = "ABCD"
CELL = {"current": (T.PRIMARY, T.WHITE), "done": (T.WASH, T.PRIMARY),
        "flag": (T.LAV_BG, T.PURPLE), "empty": (T.SURFACE_LOW, T.MUTED)}


class MapCell(Button):
    mark = StringProperty("empty")

    def __init__(self, label, **kw):
        super().__init__(text=label, font_name=T.FONT, bold=True, font_size=sp(16), background_normal="",
                         background_down="", background_color=T.CLEAR, **kw)
        with self.canvas.before:
            self._c = Color()
            self._r = RoundedRectangle(radius=[dp(8)])
        self.bind(pos=self._draw, size=self._draw, mark=self._draw)
        self._draw()

    def _draw(self, *_):
        bg, fg = CELL[self.mark]
        self._c.rgba = bg
        self.color = fg
        self._r.pos, self._r.size = self.pos, self.size


class QuizScreen(AppScreen):
    nav_active = "quiz"

    def build(self):
        self.questions, self.answers, self.cells, self.cards = [], {}, [], []
        self.flags, self.hidden = set(), {}
        self.index = self.elapsed = self.total_secs = 0
        self.timed = self.lifeline_used = self.submitting = False
        self.cfg, self.clock = None, None
        self.stack = BoxLayout()
        self.body.add_widget(self.stack)
        self.build_empty()
        self.build_quiz()

    def build_empty(self):
        self.empty = BoxLayout(orientation="vertical", padding=dp(40), spacing=dp(14))
        self.empty.add_widget(Widget())
        self.empty.add_widget(Text(text="No active quiz", font_size=sp(32), bold=True, halign="center"))
        self.empty.add_widget(Text(text="Pick a category in the Quiz Hub to begin a challenge.",
                                   halign="center", color=T.MUTED))
        self.empty.add_widget(AppButton(text="Go to Quiz Hub", size_hint_x=None, width=dp(220),
                                        pos_hint={"center_x": 0.5},
                                        on_release=lambda *_: App.get_running_app().go("home")))
        self.empty.add_widget(Widget())

    def build_quiz(self):
        page = VBox(spacing=dp(14), padding=[0, dp(16), 0, dp(16)])
        top = Card(orientation="horizontal", size_hint_y=None, height=dp(64),
                   padding=[dp(16), dp(8)], spacing=dp(14))
        self.cat_pill = Pill("", bg=T.WASH, fg=T.PRIMARY)
        self.qnum = Text(fit=False, size_hint_x=None, width=dp(170), font_size=sp(21), bold=True)
        self.bar = GradientBar()
        self.timer_pill = Pill("00:00")
        self.answered_pill = Pill("", bg=T.LAV_BG, fg=T.PURPLE)
        for w in (self.cat_pill, self.qnum, self.bar, self.timer_pill, self.answered_pill):
            top.add_widget(mid(w))
        page.add_widget(top)

        row = BoxLayout(size_hint_y=None, spacing=dp(14))
        left = VBox(spacing=dp(14))
        self.qcard = Card(auto=True, padding=dp(24), spacing=dp(14))
        head = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(10))
        self.diff_pill = Pill("", bg=T.WASH, fg=T.PRIMARY)
        head.add_widget(mid(self.diff_pill))
        head.add_widget(Widget())
        self.flag_btn = AppButton(text="Flag for Review", kind="ghost", size_hint_x=None, width=dp(160),
                                  height=dp(34), font_size=sp(15), on_release=self.toggle_flag)
        head.add_widget(self.flag_btn)
        self.question = Text(font_size=sp(28), bold=True)
        self.options_box = VBox(spacing=dp(10))
        self.msg = Text(color=T.ERROR, font_size=sp(16))
        for w in (head, self.question, self.options_box, self.msg):
            self.qcard.add_widget(w)
        left.add_widget(self.qcard)

        actions = Card(orientation="horizontal", size_hint_y=None, height=dp(72), padding=dp(12), spacing=dp(10))
        self.life_btn = AppButton(text="", kind="secondary", size_hint_x=None, width=dp(210), on_release=self.use_lifeline)
        self.skip_btn = AppButton(text="Skip", kind="ghost", size_hint_x=None, width=dp(80), on_release=self.skip)
        self.prev_btn = AppButton(text="Previous", kind="ghost", size_hint_x=None, width=dp(110), on_release=self.prev)
        self.next_btn = AppButton(text="Next", size_hint_x=None, width=dp(190), on_release=self.next)
        for w in (self.life_btn, self.skip_btn, Widget(), self.prev_btn, self.next_btn):
            actions.add_widget(w)
        left.add_widget(actions)

        side = VBox(size_hint_x=None, width=dp(290), spacing=dp(14))
        mapcard = Card(auto=True, padding=dp(18), spacing=dp(10))
        mapcard.add_widget(Text(text="Question Map", font_size=sp(21), bold=True))
        self.map = GridLayout(cols=5, spacing=dp(6), size_hint_y=None, row_default_height=dp(44),
                              row_force_default=True)
        self.map.bind(minimum_height=self.map.setter("height"))
        mapcard.add_widget(self.map)
        mapcard.add_widget(Text(text="Blue: current   Light: answered   Purple: flagged",
                                color=T.MUTED, font_size=sp(14)))
        side.add_widget(mapcard)

        def fit(*_):
            row.height = max(left.height, side.height)

        left.bind(height=fit)
        side.bind(height=fit)
        row.add_widget(left)
        row.add_widget(side)
        page.add_widget(row)
        self.quiz_view = scroll_page(page)

    def load(self, data, cfg):
        self.stop_clock()
        self.cfg, self.questions = cfg, data["questions"]
        self.answers, self.flags, self.hidden = {}, set(), {}
        self.index = self.elapsed = 0
        self.timed = cfg["timed"]
        self.total_secs = len(self.questions) * SECONDS_PER_QUESTION
        self.lifeline_used = self.submitting = False
        self.msg.text = ""
        name = cfg["name"]
        self.cat_pill.text = name if len(name) <= 24 else name[:22] + "..."
        self.map.clear_widgets()
        self.cells = []
        for i in range(len(self.questions)):
            cell = MapCell(f"{i + 1:02d}", on_release=lambda c, i=i: self.jump(i))
            self.cells.append(cell)
            self.map.add_widget(cell)
        self.clock = Clock.schedule_interval(self.tick, 1)

    def refresh(self):
        self.stack.clear_widgets()
        if self.questions:
            self.stack.add_widget(self.quiz_view)
            self.render()
        else:
            self.stack.add_widget(self.empty)

    def render(self):
        q, n = self.questions[self.index], len(self.questions)
        self.qnum.text = f"Question {self.index + 1:02d} / {n}"
        self.bar.value = (self.index + 1) / n
        self.diff_pill.text = q["difficulty"].title()
        self.flag_btn.text = "Unflag" if q["id"] in self.flags else "Flag for Review"
        self.question.text = q["text"]
        self.options_box.clear_widgets()
        self.cards = []
        hidden = self.hidden.get(q["id"], [])
        for i, opt in enumerate(q["options"]):
            card = OptionCard(LETTERS[i], opt, on_release=lambda c, i=i: self.choose(i))
            card.selected = self.answers.get(q["id"]) == i
            card.hidden = i in hidden
            self.cards.append(card)
            self.options_box.add_widget(card)
        last = self.index == n - 1
        self.prev_btn.disabled = self.index == 0
        self.skip_btn.disabled = last
        self.next_btn.disabled = False
        self.next_btn.text = "Finish Quiz" if last else "Next"
        self.life_btn.text = "50:50 Lifeline (used)" if self.lifeline_used else "50:50 Lifeline (1 left)"
        self.life_btn.disabled = self.lifeline_used
        self.update_status()

    def update_status(self):
        self.answered_pill.text = f"Answered {len(self.answers)} / {len(self.questions)}"
        for i, cell in enumerate(self.cells):
            qid = self.questions[i]["id"]
            cell.mark = ("current" if i == self.index else "flag" if qid in self.flags
                         else "done" if qid in self.answers else "empty")
        left = max(self.total_secs - self.elapsed, 0) if self.timed else self.elapsed
        self.timer_pill.text = fmt_time(left)

    def choose(self, i):
        self.answers[self.questions[self.index]["id"]] = i
        for k, card in enumerate(self.cards):
            card.selected = k == i
        self.update_status()

    def toggle_flag(self, *_):
        qid = self.questions[self.index]["id"]
        self.flags.symmetric_difference_update({qid})
        self.flag_btn.text = "Unflag" if qid in self.flags else "Flag for Review"
        self.update_status()

    def jump(self, i):
        self.index = i
        self.render()

    def next(self, *_):
        if self.index < len(self.questions) - 1:
            self.jump(self.index + 1)
        else:
            self.finish()

    def skip(self, *_):
        if self.index < len(self.questions) - 1:
            self.jump(self.index + 1)

    def prev(self, *_):
        if self.index > 0:
            self.jump(self.index - 1)

    def use_lifeline(self, *_):
        qid = self.questions[self.index]["id"]
        self.life_btn.disabled = True
        api.call("GET", f"/quiz/lifeline/{qid}", on_ok=lambda d: self.apply_lifeline(qid, d["remove"]),
                 on_err=self.fail)

    def apply_lifeline(self, qid, remove):
        self.lifeline_used = True
        self.hidden[qid] = remove
        if self.answers.get(qid) in remove:
            del self.answers[qid]
        if self.questions and self.questions[self.index]["id"] == qid:
            self.render()

    def tick(self, dt):
        if not self.questions:
            return False
        self.elapsed += 1
        self.update_status()
        if self.timed and self.elapsed >= self.total_secs:
            self.timed = False
            self.finish()

    def stop_clock(self):
        if self.clock:
            self.clock.cancel()
            self.clock = None

    def finish(self):
        if self.submitting:
            return
        self.submitting = True
        self.next_btn.disabled = True
        self.next_btn.text = "Submitting..."
        payload = {"category_id": self.cfg["category_id"], "difficulty": self.cfg["difficulty"],
                   "duration_sec": self.elapsed,
                   "answers": [{"question_id": q["id"], "selected_index": self.answers.get(q["id"])}
                               for q in self.questions]}
        api.call("POST", "/quiz/submit", json=payload, on_ok=self.done, on_err=self.submit_fail)

    def done(self, data):
        self.stop_clock()
        cfg = self.cfg
        self.questions, self.submitting = [], False
        app = App.get_running_app()
        app.sm.get_screen("result").load(data, cfg)
        app.go("result")

    def submit_fail(self, msg):
        self.submitting = False
        self.msg.text = msg
        self.render()

    def fail(self, msg):
        self.msg.text = msg
        self.life_btn.disabled = self.lifeline_used