"""
PédiaOnco — Android App (Kivy)
Reuses database.py, quiz/engine.py, report.py for backend
"""

import os, sys, json, random, importlib
from datetime import datetime

# Add parent to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from kivy.config import Config
Config.set("kivy", "log_level", "warning")
Config.set("graphics", "resizable", True)

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.image import Image
from kivy.uix.progressbar import ProgressBar
from kivy.uix.popup import Popup
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle, LinearGradient, Rectangle
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.utils import platform

from database import (
    init_db, get_or_create_student, get_progress, update_progress, get_all_sessions,
    get_student_name, get_all_students, get_student_details, get_courses,
    save_quiz_session, check_teacher_password,
    create_student_with_password, set_student_password, verify_student_password,
    delete_student, record_login, record_logout,
    add_question, delete_question as db_delete_q,
    get_teacher_concept_maps, save_concept_map, delete_concept_map,
)
from quiz.engine import load_questions, add_question as eng_add_q, delete_question as eng_del_q, get_quiz
from jeux import generate_vf, generate_vf_all, generate_flashcards, generate_flashcards_all, generate_matching, generate_matching_all

init_db()

# Colors
PRI = "#1E3A5F"
ACC = "#2563EB"
SUC = "#059669"
WAR = "#D97706"
DAN = "#DC2626"
PUR = "#7C3AED"
TEA = "#0D9488"
BG  = "#F1F5F9"
CARD = "#FFFFFF"
TXT = "#0F172A"
TXT2 = "#475569"
TXT3 = "#94A3B8"
BDR = "#DEE5ED"

MODULES = ["Chimiothérapie", "CVC", "CCI", "Transfusion, Diabète, SNG"]
MOD_EMOJI = {"Chimiothérapie": "💊", "CVC": "🩹", "CCI": "💉", "Transfusion, Diabète, SNG": "🩸"}
MOD_IMPORT = {"Chimiothérapie": "chimio", "CVC": "cvc", "CCI": "cci", "Transfusion, Diabète, SNG": "transfusion_diabete_sng"}

def get_module_sections(name):
    mod = importlib.import_module(f"modules.{MOD_IMPORT[name]}")
    sections = []
    for sec_title, items in mod.CONTENT:
        paragraphs = []
        i = 0
        while i < len(items):
            t = items[i]
            if t == "text" and i+1 < len(items):
                i += 1; paragraphs.append(("p", items[i]))
            elif t == "bullet" and i+1 < len(items):
                i += 1; paragraphs.append(("li", items[i]))
            elif t == "subtitle" and i+1 < len(items):
                i += 1; paragraphs.append(("h4", items[i]))
            i += 1
        sections.append({"title": sec_title, "content": paragraphs})
    return mod.TITLE, sections


# ─── Custom Widgets ───

class Header(BoxLayout):
    def __init__(self, title, emoji, back_screen=None, **kw):
        super().__init__(size_hint_y=None, height=dp(56), padding=[dp(12), dp(8)], **kw)
        with self.canvas.before:
            Color(0.12, 0.23, 0.37, 1)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[(0,0),(0,0),(0,0),(0,0)])
        self.bind(pos=self._update, size=self._update)
        if back_screen:
            btn = Button(text="←", size_hint_x=None, width=dp(44),
                        font_size=sp(18), background_normal="",
                        background_color=(0,0,0,0), color=(1,1,1,1),
                        on_press=lambda x: App.get_running_app().switch(back_screen))
            self.add_widget(btn)
        lbl = Label(text=f"{emoji} {title}", font_size=sp(15), bold=True,
                   color=(1,1,1,1), halign="left", valign="middle",
                   text_size=(None, None))
        self.add_widget(lbl)

    def _update(self, *a):
        self.rect.pos = self.pos
        self.rect.size = self.size


class Card(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=[dp(14), dp(12)],
                         size_hint_y=None, **kw)
        with self.canvas.before:
            Color(1,1,1,1)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size,
                                         radius=[dp(12)])
        self.bind(pos=self._update, size=self._update)

    def _update(self, *a):
        self.rect.pos = self.pos
        self.rect.size = self.size


# ─── Screens ───

class LandingScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = FloatLayout()
        # Header bg
        with root.canvas.before:
            Color(0.12, 0.23, 0.37, 1)
            self.hdr = RoundedRectangle(pos=(0,0), size=(0,0), radius=[(0,0),(0,dp(20))])
        root.bind(size=self._hdr_update)

        main = BoxLayout(orientation="vertical", spacing=dp(16), padding=[dp(20), dp(60), dp(20), dp(30)])
        main.add_widget(Label(text="🏥", font_size=sp(48), size_hint_y=None, height=dp(60)))
        main.add_widget(Label(text="PédiaOnco", font_size=sp(28), bold=True,
                              color=(1,1,1,1), size_hint_y=None, height=dp(36)))
        main.add_widget(Label(text="Soins pédiatriques en oncologie",
                              font_size=sp(13), color=(0.72,0.83,1,1),
                              size_hint_y=None, height=dp(20)))

        main.add_widget(Label(size_hint_y=None, height=dp(20)))

        student_btn = Button(text="🎓  Je suis étudiant",
                             size_hint=(None, None), size=(dp(260), dp(54)),
                             pos_hint={"center_x": 0.5},
                             font_size=sp(15), bold=True,
                             background_color=(0.15,0.39,0.93,1),
                             color=(1,1,1,1),
                             on_press=lambda x: App.get_running_app().switch("login"))
        main.add_widget(student_btn)

        teacher_btn = Button(text="👨‍🏫  Je suis enseignant",
                             size_hint=(None, None), size=(dp(260), dp(54)),
                             pos_hint={"center_x": 0.5},
                             font_size=sp(15), bold=True,
                             background_color=(0.49,0.23,0.93,1),
                             color=(1,1,1,1),
                             on_press=lambda x: App.get_running_app().switch("teacher_login"))
        main.add_widget(teacher_btn)

        root.add_widget(main)
        self.add_widget(root)

    def _hdr_update(self, inst, size):
        self.hdr.size = (size[0], dp(240))


class LoginScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.app = App.get_running_app()
        main = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(10))
        main.add_widget(Header("Connexion", "🔑", back_screen="landing"))

        main.add_widget(Label(size_hint_y=None, height=dp(10)))
        card = BoxLayout(orientation="vertical", padding=[dp(16), dp(20)],
                         size_hint=(1, None), height=dp(220))
        with card.canvas.before:
            Color(1,1,1,1)
            self.cr = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(16)])
        card.bind(pos=lambda *a: setattr(self.cr, 'pos', card.pos),
                  size=lambda *a: setattr(self.cr, 'size', card.size))

        card.add_widget(Label(text="Bienvenue !", font_size=sp(18), bold=True, color=(0.1,0.23,0.36,1)))
        card.add_widget(Label(text="Entrez vos identifiants", font_size=sp(13), color=(0.28,0.33,0.37,1),
                             size_hint_y=None, height=dp(20)))

        self.name_input = TextInput(hint_text="Nom d'utilisateur", size_hint_y=None, height=dp(42),
                                     font_size=sp(14), multiline=False)
        card.add_widget(self.name_input)

        self.pw_input = TextInput(hint_text="Mot de passe", size_hint_y=None, height=dp(42),
                                   font_size=sp(14), password=True, multiline=False)
        card.add_widget(self.pw_input)

        self.err_label = Label(text="", font_size=sp(12), color=(0.86,0.15,0.15,1),
                               size_hint_y=None, height=dp(16))
        card.add_widget(self.err_label)

        main.add_widget(card)

        btn = Button(text="Se connecter", size_hint=(None, None), size=(dp(200), dp(46)),
                     pos_hint={"center_x": 0.5},
                     font_size=sp(15), bold=True,
                     background_color=(0.15,0.39,0.93,1), color=(1,1,1,1),
                     on_press=self.do_login)
        main.add_widget(btn)
        main.add_widget(Label(size_hint_y=None, height=dp(20)))
        self.add_widget(main)

    def do_login(self, *a):
        name = self.name_input.text.strip()
        pw = self.pw_input.text
        if not name:
            self.err_label.text = "Veuillez entrer votre nom"
            return
        sid, err = verify_student_password(name, pw)
        if err:
            self.err_label.text = err
            return
        app = App.get_running_app()
        app.sid = sid
        app.sname = name
        record_login(sid)
        app.switch("dashboard")


class TeacherLoginScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        main = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(10))
        main.add_widget(Header("Espace enseignant", "🔐", back_screen="landing"))
        main.add_widget(Label(size_hint_y=None, height=dp(30)))

        card = BoxLayout(orientation="vertical", padding=[dp(16), dp(20)],
                         size_hint=(1, None), height=dp(160))
        with card.canvas.before:
            Color(1,1,1,1)
            self.cr = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(16)])
        card.bind(pos=lambda *a: setattr(self.cr, 'pos', card.pos),
                  size=lambda *a: setattr(self.cr, 'size', card.size))

        card.add_widget(Label(text="Mot de passe enseignant", font_size=sp(16), bold=True,
                             color=(0.49,0.23,0.93,1)))
        self.pw_input = TextInput(password=True, font_size=sp(14), multiline=False,
                                   size_hint_y=None, height=dp(42),
                                   hint_text="Mot de passe")
        card.add_widget(self.pw_input)
        self.err_label = Label(text="", font_size=sp(12), color=(0.86,0.15,0.15,1),
                               size_hint_y=None, height=dp(16))
        card.add_widget(self.err_label)
        main.add_widget(card)

        btn = Button(text="Valider", size_hint=(None, None), size=(dp(180), dp(46)),
                     pos_hint={"center_x": 0.5},
                     font_size=sp(15), bold=True,
                     background_color=(0.49,0.23,0.93,1), color=(1,1,1,1),
                     on_press=self.do_login)
        main.add_widget(btn)
        self.add_widget(main)

    def do_login(self, *a):
        if check_teacher_password(self.pw_input.text):
            App.get_running_app().switch("teacher_panel")
        else:
            self.err_label.text = "Mot de passe incorrect"


class DashboardScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.app = App.get_running_app()
        main = BoxLayout(orientation="vertical")
        hdr = BoxLayout(size_hint_y=None, height=dp(56), padding=[dp(12), dp(8)])
        with hdr.canvas.before:
            Color(0.12, 0.23, 0.37, 1)
            self.hdr_r = RoundedRectangle(pos=hdr.pos, size=hdr.size)
        hdr.bind(pos=lambda *a: setattr(self.hdr_r, 'pos', hdr.pos),
                 size=lambda *a: setattr(self.hdr_r, 'size', hdr.size))
        hdr.add_widget(Label(text="🏥 PédiaOnco", font_size=sp(16), bold=True, color=(1,1,1,1)))
        logout_btn = Button(text="Déconnexion", size_hint_x=None, width=dp(90),
                           font_size=sp(11), bold=True,
                           background_normal="", background_color=(0,0,0,0),
                           color=(1,1,1,1),
                           on_press=lambda x: self.app.do_logout())
        hdr.add_widget(logout_btn)
        main.add_widget(hdr)

        scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=dp(8),
                                  padding=[dp(16), dp(12), dp(16), dp(24)],
                                  size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        scroll.add_widget(self.content)
        main.add_widget(scroll)
        self.add_widget(main)

    def on_enter(self):
        self.content.clear_widgets()
        app = App.get_running_app()
        progress = get_progress(app.sid)
        sessions = get_all_sessions(app.sid)

        welcome = Card(size_hint_y=None, height=dp(60))
        welcome.add_widget(Label(text=f"👋 Bon retour, {app.sname} !",
                                 font_size=sp(16), bold=True, color=(0.1,0.23,0.36,1)))
        self.content.add_widget(welcome)

        # Progress section
        self.content.add_widget(Label(text="📊 Progression", font_size=sp(15), bold=True,
                                      color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(30),
                                      halign="left"))
        for p in progress:
            score = p["last_score"] or 0
            color = SUC if score >= 75 else WAR if score >= 50 else DAN
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(60),
                             padding=[dp(12), dp(8)])
            with card.canvas.before:
                Color(1,1,1,1)
                RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(8)])
            card.bind(pos=self._upd, size=self._upd)

            row = BoxLayout(size_hint_y=None, height=dp(20))
            row.add_widget(Label(text=f"{MOD_EMOJI.get(p['module_name'], '📖')} {p['module_name']}",
                                font_size=sp(12), bold=True, halign="left"))
            row.add_widget(Label(text=f"{p['questions_correct']}/{p['questions_answered']} | {score}%",
                                font_size=sp(11), color=(0.28,0.33,0.37,1), halign="right"))
            card.add_widget(row)

            pb = ProgressBar(max=100, value=score, size_hint_y=None, height=dp(8))
            card.add_widget(pb)
            self.content.add_widget(card)

        # Module tiles
        self.content.add_widget(Label(text="📚 Modules", font_size=sp(15), bold=True,
                                      color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(30)))
        grid = GridLayout(cols=2, spacing=dp(8), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        colors = {"Chimiothérapie": ACC, "CVC": SUC, "CCI": WAR, "Transfusion, Diabète, SNG": PUR}
        descs = {"Chimiothérapie": "Médicaments, voies, effets",
                 "CVC": "Définition, soins, complications",
                 "CCI": "Anatomie, pose, entretien",
                 "Transfusion, Diabète, SNG": "Transfusion, diabète, sonde"}

        for mod in MODULES:
            tile = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(120))
            with tile.canvas.before:
                Color(*hex_to_rgb(colors[mod]), 0.15)
                RoundedRectangle(pos=tile.pos, size=tile.size, radius=[dp(12)])
            tile.bind(pos=self._upd, size=self._upd)
            tile.bind(on_touch_down=lambda t, touch, m=mod: self._tile_tap(t, touch, m))

            tile.add_widget(Label(text=MOD_EMOJI[mod], font_size=sp(28),
                                  size_hint_y=None, height=dp(36)))
            tile.add_widget(Label(text=mod, font_size=sp(12), bold=True,
                                 color=(0.1,0.23,0.36,1),
                                 size_hint_y=None, height=dp(18)))
            tile.add_widget(Label(text=descs[mod], font_size=sp(9), color=(0.58,0.64,0.72,1),
                                 size_hint_y=None, height=dp(14)))
            grid.add_widget(tile)

        self.content.add_widget(grid)

        # Action buttons
        actions = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        exam_btn = Button(text="🎯 Examen final", font_size=sp(13), bold=True,
                         background_color=(0.49,0.23,0.93,1), color=(1,1,1,1),
                         on_press=lambda x: self.app.start_quiz("Examen final"))
        actions.add_widget(exam_btn)
        courses_btn = Button(text="📖 Cours PDF", font_size=sp(13), bold=True,
                          background_color=(0.05,0.58,0.53,1), color=(1,1,1,1),
                          on_press=lambda x: self.app.show_courses())
        actions.add_widget(courses_btn)
        self.content.add_widget(actions)

        # Games section
        self.content.add_widget(Label(text="🎮 Jeux éducatifs", font_size=sp(15), bold=True,
                                      color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(30)))
        games = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(6))
        vf_btn = Button(text="🎯 Vrai/Faux", font_size=sp(11), bold=True,
                       background_color=(0.15,0.39,0.93,1), color=(1,1,1,1),
                       on_press=lambda x: self.app.show_vf(None))
        games.add_widget(vf_btn)
        fc_btn = Button(text="🃏 Flashcards", font_size=sp(11), bold=True,
                       background_color=(0.05,0.58,0.53,1), color=(1,1,1,1),
                       on_press=lambda x: self.app.show_flashcards(None))
        games.add_widget(fc_btn)
        mt_btn = Button(text="🧩 Association", font_size=sp(11), bold=True,
                       background_color=(0.49,0.23,0.93,1), color=(1,1,1,1),
                       on_press=lambda x: self.app.show_matching(None))
        games.add_widget(mt_btn)
        self.content.add_widget(games)

    def _upd(self, inst, *a):
        pass

    def _tile_tap(self, tile, touch, mod):
        if tile.collide_point(*touch.pos):
            App.get_running_app().show_module(mod)


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))


