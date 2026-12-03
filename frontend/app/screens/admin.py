from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout

from app import api_client as api, theme as T
from app.screens.base import AppScreen
from app.util import say
from app.widgets.badges import Pill
from app.widgets.buttons import AppButton
from app.widgets.chips import ChipGroup
from app.widgets.common import Card, Text, VBox, mid, scroll_page
from app.widgets.dialogs import confirm
from app.widgets.inputs import AppInput

GROUPS = [(g, g) for g in ("Science & Tech", "History & Culture", "Logic & Math", "Art & Design", "Pop Culture")]
LEVEL = {"easy": (T.SUCCESS_BG, T.hx("#059669")), "medium": (T.WASH, T.PRIMARY), "hard": (T.ERROR_BG, T.ERROR)}


def label(text):
    return Text(text=text, font_size=sp(16), bold=True, color=T.MUTED)


def small_btn(text, kind, width, action):
    return mid(AppButton(text=text, kind=kind, size_hint_x=None, width=dp(width), height=dp(38),
                         on_release=lambda *_: action()))


class AdminScreen(AppScreen):
    nav_active = ""

    def build(self):
        self.cats, self.sel, self.edit_id = [], None, None
        page = VBox(spacing=dp(16), padding=[0, dp(20), 0, dp(20)])
        page.add_widget(Text(text="Admin Console", font_size=sp(34), bold=True))
        self.error = Text(color=T.ERROR)
        page.add_widget(self.error)

        cc = Card(auto=True, padding=dp(20), spacing=dp(10))
        cc.add_widget(Text(text="Categories", font_size=sp(24), bold=True))
        self.cat_list = VBox(spacing=dp(6))
        cc.add_widget(self.cat_list)
        cc.add_widget(label("Add a category"))
        self.c_name = AppInput(hint_text="Category name")
        self.c_desc = AppInput(hint_text="Short description")
        self.c_group = ChipGroup(GROUPS, GROUPS[0][1])
        self.c_msg = Text(font_size=sp(16))
        for w in (self.c_name, self.c_desc, self.c_group, self.c_msg):
            cc.add_widget(w)
        cc.add_widget(AppButton(text="Add Category", size_hint_x=None, width=dp(180), on_release=self.add_cat))
        page.add_widget(cc)

        qc = Card(auto=True, padding=dp(20), spacing=dp(10))
        self.q_title = Text(font_size=sp(24), bold=True)
        qc.add_widget(self.q_title)
        self.q_list = VBox(spacing=dp(6))
        qc.add_widget(self.q_list)
        qc.add_widget(label("Add or edit a question"))
        self.q_text = AppInput(hint_text="Question text", multiline=True, height=dp(90))
        qc.add_widget(self.q_text)
        self.opts = [AppInput(hint_text=f"Option {c}") for c in "ABCD"]
        for o in self.opts:
            qc.add_widget(o)
        qc.add_widget(label("Correct option"))
        self.correct = ChipGroup([("A", 0), ("B", 1), ("C", 2), ("D", 3)], 0)
        qc.add_widget(self.correct)
        qc.add_widget(label("Difficulty"))
        self.level = ChipGroup([("Easy", "easy"), ("Medium", "medium"), ("Hard", "hard")], "easy")
        qc.add_widget(self.level)
        self.expl = AppInput(hint_text="Explanation shown in results (optional)")
        qc.add_widget(self.expl)
        self.q_msg = Text(font_size=sp(16))
        qc.add_widget(self.q_msg)
        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(10))
        self.save_btn = AppButton(text="Add Question", size_hint_x=None, width=dp(190), on_release=self.save_q)
        row.add_widget(self.save_btn)
        row.add_widget(AppButton(text="Clear Form", kind="ghost", size_hint_x=None, width=dp(130),
                                 on_release=lambda *_: self.clear_form()))
        qc.add_widget(row)
        page.add_widget(qc)
        self.body.add_widget(scroll_page(page))

    def refresh(self):
        self.error.text = ""
        self.load_cats()

    def fail(self, msg):
        self.error.text = msg

    def load_cats(self):
        api.call("GET", "/categories", on_ok=self.got_cats, on_err=self.fail)

    def got_cats(self, data):
        self.cats = data
        if self.sel not in [c["id"] for c in data]:
            self.sel = data[0]["id"] if data else None
        self.render_cats()
        self.load_questions()

    def render_cats(self):
        self.cat_list.clear_widgets()
        for c in self.cats:
            chosen = c["id"] == self.sel
            row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
            row.add_widget(Text(fit=False, text=f"{c['name']}  ({c['question_count']} questions)", bold=chosen,
                                color=T.PRIMARY if chosen else T.NEUTRAL))
            row.add_widget(small_btn("Manage", "secondary", 100, lambda c=c: self.select(c["id"])))
            row.add_widget(small_btn("Delete", "danger", 90, lambda c=c: confirm(
                f"Delete {c['name']} and all of its questions? This cannot be undone.",
                lambda: self.del_cat(c["id"]))))
            self.cat_list.add_widget(row)
        if not self.cats:
            self.cat_list.add_widget(Text(text="No categories yet.", color=T.MUTED))

    def select(self, cid):
        self.sel = cid
        self.clear_form()
        self.render_cats()
        self.load_questions()

    def add_cat(self, *_):
        name = self.c_name.text.strip()
        if len(name) < 2:
            say(self.c_msg, "Enter a category name.")
            return
        body = {"name": name, "description": self.c_desc.text.strip(), "group_tag": self.c_group.value}
        api.call("POST", "/admin/categories", json=body, on_ok=self.cat_added, on_err=lambda m: say(self.c_msg, m))

    def cat_added(self, data):
        self.c_name.text = self.c_desc.text = ""
        say(self.c_msg, "Category added.", ok=True)
        self.sel = data["id"]
        self.load_cats()

    def del_cat(self, cid):
        api.call("DELETE", f"/admin/categories/{cid}", on_ok=lambda _: self.load_cats(), on_err=self.fail)

    def load_questions(self):
        self.q_list.clear_widgets()
        if self.sel is None:
            self.q_title.text = "Questions"
            return
        name = next(c["name"] for c in self.cats if c["id"] == self.sel)
        self.q_title.text = f"Questions in {name}"
        api.call("GET", "/admin/questions", params={"category_id": self.sel}, on_ok=self.got_questions, on_err=self.fail)

    def got_questions(self, data):
        self.q_list.clear_widgets()
        for i, q in enumerate(data, 1):
            row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
            row.add_widget(Text(fit=False, text=f"{i}. {q['text']}", shorten=True, shorten_from="right"))
            bg, fg = LEVEL[q["difficulty"]]
            row.add_widget(mid(Pill(q["difficulty"].title(), bg=bg, fg=fg)))
            row.add_widget(small_btn("Edit", "secondary", 80, lambda q=q: self.edit(q)))
            row.add_widget(small_btn("Delete", "danger", 90, lambda q=q: confirm(
                "Delete this question? It will also disappear from past quiz reviews.",
                lambda: self.del_q(q["id"]))))
            self.q_list.add_widget(row)
        if not data:
            self.q_list.add_widget(Text(text="No questions in this category yet.", color=T.MUTED))

    def edit(self, q):
        self.edit_id = q["id"]
        self.q_text.text = q["text"]
        for o, val in zip(self.opts, q["options"]):
            o.text = val
        self.correct.select(q["correct_index"])
        self.level.select(q["difficulty"])
        self.expl.text = q["explanation"]
        self.save_btn.text = "Update Question"
        say(self.q_msg, "Editing a question. Change the fields and press Update.", ok=True)

    def clear_form(self):
        self.edit_id = None
        self.q_text.text = self.expl.text = ""
        for o in self.opts:
            o.text = ""
        self.correct.select(0)
        self.level.select("easy")
        self.save_btn.text = "Add Question"
        self.q_msg.text = ""

    def save_q(self, *_):
        text = self.q_text.text.strip()
        options = [o.text.strip() for o in self.opts]
        if self.sel is None:
            say(self.q_msg, "Add or select a category first.")
            return
        if len(text) < 5 or not all(options):
            say(self.q_msg, "Enter the question and all four options.")
            return
        body = {"category_id": self.sel, "text": text, "options": options, "correct_index": self.correct.value,
                "difficulty": self.level.value, "explanation": self.expl.text.strip()}
        err = lambda m: say(self.q_msg, m)
        if self.edit_id:
            api.call("PUT", f"/admin/questions/{self.edit_id}", json=body, on_ok=self.q_saved, on_err=err)
        else:
            api.call("POST", "/admin/questions", json=body, on_ok=self.q_saved, on_err=err)

    def q_saved(self, data):
        self.clear_form()
        say(self.q_msg, "Question saved.", ok=True)
        self.load_cats()

    def del_q(self, qid):
        api.call("DELETE", f"/admin/questions/{qid}", on_ok=lambda _: self.load_cats(), on_err=self.fail)