# ─── App ───

class VFScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.module_name = ""
        self.questions = []
        self.idx = 0
        self.score = 0
        self.answered = False
        main = BoxLayout(orientation="vertical")
        self.header = Header("Vrai / Faux", "🎯", back_screen="dashboard")
        main.add_widget(self.header)
        self.prog = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(8))
        main.add_widget(self.prog)
        scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=dp(10),
                                  padding=[dp(16), dp(12), dp(16), dp(24)],
                                  size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        scroll.add_widget(self.content)
        main.add_widget(scroll)
        self.add_widget(main)

    def load(self, module_name):
        self.module_name = module_name
        self.questions = generate_vf(module_name) if module_name else generate_vf_all()
        self.idx = 0
        self.score = 0
        self.show_q()

    def show_q(self):
        self.content.clear_widgets()
        if self.idx >= len(self.questions):
            self.show_results()
            return
        q = self.questions[self.idx]
        total = len(self.questions)
        self.prog.value = (self.idx + 1) / total * 100
        self.answered = False

        self.content.add_widget(Label(text=f"Question {self.idx+1}/{total}",
                                      font_size=sp(13), bold=True,
                                      color=(0.1,0.23,0.36,1),
                                      size_hint_y=None, height=dp(22)))
        card = BoxLayout(orientation="vertical", padding=[dp(14), dp(12)],
                         size_hint_y=None)
        with card.canvas.before:
            Color(1,1,1,1)
            RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(14)])
        card.bind(pos=lambda *a: setattr(card, 'pos', card.pos),
                  size=lambda *a: setattr(card, 'size', card.size))
        card.bind(minimum_height=card.setter("height"))

        card.add_widget(Label(text=q["statement"], font_size=sp(14), bold=True,
                             text_size=(dp(320), None), size_hint_y=None, height=dp(60)))
        card.add_widget(Label(text=f"Section: {q['section']}", font_size=sp(10),
                             color=(0.58,0.64,0.72,1), size_hint_y=None, height=dp(16)))
        self._fb = Label(text="", font_size=sp(12), size_hint_y=None, height=dp(30))
        card.add_widget(self._fb)
        self.content.add_widget(card)

        btns = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(12))
        vrai_btn = Button(text="✅ VRAI", font_size=sp(16), bold=True,
                         background_color=(0.02,0.59,0.4,1), color=(1,1,1,1),
                         on_press=lambda x: self.answer(True))
        btns.add_widget(vrai_btn)
        faux_btn = Button(text="❌ FAUX", font_size=sp(16), bold=True,
                         background_color=(0.86,0.15,0.15,1), color=(1,1,1,1),
                         on_press=lambda x: self.answer(False))
        btns.add_widget(faux_btn)
        self.content.add_widget(btns)

    def answer(self, chosen):
        if self.answered:
            return
        self.answered = True
        q = self.questions[self.idx]
        correct = chosen == q["answer"]
        if correct:
            self.score += 1
            self._fb.text = f"✅ Correct !"
            self._fb.color = (0.02,0.59,0.4,1)
        else:
            ans = "VRAI" if q["answer"] else "FAUX"
            self._fb.text = f"❌ Faux. Réponse: {ans}"
            self._fb.color = (0.86,0.15,0.15,1)
        Clock.schedule_once(lambda dt: self.next_q(), 0.8)

    def next_q(self):
        self.idx += 1
        if self.idx >= len(self.questions):
            self.show_results()
        else:
            self.show_q()

    def show_results(self):
        self.content.clear_widgets()
        total = len(self.questions)
        pct = round(self.score / total * 100) if total else 0
        bar_color = (0.02,0.59,0.4,1) if pct >= 75 else (0.85,0.47,0.03,1) if pct >= 50 else (0.86,0.15,0.15,1)
        stars = 3 if pct >= 90 else 2 if pct >= 60 else 1
        msg = "Excellent !" if pct >= 90 else "Très bien !" if pct >= 75 else "Bien !" if pct >= 60 else "Révisions nécessaires."

        card = BoxLayout(orientation="vertical", padding=[dp(14), dp(12)],
                         size_hint_y=None)
        with card.canvas.before:
            Color(1,1,1,1)
            RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(14)])
        card.bind(minimum_height=card.setter("height"))
        card.add_widget(Label(text=f"{pct}%", font_size=sp(36), bold=True,
                             color=bar_color, size_hint_y=None, height=dp(40)))
        card.add_widget(Label(text=f"{self.score}/{total} bonnes réponses",
                             font_size=sp(13), color=(0.28,0.33,0.37,1),
                             size_hint_y=None, height=dp(18)))
        card.add_widget(Label(text="⭐" * stars, font_size=sp(20),
                             size_hint_y=None, height=dp(24)))
        card.add_widget(Label(text=msg, font_size=sp(14), bold=True,
                             color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(20)))
        self.content.add_widget(card)

        home_btn = Button(text="📚 Retour à l'accueil", font_size=sp(14), bold=True,
                         background_color=(0.1,0.23,0.36,1), color=(1,1,1,1),
                         size_hint=(1, None), height=dp(46),
                         on_press=lambda x: App.get_running_app().switch("dashboard"))
        self.content.add_widget(home_btn)


class FlashcardScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.module_name = ""
        self.cards = []
        self.idx = 0
        self.flipped = False
        main = BoxLayout(orientation="vertical")
        self.header = Header("Cartes éclair", "🃏", back_screen="dashboard")
        main.add_widget(self.header)
        self.prog = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(8))
        main.add_widget(self.prog)
        scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=dp(10),
                                  padding=[dp(16), dp(12), dp(16), dp(24)],
                                  size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        scroll.add_widget(self.content)
        main.add_widget(scroll)
        self.add_widget(main)

    def load(self, module_name):
        self.module_name = module_name
        self.cards = generate_flashcards(module_name) if module_name else generate_flashcards_all()
        self.idx = 0
        self.flipped = False
        self.show_card()

    def show_card(self):
        self.content.clear_widgets()
        if self.idx >= len(self.cards):
            self.show_done()
            return
        c = self.cards[self.idx]
        total = len(self.cards)
        self.prog.value = self.idx / total * 100
        self.flipped = False

        card = BoxLayout(orientation="vertical", padding=[dp(20), dp(16)],
                         size_hint_y=None)
        with card.canvas.before:
            Color(1,1,1,1)
            RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(14)])
        card.bind(minimum_height=card.setter("height"))

        card.add_widget(Label(text=f"Carte {self.idx+1}/{total}", font_size=sp(12),
                             color=(0.58,0.64,0.72,1), size_hint_y=None, height=dp(18)))
        card.add_widget(Label(text=c["term"], font_size=sp(18), bold=True,
                             color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(30),
                             text_size=(dp(300), None)))
        self._def = Label(text="", font_size=sp(13), color=(0.06,0.09,0.16,1),
                         text_size=(dp(300), None), size_hint_y=None)
        card.add_widget(self._def)
        if c.get("category"):
            card.add_widget(Label(text=c["category"], font_size=sp(10),
                                 color=(0.58,0.64,0.72,1), size_hint_y=None, height=dp(14)))
        self.content.add_widget(card)

        flip_btn = Button(text="👁 Retourner", font_size=sp(14), bold=True,
                         background_color=(0.15,0.39,0.93,1), color=(1,1,1,1),
                         size_hint=(1, None), height=dp(44),
                         on_press=self.do_flip)
        self.content.add_widget(flip_btn)

        self._action_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        known_btn = Button(text="✅ Je sais", font_size=sp(13), bold=True,
                          background_color=(0.02,0.59,0.4,1), color=(1,1,1,1),
                          on_press=lambda x: self.next_card())
        self._action_row.add_widget(known_btn)
        review_btn = Button(text="🔄 Réviser", font_size=sp(13), bold=True,
                           background_color=(0.85,0.47,0.03,1), color=(1,1,1,1),
                           on_press=lambda x: self.next_card())
        self._action_row.add_widget(review_btn)
        self._action_row.opacity = 0
        self._action_row.disabled = True
        self.content.add_widget(self._action_row)

    def do_flip(self, *a):
        if self.flipped:
            return
        self.flipped = True
        if self.idx < len(self.cards):
            self._def.text = self.cards[self.idx]["definition"]
        self._action_row.opacity = 1
        self._action_row.disabled = False

    def next_card(self):
        self.idx += 1
        self.show_card()

    def show_done(self):
        self.content.clear_widgets()
        self.content.add_widget(Label(text="🎉 Cartes terminées !",
                                     font_size=sp(22), bold=True,
                                     color=(0.1,0.23,0.36,1),
                                     size_hint_y=None, height=dp(40)))
        self.content.add_widget(Label(text=f"{len(self.cards)} cartes révisées",
                                     font_size=sp(14), color=(0.28,0.33,0.37,1),
                                     size_hint_y=None, height=dp(24)))
        home_btn = Button(text="📚 Retour à l'accueil", font_size=sp(14), bold=True,
                         background_color=(0.1,0.23,0.36,1), color=(1,1,1,1),
                         size_hint=(1, None), height=dp(46),
                         on_press=lambda x: App.get_running_app().switch("dashboard"))
        self.content.add_widget(home_btn)


class MatchingScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.module_name = ""
        self.game = None
        self.remaining = []
        self.assigned = {}
        self.selected = None
        main = BoxLayout(orientation="vertical")
        self.header = Header("Association", "🧩", back_screen="dashboard")
        main.add_widget(self.header)
        scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=dp(8),
                                  padding=[dp(16), dp(12), dp(16), dp(24)],
                                  size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        scroll.add_widget(self.content)
        main.add_widget(scroll)
        self.add_widget(main)

    def load(self, module_name):
        self.module_name = module_name
        self.game = generate_matching(module_name) if module_name else generate_matching_all()
        if not self.game:
            self.content.clear_widgets()
            self.content.add_widget(Label(text="Jeu non disponible pour ce module.",
                                         font_size=sp(14)))
            return
        self.remaining = list(self.game["items"])
        self.assigned = {cat: [] for cat in self.game["categories"]}
        self.selected = None
        self.render()

    def render(self):
        self.content.clear_widgets()
        game = self.game
        if not game:
            return

        cats_f = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(4))
        self._cat_widgets = {}
        colors = [(0.15,0.39,0.93,1), (0.02,0.59,0.4,1), (0.49,0.23,0.93,1), (0.85,0.47,0.03,1)]
        for i, cat in enumerate(game["categories"]):
            total = len([x for x in game["items"] if x["category"] == cat])
            done = len(self.assigned[cat])
            btn = Button(text=f"📁 {cat}\n({done}/{total})",
                        font_size=sp(9), bold=True,
                        background_color=colors[i % len(colors)], color=(1,1,1,1),
                        on_press=lambda x, c=cat: self.assign(c))
            self._cat_widgets[cat] = btn
            cats_f.add_widget(btn)
        self.content.add_widget(cats_f)

        for item in self.remaining:
            f_item = BoxLayout(orientation="vertical", size_hint_y=None)
            with f_item.canvas.before:
                Color(1,1,1,1)
                RoundedRectangle(pos=f_item.pos, size=f_item.size, radius=[dp(8)])
            f_item.bind(pos=self._u, size=self._u)
            border_color = (0.15,0.39,0.93,1) if self.selected == item else (0.87,0.89,0.93,1)
            lbl = Label(text=item["text"], font_size=sp(10),
                       color=(0.06,0.09,0.16,1), size_hint_y=None, height=dp(28),
                       text_size=(dp(300), None))
            f_item.add_widget(lbl)
            f_item.bind(on_touch_down=lambda t, touch, it=item: self.select_item(t, touch, it))
            self.content.add_widget(f_item)

        if not self.remaining and game:
            self.content.add_widget(Label(text="🎉 Félicitations ! Tous classés !",
                                         font_size=sp(16), bold=True,
                                         color=(0.02,0.59,0.4,1),
                                         size_hint_y=None, height=dp(40)))
            home_btn = Button(text="📚 Retour à l'accueil", font_size=sp(14), bold=True,
                             background_color=(0.1,0.23,0.36,1), color=(1,1,1,1),
                             size_hint=(1, None), height=dp(46),
                             on_press=lambda x: App.get_running_app().switch("dashboard"))
            self.content.add_widget(home_btn)

    def select_item(self, tile, touch, item):
        if tile and not tile.collide_point(*touch.pos):
            return
        self.selected = item if self.selected != item else None
        self.render()

    def assign(self, cat):
        if not self.selected:
            return
        if self.selected["category"] == cat:
            self.assigned[cat].append(self.selected)
            self.remaining.remove(self.selected)
            self.selected = None
            self.render()

    def _u(self, *a):
        pass


class PédiaOncoApp(App):
    def build(self):
        self.sid = None
        self.sname = None
        self.quiz_data = {}

        if platform == "android":
            Clock.schedule_once(lambda dt: self._android_init(), 0)

        sm = ScreenManager()
        sm.add_widget(LandingScreen(name="landing"))
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(TeacherLoginScreen(name="teacher_login"))
        sm.add_widget(DashboardScreen(name="dashboard"))
        sm.add_widget(TeacherPanelScreen(name="teacher_panel"))
        sm.add_widget(ModuleScreen(name="module"))
        sm.add_widget(QuizScreen(name="quiz"))
        sm.add_widget(ResultsScreen(name="results"))
        sm.add_widget(VFScreen(name="vf"))
        sm.add_widget(FlashcardScreen(name="flashcards"))
        sm.add_widget(MatchingScreen(name="matching"))
        self.sm = sm
        return sm

    def _android_init(self):
        try:
            from android import api_version
            Window.bind(on_keyboard=self._android_key)
        except ImportError:
            pass

    def _android_key(self, window, key, scancode, codepoint, modifier):
        if key == 27:
            sm = self.sm
            screens = sm.screen_names
            if sm.current == "landing":
                return False
            back_map = {
                "login": "landing", "teacher_login": "landing",
                "dashboard": "landing", "teacher_panel": "landing",
                "module": "dashboard", "quiz": "dashboard",
                "results": "dashboard",
            }
            dest = back_map.get(sm.current, "landing")
            self.switch(dest)
            return True
        return False

    def switch(self, name):
        self.sm.current = name
        scr = self.sm.current_screen
        if hasattr(scr, "on_enter"):
            scr.on_enter()

    def do_logout(self):
        if self.sid:
            record_logout(self.sid)
        self.sid = None
        self.sname = None
        self.switch("landing")

    def on_stop(self):
        if self.sid:
            record_logout(self.sid)

    def show_module(self, name):
        screen = self.sm.get_screen("module")
        screen.module_name = name
        screen.load()
        self.switch("module")

    def start_quiz(self, name):
        screen = self.sm.get_screen("quiz")
        screen.module_name = name
        screen.init_quiz()
        self.switch("quiz")

    def show_vf(self, module_name):
        screen = self.sm.get_screen("vf")
        screen.load(module_name)
        self.switch("vf")

    def show_flashcards(self, module_name):
        screen = self.sm.get_screen("flashcards")
        screen.load(module_name)
        self.switch("flashcards")

    def show_matching(self, module_name):
        screen = self.sm.get_screen("matching")
        screen.load(module_name)
        self.switch("matching")

    def show_courses(self):
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        courses = get_courses()
        if not courses:
            popup = Popup(title="Cours", content=Label(text="Aucun cours disponible."),
                         size_hint=(0.8, 0.4))
            popup.open()
            return
        content = BoxLayout(orientation="vertical", spacing=dp(4), padding=dp(8))
        for c in courses:
            row = BoxLayout(size_hint_y=None, height=dp(36))
            row.add_widget(Label(text=f"📄 {c['title']}"))
            content.add_widget(row)
        scroll = ScrollView()
        scroll.add_widget(content)
        popup = Popup(title="📖 Cours disponibles", content=scroll,
                     size_hint=(0.9, 0.7))
        popup.open()


class TeacherPanelScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._view_mode = "students"
        main = BoxLayout(orientation="vertical")
        hdr = BoxLayout(size_hint_y=None, height=dp(56), padding=[dp(12), dp(8)])
        with hdr.canvas.before:
            Color(0.12, 0.23, 0.37, 1)
            RoundedRectangle(pos=hdr.pos, size=hdr.size)
        hdr.bind(pos=lambda *a: None, size=lambda *a: None)
        hdr.add_widget(Label(text="👨‍🏫 Espace enseignant", font_size=sp(16), bold=True, color=(1,1,1,1)))
        back_btn = Button(text="←", size_hint_x=None, width=dp(44),
                         font_size=sp(18), background_normal="",
                         background_color=(0,0,0,0), color=(1,1,1,1),
                         on_press=lambda x: App.get_running_app().switch("landing"))
        hdr.add_widget(back_btn, index=0)
        main.add_widget(hdr)

        # Tab bar
        self.tab_bar = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(0))
        self._btn_students = Button(text="👤 Étudiants", font_size=sp(12), bold=True,
                                    background_color=(0.12,0.23,0.37,1), color=(1,1,1,1),
                                    on_press=lambda x: self._switch_view("students"))
        self.tab_bar.add_widget(self._btn_students)
        self._btn_maps = Button(text="🗺️ Cartes", font_size=sp(12), bold=True,
                               background_color="transparent", color=(0.12,0.23,0.37,1),
                               border=(2,2,2,2),
                               on_press=lambda x: self._switch_view("maps"))
        self.tab_bar.add_widget(self._btn_maps)
        main.add_widget(self.tab_bar)

        scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=dp(8),
                                  padding=[dp(16), dp(12), dp(16), dp(24)],
                                  size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        scroll.add_widget(self.content)
        main.add_widget(scroll)
        self.add_widget(main)

    def on_enter(self):
        if self._view_mode == "students":
            self._show_students()
        else:
            self._show_concept_maps()

    def _switch_view(self, mode):
        self._view_mode = mode
        if mode == "students":
            self._btn_students.background_color = (0.12,0.23,0.37,1)
            self._btn_students.color = (1,1,1,1)
            self._btn_maps.background_color = "transparent"
            self._btn_maps.color = (0.12,0.23,0.37,1)
        else:
            self._btn_maps.background_color = (0.12,0.23,0.37,1)
            self._btn_maps.color = (1,1,1,1)
            self._btn_students.background_color = "transparent"
            self._btn_students.color = (0.12,0.23,0.37,1)
        self.on_enter()

    def _show_students(self):
        self.content.clear_widgets()
        students = get_all_students()
        self.content.add_widget(Label(text=f"📋 {len(students)} étudiant(s) inscrit(s)",
                                     font_size=sp(15), bold=True, color=(0.1,0.23,0.36,1),
                                     size_hint_y=None, height=dp(28)))

        for s in students:
            card = BoxLayout(orientation="vertical", size_hint_y=None, padding=[dp(10), dp(6)])
            with card.canvas.before:
                Color(1,1,1,1)
                RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(8)])
            card.bind(pos=self._u, size=self._u)
            card.add_widget(Label(text=f"👤 {s['name']}", font_size=sp(13), bold=True,
                                 color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(18)))
            card.add_widget(Label(text=f"Quiz: {s['quiz_count']} | {s['modules_attempted']} modules",
                                 font_size=sp(11), color=(0.28,0.33,0.37,1),
                                 size_hint_y=None, height=dp(16)))
            progress, sessions = get_student_details(s["id"])
            details_btn = Button(text="Détails", size_hint=(1, None), height=dp(28),
                                font_size=sp(11), bold=True,
                                background_color=(0.15,0.39,0.93,1), color=(1,1,1,1),
                                on_press=lambda x, p=progress, ses=sessions, n=s["name"]: \
                                    self.show_details(n, p, ses))
            card.add_widget(details_btn)
            self.content.add_widget(card)

    def _show_concept_maps(self):
        self.content.clear_widgets()
        import json

        # Create form card
        form_card = BoxLayout(orientation="vertical", size_hint_y=None, padding=[dp(14), dp(12)])
        with form_card.canvas.before:
            Color(1,1,1,1)
            self._fm_cr = RoundedRectangle(pos=form_card.pos, size=form_card.size, radius=[dp(14)])
        form_card.bind(pos=lambda *a: setattr(self._fm_cr, 'pos', form_card.pos),
                       size=lambda *a: setattr(self._fm_cr, 'size', form_card.size))
        form_card.bind(minimum_height=form_card.setter("height"))

        form_card.add_widget(Label(text="🗺️ Ajouter une carte conceptuelle",
                                   font_size=sp(14), bold=True, color=(0.1,0.23,0.36,1),
                                   size_hint_y=None, height=dp(22)))

        form_card.add_widget(Label(text="Nom du module:", font_size=sp(11), bold=True,
                                   color=(0.28,0.33,0.37,1), size_hint_y=None, height=dp(16),
                                   halign="left"))
        self._cm_name = TextInput(hint_text="ex: Chimiothérapie", font_size=sp(13),
                                  size_hint_y=None, height=dp(36), multiline=False)
        form_card.add_widget(self._cm_name)

        row1 = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(8))
        row1.add_widget(Label(text="Emoji:", font_size=sp(11), bold=True,
                              color=(0.28,0.33,0.37,1), size_hint_x=0.3))
        self._cm_emoji = TextInput(text="📚", font_size=sp(13), multiline=False,
                                   size_hint_x=0.3, size_hint_y=None, height=dp(36))
        row1.add_widget(self._cm_emoji)
        row1.add_widget(Label(text="Couleur:", font_size=sp(11), bold=True,
                              color=(0.28,0.33,0.37,1), size_hint_x=0.2))
        self._cm_color = TextInput(text="#2563EB", font_size=sp(13), multiline=False,
                                   size_hint_x=0.2, size_hint_y=None, height=dp(36))
        row1.add_widget(self._cm_color)
        form_card.add_widget(row1)

        form_card.add_widget(Label(text="JSON des nœuds:", font_size=sp(11), bold=True,
                                   color=(0.28,0.33,0.37,1), size_hint_y=None, height=dp(16),
                                   halign="left"))
        self._cm_nodes = TextInput(font_size=sp(10), size_hint_y=None, height=dp(120),
                                   multiline=True)
        self._cm_nodes.text = """[
  {"label": "Concept 1", "color": "#3B82F6", "icon": "📌", "items": ["Point clé 1", "Point clé 2"], "details": "Description..."},
  {"label": "Concept 2", "color": "#059669", "icon": "💡", "items": ["Point clé 1"], "details": "Description..."}
]"""
        form_card.add_widget(self._cm_nodes)

        self._cm_err = Label(text="", font_size=sp(11), color=(0.86,0.15,0.15,1),
                             size_hint_y=None, height=dp(16))
        form_card.add_widget(self._cm_err)
        self._cm_ok = Label(text="", font_size=sp(11), color=(0.02,0.59,0.4,1),
                            size_hint_y=None, height=dp(16))
        form_card.add_widget(self._cm_ok)

        save_btn = Button(text="💾 Enregistrer", font_size=sp(13), bold=True,
                         size_hint=(1, None), height=dp(40),
                         background_color=(0.02,0.59,0.4,1), color=(1,1,1,1),
                         on_press=self._do_save_cm)
        form_card.add_widget(save_btn)
        self.content.add_widget(form_card)

        # List existing maps
        self._cm_list = BoxLayout(orientation="vertical", spacing=dp(4), size_hint_y=None)
        self._cm_list.bind(minimum_height=self._cm_list.setter("height"))
        self.content.add_widget(Label(text="📋 Cartes existantes", font_size=sp(14), bold=True,
                                      color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(24)))
        self.content.add_widget(self._cm_list)
        self._refresh_cm_list()

    def _do_save_cm(self, *a):
        import json
        name = self._cm_name.text.strip()
        if not name:
            self._cm_err.text = "Nom du module requis"
            return
        try:
            nodes = json.loads(self._cm_nodes.text.strip())
            if not isinstance(nodes, list):
                raise ValueError
        except:
            self._cm_err.text = "JSON invalide"
            return
        save_concept_map(name, name, self._cm_emoji.text.strip(),
                        self._cm_color.text.strip(), json.dumps(nodes, ensure_ascii=False))
        self._cm_err.text = ""
        self._cm_ok.text = "✅ Carte enregistrée !"
        self._refresh_cm_list()

    def _refresh_cm_list(self):
        import json
        self._cm_list.clear_widgets()
        maps = get_teacher_concept_maps()
        if not maps:
            self._cm_list.add_widget(Label(text="Aucune carte créée.",
                                          font_size=sp(12), color=(0.58,0.64,0.72,1),
                                          size_hint_y=None, height=dp(20)))
            return
        for m in maps:
            card = BoxLayout(orientation="vertical", size_hint_y=None, padding=[dp(10), dp(6)])
            with card.canvas.before:
                Color(1,1,1,1)
                RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(8)])
            card.bind(pos=self._u, size=self._u)
            ncount = len(json.loads(m.get('nodes_data', '[]')))
            card.add_widget(Label(text=f"{m.get('emoji', '📚')} {m['title']}",
                                 font_size=sp(13), bold=True,
                                 color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(18)))
            card.add_widget(Label(text=f"Module: {m['module_name']}  |  {ncount} nœuds",
                                 font_size=sp(10), color=(0.28,0.33,0.37,1),
                                 size_hint_y=None, height=dp(14)))
            row = BoxLayout(size_hint_y=None, height=dp(32), spacing=dp(8))
            del_btn = Button(text="🗑 Supprimer", font_size=sp(10), bold=True,
                            background_color=(0.86,0.15,0.15,1), color=(1,1,1,1),
                            size_hint=(0.4, None), height=dp(28),
                            on_press=lambda x, mid=m["id"]: self._delete_cm(mid))
            row.add_widget(del_btn)
            card.add_widget(row)
            self._cm_list.add_widget(card)

    def _delete_cm(self, cmid):
        delete_concept_map(cmid)
        self._refresh_cm_list()

    def show_details(self, name, progress, sessions):
        content = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        content.add_widget(Label(text=f"🎓 {name}", font_size=sp(15), bold=True,
                                size_hint_y=None, height=dp(24)))
        for p in progress:
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(44))
            with card.canvas.before:
                Color(1,1,1,1)
                RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(6)])
            card.bind(pos=self._u, size=self._u)
            card.add_widget(Label(text=f"{p['module_name']} : {p['questions_correct']}/{p['questions_answered']} ({p['last_score'] or 0}%)",
                                 font_size=sp(12)))
            content.add_widget(card)

        if sessions:
            content.add_widget(Label(text="Dernières sessions", font_size=sp(13), bold=True,
                                    size_hint_y=None, height=dp(22)))
            for s in sessions[:5]:
                content.add_widget(Label(text=f"{s['module_name']} — {s['score']}/{s['total']}",
                                        font_size=sp(11), size_hint_y=None, height=dp(18)))
        scroll = ScrollView()
        scroll.add_widget(content)
        popup = Popup(title="Détails", content=scroll, size_hint=(0.9, 0.7))
        popup.open()

    def _u(self, *a):
        pass


class ModuleScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.module_name = ""
        main = BoxLayout(orientation="vertical")
        self.header = Header("Module", "📖", back_screen="dashboard")
        main.add_widget(self.header)
        scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=dp(8),
                                  padding=[dp(16), dp(12), dp(16), dp(24)],
                                  size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        scroll.add_widget(self.content)
        main.add_widget(scroll)
        self.add_widget(main)

    def load(self):
        self._sections = get_module_sections(self.module_name)
        self._cm_data = None
        try:
            from concept_maps.data import get_data
            self._cm_data = get_data(self.module_name)
        except:
            pass

        title = self._sections[0]
        self.header.clear_widgets()
        back = Button(text="←", size_hint_x=None, width=dp(44),
                     font_size=sp(18), background_normal="",
                     background_color=(0,0,0,0), color=(1,1,1,1),
                     on_press=lambda x: App.get_running_app().switch("dashboard"))
        self.header.add_widget(back)
        self.header.add_widget(Label(text=f"{MOD_EMOJI.get(self.module_name, '📖')} {title}",
                                     font_size=sp(14), bold=True, color=(1,1,1,1)))

        self.content.clear_widgets()

        toggle = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(8))
        self._btn_course = Button(text="📖 Cours", font_size=sp(11), bold=True,
                                 background_color=(0.12,0.23,0.37,1), color=(1,1,1,1),
                                 on_press=lambda x: self._show_course_view())
        toggle.add_widget(self._btn_course)
        self._btn_map = Button(text="🗺️ Carte", font_size=sp(11), bold=True,
                              background_color="transparent", color=(0.12,0.23,0.37,1),
                              border=(2,2,2,2),
                              on_press=lambda x: self._show_map_view())
        toggle.add_widget(self._btn_map)
        self.content.add_widget(toggle)

        self._view_container = BoxLayout(orientation="vertical", size_hint_y=None)
        self._view_container.bind(minimum_height=self._view_container.setter("height"))
        self.content.add_widget(self._view_container)

        self._show_course_view()

        btm_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(4))
        qbtn = Button(text="✅ Quiz", font_size=sp(10), bold=True,
                     background_color=(0.02,0.59,0.4,1), color=(1,1,1,1),
                     on_press=lambda x: App.get_running_app().start_quiz(self.module_name))
        btm_row.add_widget(qbtn)
        vf_btn = Button(text="🎯 V/F", font_size=sp(10), bold=True,
                       background_color=(0.15,0.39,0.93,1), color=(1,1,1,1),
                       on_press=lambda x: App.get_running_app().show_vf(self.module_name))
        btm_row.add_widget(vf_btn)
        fc_btn = Button(text="🃏 Flash", font_size=sp(10), bold=True,
                       background_color=(0.05,0.58,0.53,1), color=(1,1,1,1),
                       on_press=lambda x: App.get_running_app().show_flashcards(self.module_name))
        btm_row.add_widget(fc_btn)
        mt_btn = Button(text="🧩 Assoc", font_size=sp(10), bold=True,
                       background_color=(0.49,0.23,0.93,1), color=(1,1,1,1),
                       on_press=lambda x: App.get_running_app().show_matching(self.module_name))
        btm_row.add_widget(mt_btn)
        self.content.add_widget(btm_row)

    def _show_course_view(self):
        self._view_container.clear_widgets()
        self._btn_course.background_color = (0.12,0.23,0.37,1)
        self._btn_course.color = (1,1,1,1)
        self._btn_map.background_color = "transparent"
        self._btn_map.color = (0.12,0.23,0.37,1)

        sections = self._sections[1] if isinstance(self._sections, tuple) else []
        for sec in sections:
            card = Card(size_hint_y=None)
            card.add_widget(Label(text=sec["title"], font_size=sp(14), bold=True,
                                 color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(20)))
            for typ, text in sec["content"]:
                if typ == "h4":
                    card.add_widget(Label(text=text, font_size=sp(12), bold=True,
                                         color=(0.1,0.23,0.36,1),
                                         size_hint_y=None, height=dp(16)))
                elif typ == "p":
                    card.add_widget(Label(text=text, font_size=sp(11),
                                         color=(0.06,0.09,0.16,1),
                                         size_hint_y=None, height=dp(36),
                                         text_size=(dp(300), None)))
                elif typ == "li":
                    card.add_widget(Label(text=f"  • {text}", font_size=sp(10),
                                         color=(0.28,0.33,0.37,1),
                                         size_hint_y=None, height=dp(20),
                                         text_size=(dp(300), None)))
            self._view_container.add_widget(card)

    def _show_map_view(self):
        self._view_container.clear_widgets()
        self._btn_map.background_color = (0.12,0.23,0.37,1)
        self._btn_map.color = (1,1,1,1)
        self._btn_course.background_color = "transparent"
        self._btn_course.color = (0.12,0.23,0.37,1)

        if not self._cm_data or not self._cm_data.get("nodes"):
            self._view_container.add_widget(Label(text="Carte non disponible",
                                        font_size=sp(14), color=(0.58,0.64,0.72,1),
                                        size_hint_y=None, height=dp(40)))
            return

        for node in self._cm_data["nodes"]:
            card = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(0))
            accent = BoxLayout(size_hint_x=None, width=dp(6))
            with accent.canvas.before:
                Color(*hex_to_rgb(node["color"]), 1)
                Rectangle(pos=accent.pos, size=accent.size)
            accent.bind(pos=lambda *a: None, size=lambda *a: None)
            card.add_widget(accent)

            body = BoxLayout(orientation="vertical", padding=[dp(8), dp(2)])
            row = BoxLayout(size_hint_y=None, height=dp(22))
            lbl = Label(text=f"{node.get('icon', '')} {node['label']}",
                       font_size=sp(12), bold=True, color=node["color"],
                       size_hint_x=0.6, halign="left")
            row.add_widget(lbl)
            dt_btn = Button(text="details →", font_size=sp(9), bold=True,
                           size_hint_x=0.4, background_color=node["color"], color=(1,1,1,1),
                           on_press=lambda x, n=node: self._open_node_detail(None, None, n))
            row.add_widget(dt_btn)
            body.add_widget(row)

            kw_row = BoxLayout(size_hint_y=None, height=dp(20), spacing=dp(4))
            for ii, item in enumerate(node["items"][:4]):
                kw = item.split(":")[0].split("(")[0].split("—")[0].strip()[:15]
                tag = Button(text=kw, font_size=sp(7), bold=True,
                           size_hint=(None, None), size=(len(kw)*7+12, dp(18)),
                           background_color=node["color"], color=(1,1,1,1),
                           on_press=lambda x, n=node, iid=ii: self._open_item_detail(n, iid))
                kw_row.add_widget(tag)
            body.add_widget(kw_row)
            card.add_widget(body)
            card.bind(on_touch_down=lambda t, touch, n=node: self._open_node_detail(t, touch, n))
            self._view_container.add_widget(card)

    def _show_concept_map(self):
        from concept_maps.data import get_data
        data = get_data(self.module_name)
        if not data:
            return
        content = BoxLayout(orientation="vertical", spacing=dp(4), padding=dp(4))
        scroll = ScrollView()
        card_list = BoxLayout(orientation="vertical", spacing=dp(6),
                               size_hint_y=None, padding=[dp(4), dp(4)])
        card_list.bind(minimum_height=card_list.setter("height"))
        for node in data["nodes"]:
            card = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(0))
            accent = BoxLayout(size_hint_x=None, width=dp(6))
            with accent.canvas.before:
                Color(*hex_to_rgb(node["color"]), 1)
                Rectangle(pos=accent.pos, size=accent.size)
            accent.bind(pos=lambda *a: None, size=lambda *a: None)
            card.add_widget(accent)

            body = BoxLayout(orientation="vertical", padding=[dp(8), dp(4)])
            row = BoxLayout(size_hint_y=None, height=dp(26))
            lbl = Label(text=f"{node.get('icon', '')} {node['label']}",
                       font_size=sp(12), bold=True, color=node["color"],
                       size_hint_x=0.6, halign="left")
            row.add_widget(lbl)
            detail_btn = Button(text="Details →", font_size=sp(9), bold=True,
                               size_hint_x=0.4,
                               background_color=node["color"], color=(1,1,1,1),
                               on_press=lambda x, n=node: self._open_node_detail(None, None, n))
            row.add_widget(detail_btn)
            body.add_widget(row)

            kw_row = BoxLayout(size_hint_y=None, height=dp(22), spacing=dp(4))
            for ii, item in enumerate(node["items"][:4]):
                kw = item.split(":")[0].split("(")[0].split("—")[0].strip()[:15]
                tag = Button(text=kw, font_size=sp(7), bold=True,
                           size_hint=(None, None), size=(len(kw)*7+12, dp(18)),
                           background_color=node["color"], color=(1,1,1,1),
                           on_press=lambda x, n=node, iid=ii: self._open_item_detail(n, iid))
                kw_row.add_widget(tag)
            body.add_widget(kw_row)
            card.add_widget(body)
            card.bind(on_touch_down=lambda t, touch, n=node: self._open_node_detail(t, touch, n))
            card_list.add_widget(card)

        scroll.add_widget(card_list)
        content.add_widget(scroll)
        close_btn = Button(text="Fermer", size_hint=(1, None), height=dp(44),
                          font_size=sp(14), bold=True,
                          background_color=(0.1,0.23,0.36,1), color=(1,1,1,1),
                          on_press=lambda x: popup.dismiss())
        content.add_widget(close_btn)
        popup = Popup(title=f"🗺️ {data['title']}",
                     content=content, size_hint=(0.95, 0.9))
        popup.open()

    def _open_item_detail(self, node, item_idx):
        content = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        scroll = ScrollView()
        inner = BoxLayout(orientation="vertical", spacing=dp(8),
                          size_hint_y=None, padding=[dp(4), dp(4)])
        inner.bind(minimum_height=inner.setter("height"))

        inner.add_widget(Label(text=f"📖 {node['label']} — {(node['items'][item_idx]).split(':')[0].split('(')[0].strip()[:25]}",
                              font_size=sp(14), bold=True,
                              color=node["color"],
                              size_hint_y=None, height=dp(24)))
        inner.add_widget(Label(text=node.get("details", ""),
                              font_size=sp(11), color=(0.06,0.09,0.16,1),
                              text_size=(dp(280), None),
                              size_hint_y=None))

        inner.add_widget(Label(text="📌 Points clés", font_size=sp(12), bold=True,
                              color=(0.49,0.23,0.93,1),
                              size_hint_y=None, height=dp(20)))
        for i, item in enumerate(node["items"]):
            prefix = "▶" if i == item_idx else "•"
            clr = node["color"] if i == item_idx else (0.28,0.33,0.37,1)
            inner.add_widget(Label(text=f"  {prefix} {item}", font_size=sp(10),
                                  color=clr, bold=(i == item_idx),
                                  text_size=(dp(270), None),
                                  size_hint_y=None))

        scroll.add_widget(inner)
        content.add_widget(scroll)
        close_btn = Button(text="Fermer", size_hint=(1, None), height=dp(40),
                          font_size=sp(13), bold=True,
                          background_color=node["color"], color=(1,1,1,1),
                          on_press=lambda x: detail_popup.dismiss())
        content.add_widget(close_btn)
        detail_popup = Popup(title=f"{node.get('icon', '')} {node['label']}",
                           content=content, size_hint=(0.9, 0.85))
        detail_popup.open()

    def _open_node_detail(self, tile, touch, node):
        if tile and touch and not tile.collide_point(*touch.pos):
            return
        content = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        scroll = ScrollView()
        inner = BoxLayout(orientation="vertical", spacing=dp(8),
                          size_hint_y=None, padding=[dp(4), dp(4)])
        inner.bind(minimum_height=inner.setter("height"))

        with inner.canvas.before:
            Color(1,1,1,1)
            RoundedRectangle(pos=inner.pos, size=inner.size, radius=[dp(12)])
        inner.bind(pos=lambda *a: None, size=lambda *a: None)

        inner.add_widget(Label(text=f"📖 {node['label']}",
                              font_size=sp(15), bold=True,
                              color=node["color"],
                              size_hint_y=None, height=dp(24)))
        inner.add_widget(Label(text=node.get("details", ""),
                              font_size=sp(11), color=(0.06,0.09,0.16,1),
                              text_size=(dp(280), None),
                              size_hint_y=None))

        inner.add_widget(Label(text="📌 Points clés", font_size=sp(12), bold=True,
                              color=(0.49,0.23,0.93,1),
                              size_hint_y=None, height=dp(20)))
        for item in node["items"]:
            inner.add_widget(Label(text=f"  • {item}", font_size=sp(10),
                                  color=(0.28,0.33,0.37,1),
                                  text_size=(dp(270), None),
                                  size_hint_y=None))

        scroll.add_widget(inner)
        content.add_widget(scroll)
        close_btn = Button(text="Fermer", size_hint=(1, None), height=dp(40),
                          font_size=sp(13), bold=True,
                          background_color=node["color"], color=(1,1,1,1),
                          on_press=lambda x: detail_popup.dismiss())
        content.add_widget(close_btn)
        detail_popup = Popup(title=f"{node.get('icon', '')} {node['label']}",
                           content=content, size_hint=(0.9, 0.85))
        detail_popup.open()


class QuizScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.module_name = ""
        self.questions = []
        self.idx = 0
        self.score = 0
        self.answers = []
        self.wrong = []
        self.answered = False

        main = BoxLayout(orientation="vertical")
        self.header = Header("Quiz", "📝", back_screen="dashboard")
        main.add_widget(self.header)

        self.prog_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(8))
        main.add_widget(self.prog_bar)

        scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=dp(10),
                                  padding=[dp(16), dp(12), dp(16), dp(24)],
                                  size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        scroll.add_widget(self.content)
        main.add_widget(scroll)
        self.add_widget(main)

    def init_quiz(self):
        if self.module_name == "Examen final":
            all_qs = []
            for m in MODULES:
                all_qs.extend(load_questions(m))
            random.shuffle(all_qs)
            self.questions = all_qs[:20]
        else:
            self.questions = get_quiz(self.module_name, shuffle=True)
        self.idx = 0
        self.score = 0
        self.answers = []
        self.wrong = []
        self.show_q()

    def show_q(self):
        self.content.clear_widgets()
        if self.idx >= len(self.questions):
            self.show_results()
            return
        q = self.questions[self.idx]
        total = len(self.questions)
        self.prog_bar.value = (self.idx + 1) / total * 100
        self.answered = False

        self.content.add_widget(Label(text=f"Question {self.idx+1}/{total}",
                                     font_size=sp(13), bold=True,
                                     color=(0.1,0.23,0.36,1),
                                     size_hint_y=None, height=dp(22)))
        self.content.add_widget(Label(text=q["question"], font_size=sp(14),
                                     bold=True, color=(0.06,0.09,0.16,1),
                                     text_size=(dp(320), None),
                                     size_hint_y=None, height=dp(50)))

        for j in range(4):
            btn = Button(text=f"  {chr(65+j)}.  {q['options'][j]}",
                        size_hint_y=None, height=dp(48),
                        font_size=sp(12),
                        background_normal="",
                        background_color=(1,1,1,1), color=(0.06,0.09,0.16,1),
                        border=(2,2,2,2),
                        on_press=lambda x, c=j: self.select(c))
            with btn.canvas.before:
                Color(0.87,0.89,0.93,1)
                self._br = RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(10)])
            btn.bind(pos=lambda *a: None, size=lambda *a: None)
            self.content.add_widget(btn)

    def select(self, j):
        if self.answered:
            return
        self.answered = True
        q = self.questions[self.idx]
        correct = q["correct"]
        is_correct = j == correct
        self.answers.append({"idx": self.idx, "chosen": j, "correct": correct, "is_correct": is_correct})
        if is_correct:
            self.score += 1
        else:
            if self.idx not in self.wrong:
                self.wrong.append(self.idx)

        last = self.idx >= len(self.questions) - 1
        if last:
            self.show_results()
        else:
            self.idx += 1
            Clock.schedule_once(lambda dt: self.show_q(), 0.3)

    def show_results(self):
        total = len(self.questions)
        pct = round(self.score / total * 100) if total else 0
        app = App.get_running_app()
        if app.sid and self.module_name:
            save_quiz_session(app.sid, self.module_name, self.score, total,
                              json.dumps([{"q": i} for i in range(total)]))
            update_progress(app.sid, self.module_name, self.score, total)

        screen = app.sm.get_screen("results")
        screen.set_data(self.questions, self.answers, self.score, total, pct, self.wrong, self.module_name)
        app.switch("results")


class ResultsScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        main = BoxLayout(orientation="vertical")
        main.add_widget(Header("Résultats", "📊", back_screen="dashboard"))
        scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", spacing=dp(8),
                                  padding=[dp(16), dp(12), dp(16), dp(24)],
                                  size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        scroll.add_widget(self.content)
        main.add_widget(scroll)
        self.add_widget(main)

    def set_data(self, questions, answers, score, total, pct, wrong, module_name):
        self.content.clear_widgets()
        bar_color = SUC if pct >= 75 else WAR if pct >= 50 else DAN
        stars = 3 if pct >= 90 else 2 if pct >= 60 else 1
        msg = "Excellent !" if pct >= 90 else "Très bien !" if pct >= 75 else "Bien !" if pct >= 60 else "Des révisions sont nécessaires."

        card = Card(size_hint_y=None)
        card.add_widget(Label(text=f"{pct}%", font_size=sp(36), bold=True,
                             color=bar_color, size_hint_y=None, height=dp(40)))
        card.add_widget(Label(text=f"{score}/{total} bonnes réponses", font_size=sp(13),
                             color=(0.28,0.33,0.37,1), size_hint_y=None, height=dp(18)))
        card.add_widget(Label(text="⭐" * stars, font_size=sp(20), size_hint_y=None, height=dp(24)))
        card.add_widget(Label(text=msg, font_size=sp(14), bold=True, color=(0.1,0.23,0.36,1),
                             size_hint_y=None, height=dp(20)))
        self.content.add_widget(card)

        self.content.add_widget(Label(text="📋 Détail des questions", font_size=sp(14), bold=True,
                                      color=(0.1,0.23,0.36,1), size_hint_y=None, height=dp(24)))

        for a in answers:
            q = questions[a["idx"]]
            card = Card(size_hint_y=None)
            icon = "✅" if a["is_correct"] else "❌"
            clr = SUC if a["is_correct"] else DAN
            card.add_widget(Label(text=f"{icon} Q{a['idx']+1} — {q['question']}",
                                 font_size=sp(11), color=clr,
                                 text_size=(dp(300), None), size_hint_y=None, height=dp(24)))
            card.add_widget(Label(text=f"Votre réponse : {chr(65+a['chosen'])}. {q['options'][a['chosen']]}",
                                 font_size=sp(10), color=(0.28,0.33,0.37,1),
                                 size_hint_y=None, height=dp(16)))
            if not a["is_correct"]:
                card.add_widget(Label(text=f"Bonne réponse : {chr(65+a['correct'])}. {q['options'][a['correct']]}",
                                     font_size=sp(10), color=SUC,
                                     size_hint_y=None, height=dp(16)))
            card.add_widget(Label(text=q.get("explanation", ""), font_size=sp(9),
                                 color=(0.58,0.64,0.72,1),
                                 size_hint_y=None, height=dp(16)))
            self.content.add_widget(card)

        home_btn = Button(text="📚 Retour à l'accueil", size_hint=(1, None), height=dp(46),
                         font_size=sp(14), bold=True,
                         background_color=(0.1,0.23,0.36,1), color=(1,1,1,1),
                         on_press=lambda x: App.get_running_app().switch("dashboard"))
        self.content.add_widget(home_btn)


if __name__ == "__main__":
    PédiaOncoApp().run()
