import os
import json
import random
import subprocess
from datetime import datetime

import customtkinter as ctk
from PIL import Image
from tkinter import filedialog, messagebox

from database import (
    init_db, get_or_create_student, get_progress, update_progress, get_all_sessions,
    get_student_name, get_all_students, get_student_details,
    add_course, get_courses, delete_course, init_courses_table, save_quiz_session,
    check_teacher_password,
    mark_attendance, get_attendance_for_date, get_student_attendance_summary,
    get_all_attendance_summary, get_attendance_dates,
    record_login, record_logout, get_logs_for_date, get_logs_for_student,
    get_log_summary, get_log_dates,
    create_student_with_password, set_student_password, verify_student_password,
    delete_student, clear_all_history,
)
from quiz.engine import get_quiz, load_questions, add_question, delete_question
from report import generate_report
from jeux import generate_vf, generate_vf_all, generate_flashcards, generate_flashcards_all, generate_matching, generate_matching_all

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

BASE = os.path.dirname(__file__)
ASSETS = os.path.join(BASE, "assets")
COURSES_DIR = os.path.join(ASSETS, "cours")

MODULES_ORDER = ["Chimiothérapie", "CVC", "CCI", "Transfusion, Diabète, SNG"]
MODULE_EMOJI = {"Chimiothérapie": "\U0001f48a", "CVC": "\U0001fa79", "CCI": "\U0001f489", "Transfusion, Diabète, SNG": "\U0001f489"}
MODULE_IMPORT = {"Chimiothérapie": "chimio", "CVC": "cvc", "CCI": "cci", "Transfusion, Diabète, SNG": "transfusion_diabete_sng"}

COLORS = {
    "card_bg": "#FFFFFF", "card_border": "#DEE5ED",
    "primary": "#1A3A5C", "primary_light": "#E8F0FE",
    "accent": "#2563EB", "accent_light": "#DBEAFE",
    "success": "#059669", "success_bg": "#D1FAE5",
    "danger": "#DC2626", "danger_bg": "#FEE2E2",
    "warning": "#D97706", "warning_bg": "#FEF3C7",
    "purple": "#7C3AED", "purple_bg": "#EDE9FE",
    "teal": "#0D9488", "teal_bg": "#CCFBF1",
    "text": "#0F172A", "text_sec": "#475569",
    "text_muted": "#94A3B8", "bg": "#F1F5F9",
    "header_bg": "linear-gradient(135deg, #1E3A5F 0%, #2563EB 100%)",
}


class PédiaOncoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        init_db()
        os.makedirs(COURSES_DIR, exist_ok=True)

        self.title("PédiaOnco — Apprentissage soins pédiatriques")
        self.geometry("920x700")
        self.minsize(740, 580)

        self.student_id = None
        self.student_name = None

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.main_frame = ctk.CTkFrame(self, fg_color=COLORS["bg"])
        self.main_frame.grid(row=0, column=0, sticky="nsew")
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.show_landing()

    def on_close(self):
        if self.student_id:
            record_logout(self.student_id)
        self.destroy()

    def clear_main(self):
        for w in self.main_frame.winfo_children():
            w.destroy()

    def _make_header(self, parent, title, emoji, back_cmd):
        hf = ctk.CTkFrame(parent, fg_color=COLORS["primary"], corner_radius=14, height=64)
        hf.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        hf.grid_propagate(False)
        hf.grid_columnconfigure(1, weight=1)
        ctk.CTkButton(hf, text="← Retour", command=back_cmd,
                      fg_color="transparent", text_color="#FFFFFF",
                      border_width=2, border_color="#FFFFFF",
                      font=ctk.CTkFont(size=12, weight="bold"),
                      width=90, height=30, corner_radius=15,
                      hover_color="#2A5A8C"
                      ).grid(row=0, column=0, padx=(14, 0))
        ctk.CTkLabel(hf, text=f"{emoji}  {title}",
                     font=ctk.CTkFont(size=18, weight="bold"),
                     text_color="#FFFFFF").grid(row=0, column=1, padx=10)
        return hf

    # ─────────────────────── LANDING ───────────────────────

    def show_landing(self):
        self.clear_main()
        f = self.main_frame

        # Gradient header bar
        header = ctk.CTkFrame(f, fg_color=COLORS["primary"], height=180, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        ctk.CTkLabel(header, text="🏥", font=ctk.CTkFont(size=48)).pack(pady=(20, 0))
        ctk.CTkLabel(header, text="PédiaOnco",
                     font=ctk.CTkFont(size=34, weight="bold"),
                     text_color="#FFFFFF").pack()
        ctk.CTkLabel(header, text="Apprentissage — Soins pédiatriques en oncologie",
                     font=ctk.CTkFont(size=13),
                     text_color="#B8D4FE").pack()

        # Content area
        content = ctk.CTkFrame(f, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew", padx=40, pady=30)
        content.grid_columnconfigure((0, 1), weight=1, uniform="role")
        f.grid_rowconfigure(1, weight=1)
        f.grid_columnconfigure(0, weight=1)

        # Student card
        student_card = ctk.CTkFrame(content, fg_color=COLORS["card_bg"],
                                    corner_radius=20, border_width=0,
                                    cursor="hand2")
        student_card.grid(row=0, column=0, padx=12, pady=10, sticky="nsew")
        student_card.grid_columnconfigure(0, weight=1)
        # Top accent stripe
        stripe = ctk.CTkFrame(student_card, fg_color=COLORS["accent"], height=6, corner_radius=0)
        stripe.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(student_card, text="🎓", font=ctk.CTkFont(size=64)).grid(row=1, column=0, pady=(30, 6))
        ctk.CTkLabel(student_card, text="Je suis étudiant",
                     font=ctk.CTkFont(size=22, weight="bold"),
                     text_color=COLORS["primary"]).grid(row=2, column=0)
        ctk.CTkLabel(student_card, text="Accéder aux cours, quiz\net suivre ma progression",
                     font=ctk.CTkFont(size=13),
                     text_color=COLORS["text_sec"]).grid(row=3, column=0, pady=(6, 30))
        ctk.CTkButton(student_card, text="🔑 Se connecter", command=self.show_home,
                      fg_color=COLORS["accent"], hover_color="#1D4ED8",
                      font=ctk.CTkFont(size=14, weight="bold"),
                      height=40, corner_radius=20).grid(row=4, column=0, pady=(0, 24))

        # Teacher card
        teacher_card = ctk.CTkFrame(content, fg_color=COLORS["card_bg"],
                                    corner_radius=20, border_width=0,
                                    cursor="hand2")
        teacher_card.grid(row=0, column=1, padx=12, pady=10, sticky="nsew")
        teacher_card.grid_columnconfigure(0, weight=1)
        stripe2 = ctk.CTkFrame(teacher_card, fg_color=COLORS["purple"], height=6, corner_radius=0)
        stripe2.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(teacher_card, text="👨‍🏫", font=ctk.CTkFont(size=64)).grid(row=1, column=0, pady=(30, 6))
        ctk.CTkLabel(teacher_card, text="Je suis enseignant",
                     font=ctk.CTkFont(size=22, weight="bold"),
                     text_color=COLORS["purple"]).grid(row=2, column=0)
        ctk.CTkLabel(teacher_card, text="Gérer les cours, questions,\nquiz et voir les résultats",
                     font=ctk.CTkFont(size=13),
                     text_color=COLORS["text_sec"]).grid(row=3, column=0, pady=(6, 30))
        ctk.CTkButton(teacher_card, text="🔐 Accès enseignant", command=self._teacher_landing_login,
                      fg_color=COLORS["purple"], hover_color="#6D28D9",
                      font=ctk.CTkFont(size=14, weight="bold"),
                      height=40, corner_radius=20).grid(row=4, column=0, pady=(0, 24))

        # Bottom decorative dots
        dots = ctk.CTkFrame(f, fg_color="transparent", height=20)
        dots.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        for color in [COLORS["accent"], COLORS["success"], COLORS["warning"], COLORS["danger"], COLORS["purple"]]:
            dot = ctk.CTkFrame(dots, fg_color=color, width=8, height=8, corner_radius=4)
            dot.pack(side="left", padx=4)

    def _teacher_landing_login(self):
        dialog = ctk.CTkInputDialog(text="Entrez le mot de passe enseignant :",
                                    title="Accès enseignant")
        pwd = dialog.get_input()
        if pwd and check_teacher_password(pwd):
            self.show_teacher_panel(authenticated=True, back=self.show_landing)
        elif pwd is not None:
            top = ctk.CTkToplevel(self)
            top.title("Accès refusé")
            top.geometry("280x120")
            top.resizable(False, False)
            ctk.CTkLabel(top, text="\u274c Mot de passe incorrect",
                         font=ctk.CTkFont(size=15, weight="bold"),
                         text_color=COLORS["danger"]).pack(pady=(24, 6))
            ctk.CTkButton(top, text="OK", command=top.destroy,
                          fg_color=COLORS["primary"], width=80).pack()

    # ─────────────────────── HOME ───────────────────────

    def show_home(self):
        self.clear_main()
        f = self.main_frame

        container = ctk.CTkScrollableFrame(f, fg_color="transparent")
        container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        container.grid_columnconfigure(0, weight=1)

        # Gradient header with back button
        header_frame = ctk.CTkFrame(container, fg_color=COLORS["primary"], corner_radius=16, height=120)
        header_frame.pack(fill="x", pady=(0, 18))
        header_frame.grid_propagate(False)
        header_frame.grid_columnconfigure(2, weight=1)
        ctk.CTkButton(header_frame, text="← Retour", command=self.show_landing,
                      fg_color="transparent", text_color="#FFFFFF",
                      border_width=2, border_color="#FFFFFF",
                      font=ctk.CTkFont(size=11, weight="bold"),
                      width=80, height=26, corner_radius=13,
                      hover_color="#2A5A8C"
                      ).grid(row=0, column=0, padx=(12, 0), pady=(8, 0), sticky="nw")
        ctk.CTkLabel(header_frame, text="🏥", font=ctk.CTkFont(size=36)
                     ).grid(row=0, column=1, padx=(6, 10), pady=(30, 0), rowspan=2)
        ctk.CTkLabel(header_frame, text="PédiaOnco",
                     font=ctk.CTkFont(size=24, weight="bold"),
                     text_color="#FFFFFF").grid(row=0, column=2, sticky="sw", pady=(16, 0))
        ctk.CTkLabel(header_frame, text="Apprentissage — Soins pédiatriques",
                     font=ctk.CTkFont(size=12),
                     text_color="#B8D4FE").grid(row=1, column=2, sticky="nw", pady=(0, 16))

        # Login card
        if self.student_id is None:
            login_frame = ctk.CTkFrame(container, fg_color=COLORS["card_bg"],
                                       corner_radius=16, border_width=1,
                                       border_color=COLORS["card_border"])
            login_frame.pack(fill="x", pady=(0, 16))
            ctk.CTkLabel(login_frame, text="🔑 Connexion",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color=COLORS["primary"]).pack(pady=(16, 4))
            ctk.CTkLabel(login_frame, text="Entrez votre nom d'utilisateur et mot de passe",
                         font=ctk.CTkFont(size=13),
                         text_color=COLORS["text_sec"]).pack(pady=(0, 10))

            name_var = ctk.StringVar()
            name_entry = ctk.CTkEntry(login_frame, width=280,
                                      placeholder_text="Nom d'utilisateur",
                                      font=ctk.CTkFont(size=14),
                                      textvariable=name_var,
                                      corner_radius=10, border_width=2,
                                      border_color=COLORS["card_border"])
            name_entry.pack(pady=(0, 6))

            pw_var = ctk.StringVar()
            pw_entry = ctk.CTkEntry(login_frame, width=280, show="*",
                                    placeholder_text="Mot de passe",
                                    font=ctk.CTkFont(size=14),
                                    textvariable=pw_var,
                                    corner_radius=10, border_width=2,
                                    border_color=COLORS["card_border"])
            pw_entry.pack(pady=(0, 6))

            error_var = ctk.StringVar()
            error_label = ctk.CTkLabel(login_frame, text="",
                                       font=ctk.CTkFont(size=12),
                                       text_color=COLORS["danger"])
            error_label.pack()

            btn_frame = ctk.CTkFrame(login_frame, fg_color="transparent")
            btn_frame.pack(pady=(8, 16))

            def do_login():
                name = name_var.get().strip()
                password = pw_var.get()
                if not name:
                    error_var.set("Veuillez entrer votre nom")
                    error_label.configure(textvariable=error_var)
                    return
                sid, err = verify_student_password(name, password)
                if err:
                    error_var.set(err)
                    error_label.configure(textvariable=error_var)
                    return
                self.student_id = sid
                self.student_name = name
                record_login(self.student_id)
                self.show_home()

            ctk.CTkButton(btn_frame, text="Se connecter", command=do_login, width=120,
                          fg_color=COLORS["accent"], hover_color="#1D4ED8",
                          font=ctk.CTkFont(size=14, weight="bold"),
                          corner_radius=22, height=38).pack()
            pw_entry.bind("<Return>", lambda e: do_login())
            name_entry.bind("<Return>", lambda e: pw_entry.focus())
        else:
            welcome_card = ctk.CTkFrame(container, fg_color=COLORS["card_bg"],
                                        corner_radius=16, border_width=1,
                                        border_color=COLORS["card_border"])
            welcome_card.pack(fill="x", pady=(0, 16))
            welcome_card.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(welcome_card, text=f"👋 Bon retour, {self.student_name} !",
                         font=ctk.CTkFont(size=20, weight="bold"),
                         text_color=COLORS["primary"]
                         ).grid(row=0, column=0, padx=20, pady=(16, 2), sticky="w")
            ctk.CTkLabel(welcome_card,
                         text=f"{datetime.now().strftime('%d/%m/%Y  %H:%M')}",
                         font=ctk.CTkFont(size=12),
                         text_color=COLORS["text_muted"]
                         ).grid(row=1, column=0, padx=20, pady=(0, 16), sticky="w")

        if self.student_id is not None:
            progress = get_progress(self.student_id)
            sessions = get_all_sessions(self.student_id)

            # ── Progress section ──
            prog_header = ctk.CTkFrame(container, fg_color="transparent")
            prog_header.pack(fill="x", padx=10, pady=(8, 10))
            ctk.CTkLabel(prog_header, text="📊 Progression",
                         font=ctk.CTkFont(size=18, weight="bold"),
                         text_color=COLORS["primary"]).pack(side="left")

            for p in progress:
                mod = p["module_name"]
                score = p["last_score"] or 0
                if score >= 75:
                    bar_color = COLORS["success"]
                elif score >= 50:
                    bar_color = COLORS["warning"]
                else:
                    bar_color = COLORS["danger"]
                pf = ctk.CTkFrame(container, fg_color=COLORS["card_bg"],
                                  corner_radius=12, border_width=1,
                                  border_color=COLORS["card_border"])
                pf.pack(fill="x", pady=3, padx=10)
                row = ctk.CTkFrame(pf, fg_color="transparent")
                row.pack(fill="x", padx=16, pady=10)
                row.grid_columnconfigure(1, weight=1)
                emoji = MODULE_EMOJI.get(mod, "\U0001f4da")
                ctk.CTkLabel(row, text=f"{emoji}  {mod}",
                             font=ctk.CTkFont(size=13, weight="bold"),
                             text_color=COLORS["text"]).grid(row=0, column=0, sticky="w", padx=(0, 12))
                ctk.CTkLabel(row, text=f"{p['questions_correct']}/{p['questions_answered']}  |  {score}%",
                             font=ctk.CTkFont(size=12, weight="bold"),
                             text_color=bar_color).grid(row=0, column=2, sticky="e", padx=(8, 0))
                pb = ctk.CTkProgressBar(row, height=10, corner_radius=5,
                                        fg_color="#E8ECF0", progress_color=bar_color,
                                        determinate_speed=0.5)
                pb.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(6, 0))
                pb.set(score / 100.0)

            # ── Module tiles ──
            tile_header = ctk.CTkFrame(container, fg_color="transparent")
            tile_header.pack(fill="x", padx=10, pady=(18, 10))
            ctk.CTkLabel(tile_header, text="📚 Modules d'apprentissage",
                         font=ctk.CTkFont(size=18, weight="bold"),
                         text_color=COLORS["primary"]).pack(side="left")

            tf = ctk.CTkFrame(container, fg_color="transparent")
            tf.pack(fill="x", padx=10)
            tf.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="tile")

            tiles_data = [
                ("Chimiothérapie", "💊", "Médicaments cytotoxiques,\nvoies, effets, sécurité", COLORS["accent"]),
                ("CVC", "🩹", "Définition, soins,\ncomplications du CVC", COLORS["success"]),
                ("CCI", "💉", "Anatomie, pose,\nentretien du cathéter", COLORS["warning"]),
                ("Transfusion, Diabète, SNG", "🩸", "Transfusion, diabète,\nsonde gastrique", COLORS["purple"]),
            ]

            for i, (mod_name, emoji, desc, color) in enumerate(tiles_data):
                tile = ctk.CTkFrame(tf, fg_color=COLORS["card_bg"], corner_radius=16,
                                    border_width=0, cursor="hand2")
                tile.grid(row=0, column=i, sticky="nsew", padx=6, pady=4)
                # colored top stripe
                stripe = ctk.CTkFrame(tile, fg_color=color, height=5, corner_radius=0)
                stripe.grid(row=0, column=0, sticky="ew")
                tile.grid_columnconfigure(0, weight=1)
                done = any(p["module_name"] == mod_name and p["completed"] for p in progress)
                if done:
                    ctk.CTkLabel(tile, text="✅", font=ctk.CTkFont(size=14)
                                 ).grid(row=1, column=0, sticky="ne", padx=8, pady=(4, 0))
                ctk.CTkLabel(tile, text=emoji, font=ctk.CTkFont(size=32)).grid(row=2, column=0, pady=(12, 2))
                ctk.CTkLabel(tile, text=mod_name, font=ctk.CTkFont(size=13, weight="bold"),
                             text_color=COLORS["primary"]).grid(row=3, column=0, padx=6)
                ctk.CTkLabel(tile, text=desc, font=ctk.CTkFont(size=10),
                             text_color=COLORS["text_muted"]).grid(row=4, column=0, padx=8, pady=(2, 14))
                tile.bind("<Button-1>", lambda e, mn=mod_name: self.show_module(mn))
                for ch in tile.winfo_children():
                    ch.bind("<Button-1>", lambda e, mn=mod_name: self.show_module(mn))

            # ── Action buttons ──
            extra = ctk.CTkFrame(container, fg_color="transparent")
            extra.pack(fill="x", pady=(14, 0), padx=10)
            extra.grid_columnconfigure((0, 1), weight=1, uniform="btn")

            ctk.CTkButton(extra,
                          text="🎯  Examen final (20 questions)",
                          command=self.show_final_exam,
                          fg_color=COLORS["purple"], hover_color="#6D28D9",
                          font=ctk.CTkFont(size=14, weight="bold"),
                          height=48, corner_radius=14,
                          ).grid(row=0, column=0, sticky="ew", padx=4, pady=4)

            ctk.CTkButton(extra,
                          text="📖  Cours (PDF)",
                          command=self.show_courses,
                          fg_color=COLORS["teal"], hover_color="#0F766E",
                          font=ctk.CTkFont(size=14, weight="bold"),
                          height=48, corner_radius=14,
                          ).grid(row=0, column=1, sticky="ew", padx=4, pady=4)

            # ── Jeux éducatifs ──
            games_header = ctk.CTkFrame(container, fg_color="transparent")
            games_header.pack(fill="x", padx=10, pady=(18, 10))
            ctk.CTkLabel(games_header, text="🎮  Jeux éducatifs",
                         font=ctk.CTkFont(size=18, weight="bold"),
                         text_color=COLORS["primary"]).pack(side="left")

            gf = ctk.CTkFrame(container, fg_color="transparent")
            gf.pack(fill="x", padx=10)
            gf.grid_columnconfigure((0, 1, 2), weight=1, uniform="game")

            game_btns = [
                ("🎯  Vrai / Faux", "Répondez Vrai ou Faux aux énoncés\ntirés du cours", COLORS["accent"],
                 lambda: self.show_vf_game(None)),
                ("🃏  Cartes éclair", "Apprenez les notions clés\navec des flashcards", COLORS["teal"],
                 lambda: self.show_flashcards(None)),
                ("🧩  Association", "Classez les éléments\ndans la bonne catégorie", COLORS["purple"],
                 lambda: self.show_matching(None)),
            ]
            for i, (label, desc, color, cmd) in enumerate(game_btns):
                card = ctk.CTkFrame(gf, fg_color=COLORS["card_bg"], corner_radius=16,
                                    border_width=0, cursor="hand2")
                card.grid(row=0, column=i, sticky="nsew", padx=6, pady=4)
                card.grid_columnconfigure(0, weight=1)
                stripe = ctk.CTkFrame(card, fg_color=color, height=5, corner_radius=0)
                stripe.grid(row=0, column=0, sticky="ew")
                ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=14, weight="bold"),
                             text_color=color).grid(row=1, column=0, pady=(14, 2))
                ctk.CTkLabel(card, text=desc, font=ctk.CTkFont(size=10),
                             text_color=COLORS["text_sec"]).grid(row=2, column=0, padx=8, pady=(0, 12))
                card.bind("<Button-1>", lambda e, c=cmd: c())
                for ch in card.winfo_children():
                    ch.bind("<Button-1>", lambda e, c=cmd: c())

            # ── Last session ──
            if sessions:
                last = sessions[0]
                ctk.CTkLabel(container, text="🕐 Dernière session",
                             font=ctk.CTkFont(size=16, weight="bold"),
                             text_color=COLORS["primary"]).pack(anchor="w", pady=(14, 8), padx=10)
                sf = ctk.CTkFrame(container, fg_color=COLORS["card_bg"],
                                  corner_radius=10, border_width=1,
                                  border_color=COLORS["card_border"])
                sf.pack(fill="x", padx=10, pady=(0, 10))
                emoji = MODULE_EMOJI.get(last["module_name"], "\U0001f4da")
                try:
                    ts = datetime.strptime(last["completed_at"], "%Y-%m-%d %H:%M:%S").strftime("%d/%m/%Y %H:%M") if last.get("completed_at") else ""
                except (ValueError, TypeError):
                    ts = last.get("completed_at", "")[:16].replace("-", "/") if last.get("completed_at") else ""
                ctk.CTkLabel(sf,
                             text=f"{emoji} {last['module_name']} — Score : {last['score']}/{last['total']} ({ts})",
                             font=ctk.CTkFont(size=13),
                             text_color=COLORS["text_sec"]).pack(padx=16, pady=12)

            # ── Bottom buttons ──
            bb = ctk.CTkFrame(container, fg_color="transparent")
            bb.pack(fill="x", pady=(18, 0), padx=10)
            ctk.CTkButton(bb, text="📄  Rapport PDF",
                          command=self.export_report,
                          fg_color=COLORS["primary"], hover_color="#15294A",
                          font=ctk.CTkFont(size=13, weight="bold"),
                          height=40, corner_radius=22).pack(side="left", padx=(0, 8))
            ctk.CTkButton(bb, text="👨‍🏫  Espace enseignant",
                          command=self.show_teacher_panel,
                          fg_color=COLORS["purple"], hover_color="#6D28D9",
                          font=ctk.CTkFont(size=13, weight="bold"),
                          height=40, corner_radius=22).pack(side="left", padx=(0, 8))
            ctk.CTkButton(bb, text="↻ Changer d'utilisateur", command=self.logout,
                          fg_color="transparent", text_color=COLORS["text_sec"],
                          border_width=2, border_color=COLORS["card_border"],
                          font=ctk.CTkFont(size=13, weight="bold"),
                          height=40, corner_radius=22,
                          hover_color=COLORS["bg"]).pack(side="left")

    def logout(self):
        if self.student_id:
            record_logout(self.student_id)
        self.student_id = None
        self.student_name = None
        self.show_home()

    def export_report(self):
        if not self.student_id:
            return
        progress = get_progress(self.student_id)
        sessions = get_all_sessions(self.student_id)
        path = generate_report(self.student_name, progress, sessions)
        top = ctk.CTkToplevel(self)
        top.title("Rapport exporté")
        top.geometry("360x140")
        top.resizable(False, False)
        ctk.CTkLabel(top, text="\u2705 Rapport PDF exporté avec succès !",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color=COLORS["success"]).pack(pady=(20, 6))
        ctk.CTkLabel(top, text=os.path.basename(path),
                     font=ctk.CTkFont(size=11),
                     text_color=COLORS["text_sec"]).pack()
        ctk.CTkButton(top, text="OK", command=top.destroy,
                      fg_color=COLORS["primary"], width=100).pack(pady=(12, 0))

    # ─────────────────────── JEUX ÉDUCATIFS ───────────────────────

    def _game_header(self, parent, title, emoji, back_cmd):
        hf = ctk.CTkFrame(parent, fg_color=COLORS["primary"], corner_radius=14, height=64)
        hf.pack(fill="x", pady=(0, 16))
        hf.pack_propagate(False)
        ctk.CTkButton(hf, text="← Retour", command=back_cmd,
                      fg_color="transparent", text_color="#FFFFFF",
                      border_width=2, border_color="#FFFFFF",
                      font=ctk.CTkFont(size=12, weight="bold"),
                      width=90, height=30, corner_radius=15,
                      hover_color="#2A5A8C").pack(side="left", padx=(14, 0))
        ctk.CTkLabel(hf, text=f"{emoji}  {title}",
                     font=ctk.CTkFont(size=18, weight="bold"),
                     text_color="#FFFFFF").pack(side="left", padx=10)

    def show_vf_game(self, module_name=None):
        self.clear_main()
        f = self.main_frame
        outer = ctk.CTkFrame(f, fg_color=COLORS["bg"])
        outer.pack(fill="both", expand=True, padx=20, pady=20)
        title_mod = module_name or "Tous les modules"
        self._game_header(outer, f"Vrai / Faux — {title_mod}", "🎯",
                          lambda: self.show_home() if self.student_id else self.show_landing())
        scroll = ctk.CTkScrollableFrame(outer, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        questions = generate_vf(module_name) if module_name else generate_vf_all()
        if not questions:
            ctk.CTkLabel(scroll, text="Aucune question disponible.",
                         font=ctk.CTkFont(size=14)).pack(pady=30)
            return

        idx_var = ctk.IntVar(value=0)
        score_var = ctk.IntVar(value=0)
        total_var = ctk.IntVar(value=len(questions))
        answered_var = ctk.BooleanVar(value=False)

        progress = ctk.CTkProgressBar(scroll, height=8, corner_radius=4,
                                      fg_color="#E8ECF0", progress_color=COLORS["accent"])
        progress.pack(fill="x", pady=(0, 16))
        progress.set(0)

        card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=16,
                            border_width=1, border_color=COLORS["card_border"])
        card.pack(fill="x", pady=(0, 16))

        q_counter = ctk.CTkLabel(card, text="", font=ctk.CTkFont(size=12),
                                 text_color=COLORS["text_sec"])
        q_counter.pack(pady=(12, 2))

        q_label = ctk.CTkLabel(card, text="", font=ctk.CTkFont(size=15, weight="bold"),
                               text_color=COLORS["text"], wraplength=700, justify="left")
        q_label.pack(fill="x", padx=20, pady=(0, 8))

        section_label = ctk.CTkLabel(card, text="", font=ctk.CTkFont(size=11),
                                     text_color=COLORS["text_muted"])
        section_label.pack(pady=(0, 4))

        fb_label = ctk.CTkLabel(card, text="", font=ctk.CTkFont(size=13),
                                text_color=COLORS["text_sec"], wraplength=700, justify="left")
        fb_label.pack(fill="x", padx=20, pady=(0, 8))

        btn_f = ctk.CTkFrame(card, fg_color="transparent")
        btn_f.pack(pady=(4, 16))
        ctk.CTkButton(btn_f, text="✅ VRAI", font=ctk.CTkFont(size=18, weight="bold"),
                      fg_color=COLORS["success"], hover_color="#388E3C",
                      width=140, height=50, corner_radius=25,
                      command=lambda: answer(True)).pack(side="left", padx=10)
        ctk.CTkButton(btn_f, text="❌ FAUX", font=ctk.CTkFont(size=18, weight="bold"),
                      fg_color=COLORS["danger"], hover_color="#D32F2F",
                      width=140, height=50, corner_radius=25,
                      command=lambda: answer(False)).pack(side="left", padx=10)

        next_btn = ctk.CTkButton(card, text="Question suivante →",
                                 font=ctk.CTkFont(size=14, weight="bold"),
                                 fg_color=COLORS["accent"], height=38, corner_radius=19)
        next_btn.pack(pady=(0, 16))

        result_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=16,
                                   border_width=1, border_color=COLORS["card_border"])
        result_card.pack(fill="x")

        def show_q():
            idx = idx_var.get()
            q = questions[idx]
            total = total_var.get()
            progress.set((idx + 1) / total)
            q_counter.configure(text=f"Question {idx+1}/{total}")
            q_label.configure(text=q["statement"])
            section_label.configure(text=f"Section : {q['section']}")
            fb_label.configure(text="")
            btn_f.pack()
            next_btn.pack()
            next_btn.configure(text="Question suivante →",
                               command=lambda: [idx_var.set(idx_var.get() + 1), show_q()])
            answered_var.set(False)
            result_card.pack_forget()

        def answer(chosen):
            if answered_var.get():
                return
            answered_var.set(True)
            idx = idx_var.get()
            q = questions[idx]
            correct = chosen == q["answer"]
            if correct:
                score_var.set(score_var.get() + 1)
                fb_label.configure(text=f"✅  Correct !  {q['explanation']}",
                                   text_color=COLORS["success"])
            else:
                fb_label.configure(text=f"❌  Faux. La bonne réponse était {'VRAI' if q['answer'] else 'FAUX'}.  {q['explanation']}",
                                   text_color=COLORS["danger"])

            last = idx >= total_var.get() - 1
            if last:
                next_btn.configure(text="🏆 Voir les résultats →", command=show_results)
            else:
                next_btn.configure(text="Question suivante →",
                                   command=lambda: [idx_var.set(idx_var.get() + 1), show_q()])

        def show_results():
            score = score_var.get()
            total = total_var.get()
            pct = round(score / total * 100)
            btn_f.pack_forget()
            next_btn.pack_forget()
            q_counter.pack_forget()
            q_label.pack_forget()
            section_label.pack_forget()
            fb_label.pack_forget()
            progress.pack_forget()

            for w in result_card.winfo_children():
                w.destroy()

            bar_color = COLORS["success"] if pct >= 75 else COLORS["warning"] if pct >= 50 else COLORS["danger"]
            stars = 3 if pct >= 90 else 2 if pct >= 60 else 1
            msg = "Excellent !" if pct >= 90 else "Très bien !" if pct >= 75 else "Bien !" if pct >= 60 else "Révisions nécessaires."

            ctk.CTkLabel(result_card, text="🏆 Résultats Vrai/Faux",
                         font=ctk.CTkFont(size=20, weight="bold"),
                         text_color=COLORS["primary"]).pack(pady=(16, 2))
            ctk.CTkLabel(result_card, text=f"{pct}%",
                         font=ctk.CTkFont(size=42, weight="bold"),
                         text_color=bar_color).pack()
            ctk.CTkLabel(result_card, text=f"{score}/{total} bonnes réponses",
                         font=ctk.CTkFont(size=14), text_color=COLORS["text_sec"]).pack()
            ctk.CTkLabel(result_card, text="⭐" * stars,
                         font=ctk.CTkFont(size=24)).pack()
            ctk.CTkLabel(result_card, text=msg,
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color=COLORS["primary"]).pack(pady=(2, 6))

            ctk.CTkLabel(result_card, text="Détail des questions :",
                         font=ctk.CTkFont(size=13, weight="bold"),
                         text_color=COLORS["text"]).pack(pady=(8, 4), padx=20, anchor="w")
            for i, q in enumerate(questions):
                bg = ctk.CTkFrame(result_card, fg_color=COLORS["bg"], corner_radius=8)
                bg.pack(fill="x", padx=16, pady=2)
                ctk.CTkLabel(bg, text=f"Q{i+1}: {q['statement']}",
                             font=ctk.CTkFont(size=11), wraplength=680,
                             text_color=COLORS["text"]).pack(anchor="w", padx=12, pady=(6, 2))
                ans_text = f"→ {'VRAI' if q['answer'] else 'FAUX'}"
                ctk.CTkLabel(bg, text=ans_text,
                             font=ctk.CTkFont(size=11, weight="bold"),
                             text_color=COLORS["success"]).pack(anchor="w", padx=12, pady=(0, 6))

            ctk.CTkButton(result_card, text="📚 Retour à l'accueil",
                          command=lambda: self.show_home() if self.student_id else self.show_landing(),
                          fg_color=COLORS["primary"], font=ctk.CTkFont(size=14, weight="bold"),
                          height=40, corner_radius=20).pack(pady=(12, 16))
            result_card.pack(fill="x")

        show_q()

    def show_flashcards(self, module_name=None):
        self.clear_main()
        f = self.main_frame
        outer = ctk.CTkFrame(f, fg_color=COLORS["bg"])
        outer.pack(fill="both", expand=True, padx=20, pady=20)
        title_mod = module_name or "Tous les modules"
        self._game_header(outer, f"Cartes éclair — {title_mod}", "🃏",
                          lambda: self.show_home() if self.student_id else self.show_landing())
        scroll = ctk.CTkScrollableFrame(outer, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        cards = generate_flashcards(module_name) if module_name else generate_flashcards_all()
        if not cards:
            ctk.CTkLabel(scroll, text="Aucune carte disponible.",
                         font=ctk.CTkFont(size=14)).pack(pady=30)
            return

        idx_var = ctk.IntVar(value=0)
        flipped_var = ctk.BooleanVar(value=False)

        progress = ctk.CTkProgressBar(scroll, height=8, corner_radius=4,
                                      fg_color="#E8ECF0", progress_color=COLORS["teal"])
        progress.pack(fill="x", pady=(0, 16))
        progress.set(0)

        card_frame = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=16,
                                  border_width=1, border_color=COLORS["card_border"])
        card_frame.pack(fill="x")

        counter_lbl = ctk.CTkLabel(card_frame, text="", font=ctk.CTkFont(size=12),
                                   text_color=COLORS["text_sec"])
        counter_lbl.pack(pady=(12, 2))

        term_lbl = ctk.CTkLabel(card_frame, text="", font=ctk.CTkFont(size=18, weight="bold"),
                                text_color=COLORS["primary"], wraplength=650, justify="center")
        term_lbl.pack(fill="x", padx=20, pady=(20, 10))

        def_lbl = ctk.CTkLabel(card_frame, text="", font=ctk.CTkFont(size=14),
                               text_color=COLORS["text"], wraplength=650, justify="center")
        def_lbl.pack(fill="x", padx=20, pady=(0, 20))

        cat_lbl = ctk.CTkLabel(card_frame, text="", font=ctk.CTkFont(size=11),
                               text_color=COLORS["text_muted"])
        cat_lbl.pack(pady=(0, 4))

        flip_btn = ctk.CTkButton(card_frame, text="👁 Retourner", font=ctk.CTkFont(size=14, weight="bold"),
                                 fg_color=COLORS["accent"], height=36, corner_radius=18, width=160)
        flip_btn.pack(pady=(8, 4))

        btn_row = ctk.CTkFrame(card_frame, fg_color="transparent")
        btn_row.pack(pady=(8, 16))
        known_btn = ctk.CTkButton(btn_row, text="✅  Je sais", font=ctk.CTkFont(size=13, weight="bold"),
                                  fg_color=COLORS["success"], hover_color="#388E3C",
                                  width=120, height=38, corner_radius=19)
        known_btn.pack(side="left", padx=6)
        unknown_btn = ctk.CTkButton(btn_row, text="🔄  Réviser", font=ctk.CTkFont(size=13, weight="bold"),
                                    fg_color=COLORS["warning"], hover_color="#E67E22",
                                    width=120, height=38, corner_radius=19)
        unknown_btn.pack(side="left", padx=6)

        def show_card():
            idx = idx_var.get()
            if idx >= len(cards):
                show_done()
                return
            c = cards[idx]
            total = len(cards)
            progress.set(idx / total)
            counter_lbl.configure(text=f"Carte {idx+1}/{total}")
            term_lbl.configure(text=c["term"])
            def_lbl.configure(text="")
            cat_lbl.configure(text=c.get("category", ""))
            flipped_var.set(False)
            flip_btn.configure(text="👁 Retourner", command=flip_card, state="normal")
            known_btn.configure(state="disabled")
            unknown_btn.configure(state="disabled")

        def flip_card():
            if flipped_var.get():
                return
            idx = idx_var.get()
            c = cards[idx]
            def_lbl.configure(text=c["definition"])
            flipped_var.set(True)
            flip_btn.configure(text="🔄 Replier")
            known_btn.configure(state="normal")
            unknown_btn.configure(state="normal")

        def mark_known():
            idx_var.set(idx_var.get() + 1)
            show_card()

        def mark_review():
            idx_var.set(idx_var.get() + 1)
            show_card()

        known_btn.configure(command=mark_known)
        unknown_btn.configure(command=mark_review)

        finish_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        finish_frame.pack(fill="x", pady=(16, 0))

        def show_done():
            card_frame.pack_forget()
            progress.pack_forget()
            for w in finish_frame.winfo_children():
                w.destroy()
            ctk.CTkLabel(finish_frame, text="🎉 Cartes terminées !",
                         font=ctk.CTkFont(size=22, weight="bold"),
                         text_color=COLORS["primary"]).pack(pady=(20, 4))
            ctk.CTkLabel(finish_frame, text=f"{len(cards)} cartes révisées",
                         font=ctk.CTkFont(size=14), text_color=COLORS["text_sec"]).pack()
            ctk.CTkButton(finish_frame, text="📚 Retour à l'accueil",
                          command=lambda: self.show_home() if self.student_id else self.show_landing(),
                          fg_color=COLORS["primary"], font=ctk.CTkFont(size=14, weight="bold"),
                          height=40, corner_radius=20).pack(pady=(12, 20))

        show_card()

    def show_matching(self, module_name=None):
        self.clear_main()
        f = self.main_frame
        import random
        game = generate_matching(module_name) if module_name else generate_matching_all()
        if not game:
            top = ctk.CTkToplevel(self)
            top.title("Jeu non disponible")
            top.geometry("300x120")
            ctk.CTkLabel(top, text="Pas assez de catégories\npour ce module.", font=ctk.CTkFont(size=14)).pack(pady=20)
            ctk.CTkButton(top, text="OK", command=top.destroy).pack()
            return

        outer = ctk.CTkFrame(f, fg_color=COLORS["bg"])
        outer.pack(fill="both", expand=True, padx=20, pady=20)
        self._game_header(outer, f"Association — {game['module']}", "🧩",
                          lambda: self.show_home() if self.student_id else self.show_landing())
        scroll = ctk.CTkScrollableFrame(outer, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        assigned = {cat: [] for cat in game["categories"]}
        unassigned = list(game["items"])
        random.shuffle(unassigned)

        ctk.CTkLabel(scroll, text="Cliquez sur un élément, puis sur la catégorie :",
                     font=ctk.CTkFont(size=13), text_color=COLORS["text_sec"]).pack(anchor="w", pady=(0, 12))

        cats_f = ctk.CTkFrame(scroll, fg_color="transparent")
        cats_f.pack(fill="x", pady=(0, 16))

        colors = [COLORS["accent"], COLORS["success"], COLORS["purple"], COLORS["warning"], COLORS["teal"]]
        cat_btns = {}
        for i, cat in enumerate(game["categories"]):
            color = colors[i % len(colors)]
            btn = ctk.CTkButton(cats_f,
                                text=f"📁 {cat}\n(0/{len([x for x in game['items'] if x['category']==cat])})",
                                font=ctk.CTkFont(size=11, weight="bold"),
                                fg_color=color, text_color="white",
                                height=60, corner_radius=12)
            btn.pack(side="left", fill="x", expand=True, padx=3)
            cat_btns[cat] = {"btn": btn, "color": color}

        items_f = ctk.CTkFrame(scroll, fg_color="transparent")
        items_f.pack(fill="x")

        selected_var = [None]
        item_widgets = []

        def update_ui():
            for w in items_f.winfo_children():
                w.destroy()
            item_widgets.clear()
            for item in unassigned:
                border = COLORS["accent"] if selected_var[0] == item else COLORS["card_border"]
                width = 2 if selected_var[0] == item else 1
                f_item = ctk.CTkFrame(items_f, fg_color=COLORS["card_bg"],
                                      corner_radius=10, border_width=width,
                                      border_color=border, cursor="hand2")
                f_item.pack(fill="x", pady=2)
                ctk.CTkLabel(f_item, text=f"  {item['text']}",
                             font=ctk.CTkFont(size=12), wraplength=700,
                             text_color=COLORS["text"]).pack(anchor="w", padx=12, pady=6)
                f_item.bind("<Button-1>", lambda e, it=item, fw=f_item: select_item(it, fw))
                item_widgets.append(f_item)

            for cat, data in cat_btns.items():
                total = len([x for x in game["items"] if x["category"] == cat])
                done = len(assigned[cat])
                data["btn"].configure(text=f"📁 {cat}\n({done}/{total})")

        def select_item(item, widget):
            if selected_var[0] == item:
                selected_var[0] = None
                for w in item_widgets:
                    w.configure(border_color=COLORS["card_border"], border_width=1)
                return
            selected_var[0] = item
            for w in item_widgets:
                w.configure(border_color=COLORS["card_border"], border_width=1)
            widget.configure(border_color=COLORS["accent"], border_width=2)
            update_ui()

        def assign(cat):
            if selected_var[0] is None:
                return
            item = selected_var[0]
            if item["category"] == cat:
                unassigned.remove(item)
                assigned[cat].append(item)
                selected_var[0] = None
                update_ui()
                if not unassigned:
                    ctk.CTkButton(scroll, text="🎉 Terminé ! Retour à l'accueil",
                                  command=lambda: self.show_home() if self.student_id else self.show_landing(),
                                  fg_color=COLORS["success"], font=ctk.CTkFont(size=14, weight="bold"),
                                  height=40, corner_radius=20).pack(pady=(16, 0))

        for cat, data in cat_btns.items():
            data["btn"].configure(command=lambda c=cat: assign(c))

        update_ui()

    # ─────────────────────── MODULE CONTENT ───────────────────────

    def show_module(self, module_name):
        self.clear_main()
        f = self.main_frame
        import importlib
        mod = importlib.import_module(f"modules.{MODULE_IMPORT[module_name]}")

        mf = ctk.CTkFrame(f, fg_color="transparent")
        mf.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        mf.grid_rowconfigure(2, weight=1)
        mf.grid_columnconfigure(0, weight=1)

        self._make_header(mf, mod.TITLE, MODULE_EMOJI.get(module_name, "📚"), self.show_home)

        toggle = ctk.CTkFrame(mf, fg_color="transparent")
        toggle.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        toggle.grid_columnconfigure(0, weight=1)
        toggle.grid_columnconfigure(1, weight=1)

        scroll = ctk.CTkScrollableFrame(mf, fg_color="transparent")
        scroll.grid(row=2, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        btn_frame_bottom = ctk.CTkFrame(mf, fg_color="transparent")
        btn_frame_bottom.grid(row=3, column=0, sticky="ew", pady=(8, 0))

        btn_row = ctk.CTkFrame(btn_frame_bottom, fg_color="transparent")
        btn_row.pack(fill="x")
        btn_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkButton(btn_row, text="\u2705 Quiz",
                      command=lambda m=module_name: self.show_quiz(m),
                      fg_color=COLORS["success"],
                      font=ctk.CTkFont(size=12, weight="bold"),
                      height=40, corner_radius=20,
                      hover_color="#388E3C").grid(row=0, column=0, padx=3)
        ctk.CTkButton(btn_row, text="🎯 Vrai/Faux",
                      command=lambda m=module_name: self.show_vf_game(m),
                      fg_color=COLORS["accent"],
                      font=ctk.CTkFont(size=12, weight="bold"),
                      height=40, corner_radius=20).grid(row=0, column=1, padx=3)
        ctk.CTkButton(btn_row, text="🃏 Flashcards",
                      command=lambda m=module_name: self.show_flashcards(m),
                      fg_color=COLORS["teal"],
                      font=ctk.CTkFont(size=12, weight="bold"),
                      height=40, corner_radius=20).grid(row=0, column=2, padx=3)
        ctk.CTkButton(btn_row, text="🧩 Association",
                      command=lambda m=module_name: self.show_matching(m),
                      fg_color=COLORS["purple"],
                      font=ctk.CTkFont(size=12, weight="bold"),
                      height=40, corner_radius=20).grid(row=0, column=3, padx=3)

        self._module_scroll = scroll
        self._module_name = module_name
        self._module_mod = mod

        def set_course():
            self._render_course_view(scroll, mod)
            btn_course.configure(fg_color=COLORS["primary"], text_color="white")
            btn_map.configure(fg_color="transparent", text_color=COLORS["primary"],
                              border_width=2, border_color=COLORS["primary"])

        def set_map():
            self._render_concept_view(scroll, module_name)
            btn_map.configure(fg_color=COLORS["primary"], text_color="white")
            btn_course.configure(fg_color="transparent", text_color=COLORS["primary"],
                                 border_width=2, border_color=COLORS["primary"])

        btn_course = ctk.CTkButton(toggle, text="📖  Cours", command=set_course,
                                   fg_color=COLORS["primary"], text_color="white",
                                   font=ctk.CTkFont(size=13, weight="bold"),
                                   height=34, corner_radius=17)
        btn_course.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        btn_map = ctk.CTkButton(toggle, text="🗺️  Carte conceptuelle", command=set_map,
                                fg_color="transparent", text_color=COLORS["primary"],
                                border_width=2, border_color=COLORS["primary"],
                                font=ctk.CTkFont(size=13, weight="bold"),
                                height=34, corner_radius=17)
        btn_map.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        set_course()

    def _render_course_view(self, scroll, mod):
        for w in scroll.winfo_children():
            w.destroy()
        for section_title, items in mod.CONTENT:
            sf = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=16,
                              border_width=1, border_color=COLORS["card_border"])
            sf.pack(fill="x", pady=(0, 12), padx=4)
            sf.grid_columnconfigure(0, weight=1)
            header_row = ctk.CTkFrame(sf, fg_color="transparent")
            header_row.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 4))
            header_row.grid_columnconfigure(1, weight=1)
            ctk.CTkFrame(header_row, fg_color=COLORS["accent"], width=4, height=20,
                         corner_radius=2).grid(row=0, column=0, padx=(0, 8))
            ctk.CTkLabel(header_row, text=section_title,
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color=COLORS["primary"]).grid(row=0, column=1, sticky="w")
            row_idx = 1
            i = 0
            L = len(items)
            while i < L:
                t = items[i]
                if t == "text" and i + 1 < L:
                    i += 1
                    ctk.CTkLabel(sf, text=items[i], font=ctk.CTkFont(size=12),
                                 text_color=COLORS["text"], wraplength=740,
                                 justify="left").grid(row=row_idx, column=0, sticky="w",
                                                      padx=16, pady=(0, 4))
                    row_idx += 1
                elif t == "subtitle" and i + 1 < L:
                    i += 1
                    ctk.CTkLabel(sf, text=items[i], font=ctk.CTkFont(size=13, weight="bold"),
                                 text_color=COLORS["primary"]).grid(row=row_idx, column=0,
                                                                    sticky="w", padx=16, pady=(6, 2))
                    row_idx += 1
                elif t == "bullet" and i + 1 < L:
                    i += 1
                    bf = ctk.CTkFrame(sf, fg_color="transparent")
                    bf.grid(row=row_idx, column=0, sticky="ew", padx=16, pady=(0, 2))
                    bf.grid_columnconfigure(1, weight=1)
                    ctk.CTkLabel(bf, text="\u2022", font=ctk.CTkFont(size=14, weight="bold"),
                                 text_color=COLORS["accent"]).grid(row=0, column=0, sticky="w", padx=(0, 8))
                    ctk.CTkLabel(bf, text=items[i], font=ctk.CTkFont(size=12),
                                 text_color=COLORS["text"], wraplength=700,
                                 justify="left").grid(row=0, column=1, sticky="w")
                    row_idx += 1
                i += 1
            ctk.CTkFrame(sf, height=1, fg_color="transparent").grid(row=row_idx, column=0, pady=(0, 10))

    def _render_concept_view(self, scroll, module_name):
        for w in scroll.winfo_children():
            w.destroy()
        from concept_maps.data import get_data
        data = get_data(module_name)
        if not data:
            ctk.CTkLabel(scroll, text="Carte conceptuelle non disponible.",
                         font=ctk.CTkFont(size=14)).pack(pady=20)
            return
        for i, node in enumerate(data["nodes"]):
            card = ctk.CTkFrame(scroll, fg_color="white", corner_radius=14,
                                border_width=1, border_color=COLORS["card_border"])
            card.pack(fill="x", pady=(0, 10))
            card.bind("<Button-1>", lambda e, n=node: self._show_node_detail(
                scroll.winfo_toplevel(), n, module_name))

            accent = ctk.CTkFrame(card, fg_color=node["color"], width=6, corner_radius=3)
            accent.pack(side="left", fill="y", padx=(10, 0), pady=10)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(side="left", fill="x", expand=True, padx=(10, 16), pady=12)

            row1 = ctk.CTkFrame(inner, fg_color="transparent")
            row1.pack(fill="x")
            ctk.CTkLabel(row1, text=f"{node['icon']}  {node['label']}",
                         font=ctk.CTkFont(size=15, weight="bold"),
                         text_color=node["color"]).pack(side="left")
            ctk.CTkButton(row1, text="details →",
                          font=ctk.CTkFont(size=10, weight="bold"),
                          fg_color=node["color"], text_color="white",
                          width=100, height=22, corner_radius=11,
                          command=lambda n=node: self._show_node_detail(
                              scroll.winfo_toplevel(), n, module_name)).pack(side="right")

            kw_frame = ctk.CTkFrame(inner, fg_color="transparent")
            kw_frame.pack(fill="x", pady=(4, 0))
            for idx, item in enumerate(node["items"][:4]):
                kw = item.split(":")[0].split("(")[0].split("—")[0].strip()[:20]
                tag = ctk.CTkButton(kw_frame, text=kw,
                                    font=ctk.CTkFont(size=9, weight="bold"),
                                    fg_color=node["color"], text_color="white",
                                    hover_color="#334155",
                                    width=len(kw)*7+14, height=20, corner_radius=8,
                                    command=lambda n=node, ii=idx: self._show_item_detail(
                                        scroll.winfo_toplevel(), n, ii, module_name))
                tag.pack(side="left", padx=(0, 4), pady=(0, 2))

    # ─────────────────────── CONCEPT MAP ───────────────────────

    def show_concept_map(self, module_name):
        from concept_maps.data import get_data
        data = get_data(module_name)
        if not data:
            messagebox.showerror("Erreur", "Carte conceptuelle non disponible.")
            return

        win = ctk.CTkToplevel(self)
        win.title(f"Carte conceptuelle interactive — {module_name}")
        win.geometry("880x700")
        win.minsize(600, 500)

        header = ctk.CTkFrame(win, fg_color=COLORS["primary"], height=56, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        lbl_title = ctk.CTkLabel(header, text=f"  {data['emoji']}  Carte conceptuelle — {data['title']}",
                                 font=ctk.CTkFont(size=16, weight="bold"), text_color="white")
        lbl_title.pack(side="left", padx=16)

        scroll = ctk.CTkScrollableFrame(win, fg_color=COLORS["bg"])
        scroll.pack(fill="both", expand=True, padx=12, pady=12)

        for i, node in enumerate(data["nodes"]):
            card = ctk.CTkFrame(scroll, fg_color="white", corner_radius=14,
                                border_width=1, border_color=COLORS["card_border"])
            card.pack(fill="x", pady=(0, 10))
            card.bind("<Button-1>", lambda e, n=node: self._show_node_detail(win, n, module_name))

            accent = ctk.CTkFrame(card, fg_color=node["color"], width=6, corner_radius=3)
            accent.pack(side="left", fill="y", padx=(10, 0), pady=10)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(side="left", fill="x", expand=True, padx=(10, 16), pady=12)

            row1 = ctk.CTkFrame(inner, fg_color="transparent")
            row1.pack(fill="x")
            ctk.CTkLabel(row1, text=f"{node['icon']}  {node['label']}",
                         font=ctk.CTkFont(size=15, weight="bold"),
                         text_color=node["color"]).pack(side="left")
            ctk.CTkButton(row1, text="Cliquer ici pour details →",
                          font=ctk.CTkFont(size=10, weight="bold"),
                          fg_color=node["color"], text_color="white",
                          width=140, height=22, corner_radius=11,
                          command=lambda n=node: self._show_node_detail(win, n, module_name)).pack(side="right")

            kw_frame = ctk.CTkFrame(inner, fg_color="transparent")
            kw_frame.pack(fill="x", pady=(4, 0))
            for idx, item in enumerate(node["items"][:4]):
                kw = item.split(":")[0].split("(")[0].split("—")[0].strip()[:20]
                tag = ctk.CTkButton(kw_frame, text=kw,
                                   font=ctk.CTkFont(size=9, weight="bold"),
                                   fg_color=node["color"], text_color="white",
                                   hover_color="#334155",
                                   width=len(kw)*7+14, height=20, corner_radius=8,
                                   command=lambda n=node, ii=idx: self._show_item_detail(win, n, ii, module_name))
                tag.pack(side="left", padx=(0, 4), pady=(0, 2))

        ctk.CTkButton(scroll, text="Fermer", command=win.destroy,
                      fg_color=COLORS["primary"],
                      font=ctk.CTkFont(size=13, weight="bold"),
                      height=38, corner_radius=19).pack(pady=(0, 8))

    def _show_item_detail(self, parent, node, item_idx, module_name):
        win = ctk.CTkToplevel(parent)
        win.title(f"{node['label']} — {module_name}")
        win.geometry("600x500")
        win.minsize(400, 300)

        header = ctk.CTkFrame(win, fg_color=node["color"], height=50, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text=f"  {node['icon']}  {node['label']}  —  {node['items'][item_idx].split(':')[0].split('(')[0].strip()[:30]}",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="white").pack(side="left", padx=16)

        scroll = ctk.CTkScrollableFrame(win, fg_color=COLORS["bg"])
        scroll.pack(fill="both", expand=True, padx=12, pady=12)

        detail_frame = ctk.CTkFrame(scroll, fg_color="white", corner_radius=14,
                                    border_width=1, border_color=COLORS["card_border"])
        detail_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(detail_frame, text="📖 Résumé détaillé",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", padx=16, pady=(14, 8))

        ctk.CTkLabel(detail_frame, text=node.get("details", ""),
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text"],
                     wraplength=520, justify="left").pack(anchor="w", padx=16, pady=(0, 4))

        items_frame = ctk.CTkFrame(detail_frame, fg_color=COLORS["purple_bg"],
                                   corner_radius=10)
        items_frame.pack(fill="x", padx=16, pady=(4, 14))

        ctk.CTkLabel(items_frame, text="📌 Points clés",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=COLORS["purple"]).pack(anchor="w", padx=12, pady=(8, 4))

        for i, item in enumerate(node["items"]):
            bg = COLORS["accent_light"] if i == item_idx else "transparent"
            fg_color = COLORS["accent"] if i == item_idx else COLORS["text_sec"]
            prefix = "▶ " if i == item_idx else "  •  "
            frame = ctk.CTkFrame(items_frame, fg_color=bg, corner_radius=6)
            frame.pack(fill="x", padx=8, pady=(0, 2))
            ctk.CTkLabel(frame, text=f"{prefix}{item}",
                         font=ctk.CTkFont(size=11, weight="bold" if i == item_idx else "normal"),
                         text_color=fg_color,
                         anchor="w", wraplength=480,
                         justify="left").pack(fill="x", padx=8, pady=4)

        ctk.CTkButton(scroll, text="Fermer", command=win.destroy,
                      fg_color=node["color"],
                      font=ctk.CTkFont(size=13, weight="bold"),
                      height=36, corner_radius=18).pack(pady=(0, 8))

    def _show_node_detail(self, parent, node, module_name):
        win = ctk.CTkToplevel(parent)
        win.title(f"{node['label']} — {module_name}")
        win.geometry("600x500")
        win.minsize(400, 300)

        header = ctk.CTkFrame(win, fg_color=node["color"], height=50, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text=f"  {node['icon']}  {node['label']}",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="white").pack(side="left", padx=16)

        scroll = ctk.CTkScrollableFrame(win, fg_color=COLORS["bg"])
        scroll.pack(fill="both", expand=True, padx=12, pady=12)

        detail_frame = ctk.CTkFrame(scroll, fg_color="white", corner_radius=14,
                                    border_width=1, border_color=COLORS["card_border"])
        detail_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(detail_frame, text="📖 Résumé détaillé",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", padx=16, pady=(14, 8))

        ctk.CTkLabel(detail_frame, text=node.get("details", ""),
                     font=ctk.CTkFont(size=12),
                     text_color=COLORS["text"],
                     wraplength=520, justify="left").pack(anchor="w", padx=16, pady=(0, 4))

        ctk.CTkLabel(detail_frame, text="",
                     font=ctk.CTkFont(size=10)).pack()

        items_frame = ctk.CTkFrame(detail_frame, fg_color=COLORS["purple_bg"],
                                   corner_radius=10)
        items_frame.pack(fill="x", padx=16, pady=(4, 14))

        ctk.CTkLabel(items_frame, text=" Points clés",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=COLORS["purple"]).pack(anchor="w", padx=12, pady=(8, 4))

        for item in node["items"]:
            ctk.CTkLabel(items_frame, text=f"  •  {item}",
                         font=ctk.CTkFont(size=11),
                         text_color=COLORS["text_sec"],
                         anchor="w", wraplength=480,
                         justify="left").pack(fill="x", padx=12, pady=(0, 2))

        ctk.CTkLabel(items_frame, text="",
                     font=ctk.CTkFont(size=6)).pack()

        ctk.CTkButton(scroll, text="Fermer", command=win.destroy,
                      fg_color=node["color"],
                      font=ctk.CTkFont(size=13, weight="bold"),
                      height=36, corner_radius=18).pack(pady=(0, 8))

    # ─────────────────────── QUIZ ENGINE (shared) ───────────────────────

    def _quiz_flow(self, title, questions, module_name, on_back):
        self._quiz_title = title
        self._quiz_questions = questions
        self._quiz_module_name = module_name
        self._quiz_total = len(questions)
        self._quiz_idx = 0
        self._quiz_score = 0
        self._quiz_answered = False
        self._quiz_wrong_list = []
        self._quiz_user_answers = []
        self._quiz_back = on_back

        mf = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        mf.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        mf.grid_rowconfigure(3, weight=1)
        mf.grid_columnconfigure(0, weight=1)

        self._make_header(mf, title, "📝", lambda: self._back_to(on_back))

        pf = ctk.CTkFrame(mf, fg_color=COLORS["card_bg"], corner_radius=14,
                          border_width=1, border_color=COLORS["card_border"])
        pf.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        pf.grid_columnconfigure(1, weight=1)
        self._quiz_q_counter = ctk.CTkLabel(pf, text=f"Question 1 / {self._quiz_total}",
                                  font=ctk.CTkFont(size=13, weight="bold"),
                                  text_color=COLORS["primary"])
        self._quiz_q_counter.grid(row=0, column=0, padx=16, pady=12, sticky="w")
        self._quiz_q_bar = ctk.CTkProgressBar(pf, height=10, corner_radius=5, fg_color="#E8ECF0",
                                    progress_color=COLORS["accent"], determinate_speed=0.5)
        self._quiz_q_bar.grid(row=0, column=1, padx=(0, 16), pady=12, sticky="ew")
        self._quiz_q_bar.set(1.0 / self._quiz_total)

        card = ctk.CTkFrame(mf, fg_color=COLORS["card_bg"], corner_radius=16,
                            border_width=1, border_color=COLORS["card_border"])
        card.grid(row=2, column=0, sticky="nsew", pady=(0, 14))
        card.grid_columnconfigure(0, weight=1)
        self._quiz_q_label = ctk.CTkLabel(card, text="", font=ctk.CTkFont(size=16, weight="bold"),
                                text_color=COLORS["text"], wraplength=780, justify="left")
        self._quiz_q_label.grid(row=0, column=0, padx=24, pady=(22, 14), sticky="w")
        of = ctk.CTkFrame(card, fg_color="transparent")
        of.grid(row=1, column=0, padx=24, pady=(0, 10), sticky="nsew")
        of.grid_columnconfigure(0, weight=1)
        self._quiz_opt_btns = []
        for j in range(4):
            btn = ctk.CTkButton(of, text="", font=ctk.CTkFont(size=14),
                                fg_color=COLORS["card_bg"], text_color=COLORS["text"],
                                border_width=2, border_color=COLORS["card_border"],
                                hover_color=COLORS["accent_light"],
                                anchor="w", height=48, corner_radius=12, state="normal")
            btn.configure(command=lambda k=j: self._on_option(k))
            btn.grid(row=j, column=0, sticky="ew", pady=4)
            self._quiz_opt_btns.append(btn)

        self._quiz_next_btn = ctk.CTkButton(mf, text="Question suivante →",
                                  font=ctk.CTkFont(size=15, weight="bold"),
                                  fg_color=COLORS["accent"], hover_color="#1D4ED8",
                                  height=44, corner_radius=22,
                                  state="disabled")
        self._quiz_next_btn.grid(row=3, column=0, pady=(8, 0))

        self._show_q()

    def _show_q(self):
        idx = self._quiz_idx
        q = self._quiz_questions[idx]
        total = self._quiz_total
        self._quiz_q_label.configure(text=f"Question {idx + 1} / {total}\n\n{q['question']}")
        self._quiz_q_counter.configure(text=f"Question {idx + 1} / {total}")
        self._quiz_q_bar.set((idx + 1) / total)
        self._quiz_answered = False
        self._quiz_next_btn.configure(state="disabled")
        for j, btn in enumerate(self._quiz_opt_btns):
            btn.configure(text=f"  {chr(65 + j)}.  {q['options'][j]}",
                          fg_color=COLORS["card_bg"], border_color=COLORS["card_border"],
                          text_color=COLORS["text"], state="normal")

    def _on_option(self, j):
        if self._quiz_answered:
            return
        idx = self._quiz_idx
        q = self._quiz_questions[idx]
        correct_idx = q["correct"]
        is_correct = j == correct_idx
        self._quiz_answered = True
        self._quiz_user_answers.append((idx, j, is_correct))
        for k, btn in enumerate(self._quiz_opt_btns):
            btn.configure(state="disabled")
        # Highlight selected option
        self._quiz_opt_btns[j].configure(fg_color=COLORS["primary_light"],
                                          border_color=COLORS["accent"])
        if is_correct:
            self._quiz_score += 1
        else:
            if idx not in self._quiz_wrong_list:
                self._quiz_wrong_list.append(idx)
        if idx < self._quiz_total - 1:
            self._quiz_next_btn.configure(state="normal", text="Question suivante \u2192",
                                          command=self._on_next)
        else:
            self._quiz_next_btn.configure(state="normal", text="Voir les résultats",
                                          command=self._show_results)

    def _on_next(self):
        self._quiz_idx += 1
        self._show_q()

    def _show_results(self):
        self.clear_main()
        rf = self.main_frame
        rf.grid_rowconfigure(0, weight=1)
        rf.grid_columnconfigure(0, weight=1)

        rsc = ctk.CTkScrollableFrame(rf, fg_color="transparent")
        rsc.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        rsc.grid_columnconfigure(0, weight=1)

        pct = round(self._quiz_score / self._quiz_total * 100)

        # Header with gradient
        hf = ctk.CTkFrame(rsc, fg_color=COLORS["primary"], corner_radius=16, height=100)
        hf.pack(fill="x", pady=(0, 16))
        hf.grid_propagate(False)
        hf.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(hf, text="📊 Résultats",
                     font=ctk.CTkFont(size=24, weight="bold"),
                     text_color="#FFFFFF").grid(row=0, column=0, pady=(16, 0))
        ctk.CTkLabel(hf, text=f"{self._quiz_title}",
                     font=ctk.CTkFont(size=13),
                     text_color="#B8D4FE").grid(row=1, column=0, pady=(0, 16))

        # Score card
        sc = ctk.CTkFrame(rsc, fg_color=COLORS["card_bg"], corner_radius=20,
                          border_width=0)
        sc.pack(fill="x", padx=10, pady=(0, 20))
        sc.grid_columnconfigure(0, weight=1)

        bar_color = COLORS["success"] if pct >= 75 else (COLORS["warning"] if pct >= 50 else COLORS["danger"])
        ctk.CTkLabel(sc, text=str(pct) + "%",
                     font=ctk.CTkFont(size=64, weight="bold"),
                     text_color=bar_color).grid(row=0, column=0, pady=(20, 0))
        ctk.CTkLabel(sc, text=f"{self._quiz_score} / {self._quiz_total} bonnes réponses",
                     font=ctk.CTkFont(size=15), text_color=COLORS["text_sec"]
                     ).grid(row=1, column=0, pady=(0, 10))
        bar = ctk.CTkProgressBar(sc, height=14, corner_radius=7, fg_color="#E8ECF0",
                                  progress_color=bar_color,
                                  determinate_speed=0.5)
        bar.grid(row=2, column=0, sticky="ew", padx=40, pady=(0, 8))
        bar.set(pct / 100.0)

        stars_count = 3 if pct >= 90 else 2 if pct >= 60 else 1
        ctk.CTkLabel(sc, text="⭐" * stars_count, font=ctk.CTkFont(size=24)
                     ).grid(row=3, column=0, pady=(0, 6))
        msg = ("Excellent !" if pct >= 90 else "Très bien !" if pct >= 75
               else "Bien !" if pct >= 60 else "Des révisions sont nécessaires.")
        ctk.CTkLabel(sc, text=msg, font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=COLORS["primary"]).grid(row=4, column=0, pady=(0, 20))

        review_frame = ctk.CTkFrame(rsc, fg_color="transparent")
        review_frame.pack(fill="x", padx=20, pady=(0, 16))
        ctk.CTkLabel(review_frame, text="Détail des questions",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=COLORS["primary"]).pack(anchor="w", pady=(0, 8))
        for idx, chosen, correct_flag in self._quiz_user_answers:
            q = self._quiz_questions[idx]
            qf = ctk.CTkFrame(review_frame, fg_color=COLORS["card_bg"], corner_radius=10,
                              border_width=1, border_color=COLORS["card_border"])
            qf.pack(fill="x", pady=3)
            icon = "\u2705" if correct_flag else "\u274c"
            color = COLORS["success"] if correct_flag else COLORS["danger"]
            ctk.CTkLabel(qf, text=f"{icon}  Question {idx+1} — "
                        f"Votre réponse : {chr(65+chosen)}. {q['options'][chosen]}",
                        font=ctk.CTkFont(size=12), text_color=color,
                        wraplength=740, justify="left").pack(anchor="w", padx=12, pady=(8, 2))
            if not correct_flag:
                correct_idx = q["correct"]
                ctk.CTkLabel(qf, text=f"    Bonne réponse : {chr(65+correct_idx)}. {q['options'][correct_idx]}",
                            font=ctk.CTkFont(size=11), text_color=COLORS["text_sec"],
                            wraplength=740, justify="left").pack(anchor="w", padx=12, pady=(0, 2))
            ctk.CTkLabel(qf, text=f"    {q['explanation']}",
                        font=ctk.CTkFont(size=11), text_color=COLORS["text_sec"],
                        wraplength=740, justify="left").pack(anchor="w", padx=12, pady=(0, 8))

        session_name = self._quiz_module_name if self._quiz_module_name else self._quiz_title
        save_quiz_session(self.student_id, session_name, self._quiz_score, self._quiz_total,
                          json.dumps([{"q": i, "correct": self._quiz_questions[i]["correct"]}
                                      for i in range(len(self._quiz_questions))]))
        update_progress(self.student_id, session_name, self._quiz_score, self._quiz_total)

        br = ctk.CTkFrame(rsc, fg_color="transparent")
        br.pack(pady=(8, 6))
        bi = ctk.CTkFrame(br, fg_color="transparent")
        bi.pack()

        if self._quiz_wrong_list:
            ctk.CTkButton(bi, text="\U0001f504 Revoir les questions incorrectes",
                          command=lambda: self._retry_questions(
                              self._quiz_title, self._quiz_wrong_list,
                              self._quiz_questions, self._quiz_back),
                          fg_color=COLORS["warning"], font=ctk.CTkFont(size=14, weight="bold"),
                          height=40, corner_radius=20, hover_color="#F57C00").pack(pady=4)
        ctk.CTkButton(bi, text="\U0001f4da Retour", command=self.show_home,
                      fg_color=COLORS["primary"],
                      font=ctk.CTkFont(size=14, weight="bold"),
                      height=40, corner_radius=20).pack(pady=4)

    def _back_to(self, target):
        self.clear_main()
        target()

    def show_quiz(self, module_name):
        questions = get_quiz(module_name, shuffle=True)
        if not questions:
            self.show_home()
            return
        self.clear_main()
        self._quiz_flow(f"Quiz — {module_name}", questions, module_name,
                        lambda: self.show_module(module_name))

    def _retry_questions(self, title, indices, all_questions, on_back):
        retry_qs = [all_questions[i] for i in indices if i < len(all_questions)]
        if not retry_qs:
            return
        self.clear_main()
        self._quiz_flow(f"Révision — {title}", retry_qs, None, on_back)

    # ─────────────────────── FINAL EXAM ───────────────────────

    def show_final_exam(self):
        if not self.student_id:
            return
        all_qs = []
        for mod in MODULES_ORDER:
            qs = load_questions(mod)
            all_qs.extend(qs)
        random.shuffle(all_qs)
        selected = all_qs[:20]
        self.clear_main()
        self._quiz_flow("Examen final (20 questions)", selected, "Examen final", self.show_home)

    # ─────────────────────── COURSES (student) ───────────────────────

    def show_courses(self):
        if not self.student_id:
            return
        self.clear_main()
        f = self.main_frame
        cf = ctk.CTkFrame(f, fg_color="transparent")
        cf.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        cf.grid_rowconfigure(1, weight=1)
        cf.grid_columnconfigure(0, weight=1)

        self._make_header(cf, "Cours disponibles", "📖", self.show_home)

        courses = get_courses()
        scroll = ctk.CTkScrollableFrame(cf, fg_color="transparent")
        scroll.grid(row=1, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        if not courses:
            ctk.CTkLabel(scroll, text="📭 Aucun cours disponible pour le moment.",
                         font=ctk.CTkFont(size=14),
                         text_color=COLORS["text_muted"]).pack(pady=40)
        else:
            for c in courses:
                cf_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"], corner_radius=14,
                                       border_width=1, border_color=COLORS["card_border"])
                cf_card.pack(fill="x", pady=5, padx=10)
                cf_card.grid_columnconfigure(1, weight=1)
                ctk.CTkLabel(cf_card, text="📄", font=ctk.CTkFont(size=28)
                             ).grid(row=0, column=0, rowspan=2, padx=(14, 8), pady=12)
                ctk.CTkLabel(cf_card, text=c["title"], font=ctk.CTkFont(size=15, weight="bold"),
                             text_color=COLORS["primary"]).grid(row=0, column=1, sticky="w", pady=(10, 0))
                ctk.CTkLabel(cf_card, text=f"Ajouté le {c['uploaded_at']}",
                             font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]
                             ).grid(row=1, column=1, sticky="w", pady=(0, 10))
                ctk.CTkButton(cf_card, text="\U0001f441 Ouvrir",
                              command=lambda p=c["filepath"]: self._open_pdf(p),
                              fg_color=COLORS["primary"], width=80, height=30,
                              font=ctk.CTkFont(size=12, weight="bold"),
                              corner_radius=15).grid(row=0, column=2, rowspan=2, padx=(8, 14))

    @staticmethod
    def _open_pdf(path):
        if os.path.exists(path):
            if os.name == "posix":
                subprocess.run(["open", path])
            else:
                os.startfile(path)

    # ─────────────────────── TEACHER PANEL ───────────────────────

    def show_teacher_panel(self, authenticated=False, back=None, tab=0):
        self.clear_main()
        f = self.main_frame

        tpf = ctk.CTkFrame(f, fg_color="transparent")
        tpf.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        tpf.grid_columnconfigure(0, weight=1)
        tpf.grid_rowconfigure(2, weight=1)

        back_target = back or self.show_landing
        self._make_header(tpf, "Espace enseignant", "👨‍🏫", back_target)

        content_area = ctk.CTkFrame(tpf, fg_color="transparent")
        content_area.grid(row=2, column=0, sticky="nsew")
        content_area.grid_columnconfigure(0, weight=1)
        content_area.grid_rowconfigure(1, weight=1)

        show_authenticated = authenticated

        if not authenticated:
            pw_frame = ctk.CTkFrame(tpf, fg_color=COLORS["card_bg"], corner_radius=16,
                                     border_width=1, border_color=COLORS["card_border"])
            pw_frame.grid(row=1, column=0, sticky="ew", pady=(0, 16))
            pw_frame.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(pw_frame, text="🔐 Accès enseignant",
                         font=ctk.CTkFont(size=18, weight="bold"),
                         text_color=COLORS["primary"]).grid(row=0, column=0, pady=(18, 4))
            ctk.CTkLabel(pw_frame, text="Entrez le mot de passe pour accéder à la gestion",
                         font=ctk.CTkFont(size=13),
                         text_color=COLORS["text_sec"]).grid(row=1, column=0, pady=(0, 10))

            pw_var = ctk.StringVar()
            pw_entry = ctk.CTkEntry(pw_frame, show="*", width=260,
                                     font=ctk.CTkFont(size=14), textvariable=pw_var,
                                     corner_radius=10, border_width=2,
                                     border_color=COLORS["card_border"],
                                     placeholder_text="Mot de passe")
            pw_entry.grid(row=2, column=0, pady=(0, 8))

            def try_access():
                if check_teacher_password(pw_var.get()):
                    pw_frame.grid_remove()
                    render_content()
                else:
                    ctk.CTkLabel(pw_frame, text="❌ Mot de passe incorrect",
                                 font=ctk.CTkFont(size=12), text_color=COLORS["danger"]
                                 ).grid(row=3, column=0, pady=(0, 10))

            ctk.CTkButton(pw_frame, text="Valider", command=try_access,
                          fg_color=COLORS["accent"], hover_color="#1D4ED8",
                          font=ctk.CTkFont(size=14, weight="bold"),
                          width=140, height=36, corner_radius=20).grid(row=4, column=0, pady=(0, 18))
            pw_entry.bind("<Return>", lambda e: try_access())
        else:
            show_authenticated = True

        # ── Tab bar ──
        tab_bar = ctk.CTkFrame(tpf, fg_color="transparent")
        tab_bar.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        current_tab = [tab]

        def switch_tab(idx):
            current_tab[0] = idx
            render_content()

        tabs = [
            ("📄  Cours", COLORS["primary"]),
            ("❓  Questions", COLORS["accent"]),
            ("📊  Résultats", COLORS["purple"]),
            ("📋  Absences", COLORS["danger"]),
            ("👥  Étudiants", COLORS["teal"]),
            ("🗺️  Cartes", COLORS["warning"]),
        ]

        tab_btns = []
        for i, (lbl, clr) in enumerate(tabs):
            btn = ctk.CTkButton(tab_bar, text=lbl,
                                command=lambda i2=i: switch_tab(i2),
                                fg_color=clr if i == current_tab[0] else "transparent",
                                text_color=clr,
                                border_width=2, border_color=clr,
                                font=ctk.CTkFont(size=13, weight="bold"),
                                width=120, height=34, corner_radius=18,
                                hover_color=clr + "20")
            btn.pack(side="left", padx=4)
            tab_btns.append(btn)

        # ── Content panels ──
        panel_frame = ctk.CTkFrame(content_area, fg_color="transparent")
        panel_frame.grid(row=1, column=0, sticky="nsew")
        panel_frame.grid_columnconfigure(0, weight=1)
        panel_frame.grid_rowconfigure(0, weight=1)

        def render_content():
            for w in panel_frame.winfo_children():
                w.destroy()
            for i, btn in enumerate(tab_btns):
                clr = tabs[i][1]
                btn.configure(fg_color=clr if i == current_tab[0] else "transparent")
            idx = current_tab[0]
            if idx == 0:
                render_courses()
            elif idx == 1:
                render_questions()
            elif idx == 2:
                render_results()
            elif idx == 3:
                render_attendance()
            elif idx == 4:
                render_students()
            else:
                render_concept_maps()

        # ── TAB 0: Courses ──
        def render_courses():
            scroll = ctk.CTkScrollableFrame(panel_frame, fg_color="transparent")
            scroll.grid(row=0, column=0, sticky="nsew")
            scroll.grid_columnconfigure(0, weight=1)

            upload_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"],
                                       corner_radius=12, border_width=1,
                                       border_color=COLORS["card_border"])
            upload_card.pack(fill="x", pady=(0, 16))
            ctk.CTkLabel(upload_card, text="Ajouter un cours (PDF)",
                         font=ctk.CTkFont(size=15, weight="bold"),
                         text_color=COLORS["primary"]).pack(padx=20, pady=(14, 6))

            title_var = ctk.StringVar()
            ctk.CTkEntry(upload_card, width=350, placeholder_text="Titre du cours",
                         font=ctk.CTkFont(size=14), textvariable=title_var).pack(pady=(0, 6))
            path_var = ctk.StringVar()
            ctk.CTkEntry(upload_card, width=350, placeholder_text="Chemin du fichier PDF",
                         font=ctk.CTkFont(size=12), textvariable=path_var,
                         state="readonly").pack(pady=(0, 6))

            def browse_file():
                fp = filedialog.askopenfilename(
                    title="Sélectionner un fichier PDF",
                    filetypes=[("Fichiers PDF", "*.pdf"), ("Tous", "*.*")]
                )
                if fp:
                    path_var.set(fp)

            def do_upload():
                src = path_var.get()
                t = title_var.get().strip()
                if not src or not t:
                    messagebox.showwarning("Erreur", "Veuillez remplir tous les champs.")
                    return
                if not os.path.exists(src):
                    messagebox.showerror("Erreur", "Fichier introuvable.")
                    return
                import shutil
                fname = os.path.basename(src)
                dst = os.path.join(COURSES_DIR, fname)
                shutil.copy2(src, dst)
                add_course(t, fname, dst)
                messagebox.showinfo("Succès", f"Cours « {t} » ajouté !")
                title_var.set("")
                path_var.set("")
                refresh_course_list()

            br = ctk.CTkFrame(upload_card, fg_color="transparent")
            br.pack(pady=(6, 14))
            ctk.CTkButton(br, text="\U0001f4c2 Parcourir", command=browse_file,
                          fg_color=COLORS["text_sec"], width=120, corner_radius=18,
                          font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=4)
            ctk.CTkButton(br, text="\U0001f4e4 Ajouter", command=do_upload,
                          fg_color=COLORS["primary"], width=120, corner_radius=18,
                          font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=4)

            list_container = ctk.CTkFrame(scroll, fg_color="transparent")
            list_container.pack(fill="x")
            list_container.grid_columnconfigure(0, weight=1)

            def refresh_course_list():
                for w in list_container.winfo_children():
                    w.destroy()
                courses = get_courses()
                if not courses:
                    ctk.CTkLabel(list_container, text="Aucun cours ajouté.",
                                 font=ctk.CTkFont(size=13),
                                 text_color=COLORS["text_muted"]).pack(pady=20)
                else:
                    for c in courses:
                        cf = ctk.CTkFrame(list_container, fg_color=COLORS["card_bg"],
                                          corner_radius=8, border_width=1,
                                          border_color=COLORS["card_border"])
                        cf.pack(fill="x", pady=3)
                        cf.grid_columnconfigure(1, weight=1)
                        ctk.CTkLabel(cf, text="\U0001f4c4", font=ctk.CTkFont(size=18)
                                     ).grid(row=0, column=0, padx=(10, 6), pady=8)
                        ctk.CTkLabel(cf, text=c["title"],
                                     font=ctk.CTkFont(size=13, weight="bold"),
                                     text_color=COLORS["text"]
                                     ).grid(row=0, column=1, sticky="w")
                        ctk.CTkButton(cf, text="\u2716 Supprimer",
                                      command=lambda cid=c["id"]: [delete_course(cid), refresh_course_list()],
                                      fg_color=COLORS["danger"], width=80, height=28,
                                      font=ctk.CTkFont(size=11, weight="bold"),
                                      corner_radius=14).grid(row=0, column=2, padx=(8, 10))

            refresh_course_list()

        # ── TAB 1: Questions ──
        def render_questions():
            scroll = ctk.CTkScrollableFrame(panel_frame, fg_color="transparent")
            scroll.grid(row=0, column=0, sticky="nsew")
            scroll.grid_columnconfigure(0, weight=1)

            mod_var = ctk.StringVar(value=MODULES_ORDER[0])
            mod_frame = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"],
                                     corner_radius=12, border_width=1,
                                     border_color=COLORS["card_border"])
            mod_frame.pack(fill="x", pady=(0, 12))
            ctk.CTkLabel(mod_frame, text="Module :",
                         font=ctk.CTkFont(size=14, weight="bold"),
                         text_color=COLORS["text"]).pack(side="left", padx=(16, 8), pady=12)
            mod_menu = ctk.CTkOptionMenu(mod_frame, values=MODULES_ORDER,
                                         variable=mod_var,
                                         font=ctk.CTkFont(size=13),
                                         fg_color=COLORS["primary"],
                                         button_color=COLORS["primary"])
            mod_menu.pack(side="left", pady=12)

            q_list_frame = ctk.CTkFrame(scroll, fg_color="transparent")
            q_list_frame.pack(fill="x")
            q_list_frame.grid_columnconfigure(0, weight=1)

            def refresh_q_list():
                for w in q_list_frame.winfo_children():
                    w.destroy()
                mod = mod_var.get()
                qs = load_questions(mod)
                if not qs:
                    ctk.CTkLabel(q_list_frame, text="Aucune question pour ce module.",
                                 font=ctk.CTkFont(size=13),
                                 text_color=COLORS["text_muted"]).pack(pady=20)
                else:
                    ctk.CTkLabel(q_list_frame, text=f"{len(qs)} question(s)",
                                 font=ctk.CTkFont(size=13, weight="bold"),
                                 text_color=COLORS["primary"]
                                 ).pack(anchor="w", pady=(0, 6))
                    for idx, q in enumerate(qs):
                        q_card = ctk.CTkFrame(q_list_frame, fg_color=COLORS["card_bg"],
                                              corner_radius=8, border_width=1,
                                              border_color=COLORS["card_border"])
                        q_card.pack(fill="x", pady=3)
                        q_card.grid_columnconfigure(0, weight=1)
                        txt = q["question"][:80] + ("..." if len(q["question"]) > 80 else "")
                        ctk.CTkLabel(q_card, text=f"{idx+1}. {txt}",
                                     font=ctk.CTkFont(size=12),
                                     text_color=COLORS["text"],
                                     wraplength=500, justify="left"
                                     ).grid(row=0, column=0, sticky="w", padx=12, pady=8)
                        ctk.CTkButton(q_card, text="\u2716",
                                      command=lambda i=idx, m=mod: [
                                          delete_question(m, i), refresh_q_list()
                                      ],
                                      fg_color=COLORS["danger"], width=36, height=28,
                                      font=ctk.CTkFont(size=12, weight="bold"),
                                      corner_radius=14).grid(row=0, column=1, padx=(4, 8))

            add_frame = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"],
                                     corner_radius=12, border_width=1,
                                     border_color=COLORS["card_border"])
            add_frame.pack(fill="x", pady=(12, 0))
            ctk.CTkLabel(add_frame, text="Ajouter une question",
                         font=ctk.CTkFont(size=15, weight="bold"),
                         text_color=COLORS["primary"]).pack(padx=20, pady=(14, 6))

            q_var = ctk.StringVar()
            ctk.CTkEntry(add_frame, width=500, placeholder_text="Question",
                         font=ctk.CTkFont(size=13), textvariable=q_var).pack(pady=3)
            opt_vars = []
            for label in ["Option A", "Option B", "Option C", "Option D"]:
                v = ctk.StringVar()
                ctk.CTkEntry(add_frame, width=500, placeholder_text=label,
                             font=ctk.CTkFont(size=13), textvariable=v).pack(pady=2)
                opt_vars.append(v)
            correct_var = ctk.StringVar(value="0")
            cf2 = ctk.CTkFrame(add_frame, fg_color="transparent")
            cf2.pack(pady=6)
            ctk.CTkLabel(cf2, text="Bonne réponse :",
                         font=ctk.CTkFont(size=13, weight="bold"),
                         text_color=COLORS["text"]).pack(side="left", padx=(0, 8))
            ctk.CTkOptionMenu(cf2, values=["A (0)", "B (1)", "C (2)", "D (3)"],
                              variable=correct_var,
                              font=ctk.CTkFont(size=12),
                              width=100, fg_color=COLORS["accent"],
                              button_color=COLORS["accent"]).pack(side="left")

            expl_var = ctk.StringVar()
            ctk.CTkEntry(add_frame, width=500, placeholder_text="Explication",
                         font=ctk.CTkFont(size=13), textvariable=expl_var).pack(pady=3)

            def do_add_q():
                mod = mod_var.get()
                q_text = q_var.get().strip()
                opts = [v.get().strip() for v in opt_vars]
                expl = expl_var.get().strip()
                if not q_text or any(not o for o in opts) or not expl:
                    messagebox.showwarning("Erreur", "Tous les champs sont obligatoires.")
                    return
                correct = int(correct_var.get())
                add_question(mod, {
                    "question": q_text,
                    "options": opts,
                    "correct": correct,
                    "explanation": expl,
                })
                q_var.set("")
                for v in opt_vars:
                    v.set("")
                expl_var.set("")
                messagebox.showinfo("Succès", "Question ajoutée !")
                refresh_q_list()

            ctk.CTkButton(add_frame, text="\u2795 Ajouter la question",
                          command=do_add_q,
                          fg_color=COLORS["success"],
                          font=ctk.CTkFont(size=14, weight="bold"),
                          height=36, corner_radius=18).pack(pady=(8, 14))

            mod_var.trace_add("write", lambda *_: refresh_q_list())
            refresh_q_list()

        # ── TAB 2: Results ──
        def render_results():
            scroll = ctk.CTkScrollableFrame(panel_frame, fg_color="transparent")
            scroll.grid(row=0, column=0, sticky="nsew")
            scroll.grid_columnconfigure(0, weight=1)

            students = get_all_students()
            if not students:
                ctk.CTkLabel(scroll, text="Aucun étudiant inscrit.",
                             font=ctk.CTkFont(size=14),
                             text_color=COLORS["text_muted"]).pack(pady=30)
                return

            ctk.CTkLabel(scroll, text=f"{len(students)} étudiant(s) inscrit(s)",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color=COLORS["primary"]).pack(anchor="w", pady=(0, 12))

            for s in students:
                card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"],
                                    corner_radius=10, border_width=1,
                                    border_color=COLORS["card_border"])
                card.pack(fill="x", pady=4)
                card.grid_columnconfigure(0, weight=1)

                name_label = ctk.CTkLabel(card,
                    text=f"\U0001f393  {s['name']}",
                    font=ctk.CTkFont(size=15, weight="bold"),
                    text_color=COLORS["primary"])
                name_label.grid(row=0, column=0, sticky="w", padx=14, pady=(10, 2))

                stats = []
                if s["total_answered"] > 0:
                    pct = round(s["total_correct"] / s["total_answered"] * 100)
                    stats.append(f"{pct}% de réussite")
                stats.append(f"{s['modules_attempted']} module(s)")
                stats.append(f"{s['quiz_count']} quiz")
                ctk.CTkLabel(card,
                    text="  |  ".join(stats),
                    font=ctk.CTkFont(size=12),
                    text_color=COLORS["text_sec"]
                ).grid(row=1, column=0, sticky="w", padx=14, pady=(0, 4))

                if s["total_answered"] > 0:
                    pb = ctk.CTkProgressBar(card, height=8, corner_radius=4,
                                            fg_color="#E8ECF0",
                                            progress_color=COLORS["success"],
                                            determinate_speed=0.5)
                    pb.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 10))
                    pb.set(s["total_correct"] / max(s["total_answered"], 1))

                btn_frame = ctk.CTkFrame(card, fg_color="transparent")
                btn_frame.grid(row=0, column=1, rowspan=3, sticky="e", padx=(4, 10))
                ctk.CTkButton(btn_frame, text="\U0001f50d Détails",
                              command=lambda sid=s["id"], sn=s["name"]: show_student_detail(sid, sn),
                              fg_color=COLORS["accent"], width=80, height=28,
                              font=ctk.CTkFont(size=11, weight="bold"),
                              corner_radius=14).pack()

            def show_student_detail(sid, sname):
                top = ctk.CTkToplevel(self)
                top.title(f"Détails — {sname}")
                top.geometry("560x480")
                top.transient(self)
                top.grab_set()

                progress, sessions = get_student_details(sid)
                frame = ctk.CTkScrollableFrame(top, fg_color=COLORS["bg"])
                frame.pack(fill="both", expand=True, padx=14, pady=14)
                frame.grid_columnconfigure(0, weight=1)

                ctk.CTkLabel(frame, text=f"\U0001f393  {sname}",
                             font=ctk.CTkFont(size=18, weight="bold"),
                             text_color=COLORS["primary"]).pack(pady=(0, 12))

                for p in progress:
                    pf = ctk.CTkFrame(frame, fg_color=COLORS["card_bg"],
                                      corner_radius=8, border_width=1,
                                      border_color=COLORS["card_border"])
                    pf.pack(fill="x", pady=3)
                    pf.grid_columnconfigure(1, weight=1)
                    score = p["last_score"] or 0
                    color = COLORS["success"] if score >= 75 else (COLORS["warning"] if score >= 50 else COLORS["danger"])
                    ctk.CTkLabel(pf, text=p["module_name"],
                                 font=ctk.CTkFont(size=13, weight="bold"),
                                 text_color=COLORS["text"]
                                 ).grid(row=0, column=0, sticky="w", padx=12, pady=(8, 0))
                    ctk.CTkLabel(pf,
                                 text=f"{p['questions_correct']}/{p['questions_answered']} ({score}%)",
                                 font=ctk.CTkFont(size=12),
                                 text_color=color
                                 ).grid(row=0, column=1, sticky="e", padx=12, pady=(8, 0))
                    pb2 = ctk.CTkProgressBar(pf, height=6, corner_radius=3,
                                             fg_color="#E8ECF0",
                                             progress_color=color,
                                             determinate_speed=0.5)
                    pb2.grid(row=1, column=0, columnspan=2, sticky="ew", padx=12, pady=(4, 10))
                    pb2.set(score / 100.0)

                if sessions:
                    ctk.CTkLabel(frame, text="Dernières sessions",
                                 font=ctk.CTkFont(size=14, weight="bold"),
                                 text_color=COLORS["primary"]
                                 ).pack(anchor="w", pady=(10, 6))
                    for ses in sessions[:10]:
                        sf = ctk.CTkFrame(frame, fg_color=COLORS["card_bg"],
                                          corner_radius=6, border_width=1,
                                          border_color=COLORS["card_border"])
                        sf.pack(fill="x", pady=2)
                        ts = ses["completed_at"] or ""
                        ctk.CTkLabel(sf,
                            text=f"{ses['module_name']}  —  {ses['score']}/{ses['total']}  ({ts})",
                            font=ctk.CTkFont(size=12),
                            text_color=COLORS["text_sec"]
                        ).pack(padx=12, pady=6)

                ctk.CTkButton(top, text="Fermer", command=top.destroy,
                              fg_color=COLORS["primary"], width=100,
                              font=ctk.CTkFont(size=13, weight="bold"),
                              corner_radius=18).pack(pady=(8, 12))

        # ── TAB 3: Attendance (auto track login/logout) ──
        def render_attendance():
            scroll = ctk.CTkScrollableFrame(panel_frame, fg_color="transparent")
            scroll.grid(row=0, column=0, sticky="nsew")
            scroll.grid_columnconfigure(0, weight=1)

            students = get_all_students()
            if not students:
                ctk.CTkLabel(scroll, text="Aucun étudiant inscrit.",
                             font=ctk.CTkFont(size=14),
                             text_color=COLORS["text_muted"]).pack(pady=30)
                return

            from datetime import datetime as dt
            today = dt.now().strftime("%Y-%m-%d")

            # Date selector
            date_frame = ctk.CTkFrame(scroll, fg_color="transparent")
            date_frame.pack(fill="x", pady=(0, 10))
            ctk.CTkLabel(date_frame, text="Date :",
                         font=ctk.CTkFont(size=14, weight="bold"),
                         text_color=COLORS["primary"]).pack(side="left", padx=(0, 8))
            date_var = ctk.StringVar(value=today)
            date_entry = ctk.CTkEntry(date_frame, width=140,
                                      font=ctk.CTkFont(size=14),
                                      textvariable=date_var)
            date_entry.pack(side="left", padx=(0, 8))

            def refresh_attendance():
                for w in list_frame.winfo_children():
                    w.destroy()
                selected_date = date_var.get().strip()
                if not selected_date:
                    return

                logs = get_logs_for_date(selected_date)
                log_map = {}
                for log in logs:
                    sid = log["student_id"]
                    if sid not in log_map:
                        log_map[sid] = []
                    log_map[sid].append(log)

                for s in students:
                    sid = s["id"]
                    student_logs = log_map.get(sid, [])
                    card = ctk.CTkFrame(list_frame, fg_color=COLORS["card_bg"],
                                        corner_radius=8, border_width=1,
                                        border_color=COLORS["card_border"])
                    card.pack(fill="x", pady=2)
                    card.grid_columnconfigure(0, weight=1)

                    if student_logs:
                        first_in = student_logs[0]["login_time"][11:19]
                        last_out = ""
                        for lg in reversed(student_logs):
                            if lg["logout_time"]:
                                last_out = lg["logout_time"][11:19]
                                break
                        status_icon = "\u2705"
                        status_color = COLORS["success"]
                        time_text = f"\u2b55 Entr\u00e9e: {first_in}"
                        if last_out:
                            time_text += f"  |  \U0001f6aa Sortie: {last_out}"
                        ctk.CTkLabel(card, text=f"{s['name']}",
                                     font=ctk.CTkFont(size=14, weight="bold"),
                                     text_color=COLORS["primary"]
                                     ).grid(row=0, column=0, sticky="w", padx=12, pady=(6, 0))
                        ctk.CTkLabel(card, text=time_text,
                                     font=ctk.CTkFont(size=12),
                                     text_color=COLORS["text_sec"]
                                     ).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 2))
                        sessions_text = f"{len(student_logs)} session(s)"
                        ctk.CTkLabel(card, text=sessions_text,
                                     font=ctk.CTkFont(size=11),
                                     text_color=COLORS["text_muted"]
                                     ).grid(row=2, column=0, sticky="w", padx=12, pady=(0, 6))
                        ctk.CTkLabel(card, text=status_icon,
                                     font=ctk.CTkFont(size=20),
                                     text_color=status_color
                                     ).grid(row=0, column=1, rowspan=3, sticky="e", padx=(4, 12))
                    else:
                        ctk.CTkLabel(card, text=f"{s['name']}",
                                     font=ctk.CTkFont(size=14, weight="bold"),
                                     text_color=COLORS["text"]
                                     ).grid(row=0, column=0, sticky="w", padx=12, pady=(6, 2))
                        ctk.CTkLabel(card, text="\u274c Aucune connexion",
                                     font=ctk.CTkFont(size=12),
                                     text_color=COLORS["danger"]
                                     ).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 6))

            def go_today():
                date_var.set(today)
                refresh_attendance()

            btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
            btn_row.pack(fill="x", pady=(0, 10))
            ctk.CTkButton(btn_row, text="Actualiser",
                          command=refresh_attendance,
                          fg_color=COLORS["accent"],
                          font=ctk.CTkFont(size=12, weight="bold"),
                          width=100, height=30, corner_radius=15).pack(side="left", padx=(0, 6))
            ctk.CTkButton(btn_row, text="Aujourd'hui",
                          command=go_today,
                          fg_color=COLORS["primary"],
                          font=ctk.CTkFont(size=12, weight="bold"),
                          width=100, height=30, corner_radius=15).pack(side="left", padx=6)

            def clear_history():
                from tkinter import messagebox
                ok = messagebox.askyesno(
                    "Confirmation",
                    "Voulez-vous vraiment supprimer tout l'historique d'accès ?\nCette action est irréversible."
                )
                if ok:
                    clear_all_history()
                    refresh_attendance()

            ctk.CTkButton(btn_row, text="🗑 Effacer l'historique",
                          command=clear_history,
                          fg_color=COLORS["danger"],
                          font=ctk.CTkFont(size=12, weight="bold"),
                          width=140, height=30, corner_radius=15).pack(side="right", padx=6)

            list_frame = ctk.CTkFrame(scroll, fg_color="transparent")
            list_frame.pack(fill="x")
            list_frame.grid_columnconfigure(0, weight=1)

            date_entry.bind("<Return>", lambda e: refresh_attendance())
            refresh_attendance()

        # ── TAB 4: Student management ──
        def render_students():
            scroll = ctk.CTkScrollableFrame(panel_frame, fg_color="transparent")
            scroll.grid(row=0, column=0, sticky="nsew")
            scroll.grid_columnconfigure(0, weight=1)

            # Create student card
            create_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"],
                                       corner_radius=16, border_width=1,
                                       border_color=COLORS["card_border"])
            create_card.pack(fill="x", pady=(0, 16))
            create_card.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(create_card, text="👤 Créer un nouvel étudiant",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color=COLORS["primary"]).grid(row=0, column=0, pady=(16, 8))

            new_name_var = ctk.StringVar()
            ctk.CTkEntry(create_card, width=280, placeholder_text="Nom d'utilisateur",
                         font=ctk.CTkFont(size=14), textvariable=new_name_var,
                         corner_radius=10, border_width=2,
                         border_color=COLORS["card_border"]).grid(row=1, column=0)

            new_pw_var = ctk.StringVar()
            ctk.CTkEntry(create_card, width=280, placeholder_text="Mot de passe",
                         font=ctk.CTkFont(size=14), textvariable=new_pw_var, show="*",
                         corner_radius=10, border_width=2,
                         border_color=COLORS["card_border"]).grid(row=2, column=0, pady=(6, 0))

            create_err = ctk.StringVar()
            create_err_label = ctk.CTkLabel(create_card, text="",
                                            font=ctk.CTkFont(size=12),
                                            text_color=COLORS["danger"])
            create_err_label.grid(row=3, column=0)

            def do_create():
                name = new_name_var.get().strip()
                pw = new_pw_var.get()
                if not name or not pw:
                    create_err.set("Veuillez remplir tous les champs")
                    create_err_label.configure(textvariable=create_err)
                    return
                sid, err = create_student_with_password(name, pw)
                if err:
                    create_err.set(err)
                    create_err_label.configure(textvariable=create_err)
                    return
                create_err.set("")
                create_err_label.configure(text="")
                new_name_var.set("")
                new_pw_var.set("")
                refresh_list()
                ctk.CTkLabel(create_card, text="✅ Étudiant créé avec succès !",
                             font=ctk.CTkFont(size=12),
                             text_color=COLORS["success"]).grid(row=4, column=0, pady=(4, 0))

            ctk.CTkButton(create_card, text="➕ Créer l'étudiant",
                          command=do_create,
                          fg_color=COLORS["teal"], hover_color="#0F766E",
                          font=ctk.CTkFont(size=14, weight="bold"),
                          height=36, corner_radius=18).grid(row=5, column=0, pady=(10, 16))

            # Student list
            list_header = ctk.CTkFrame(scroll, fg_color="transparent")
            list_header.pack(fill="x", pady=(0, 8))
            ctk.CTkLabel(list_header, text="📋 Étudiants inscrits",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color=COLORS["primary"]).pack(side="left")

            list_frame = ctk.CTkFrame(scroll, fg_color="transparent")
            list_frame.pack(fill="x")
            list_frame.grid_columnconfigure(0, weight=1)

            reset_pw_vars = {}
            reset_pw_labels = {}

            def refresh_list():
                for w in list_frame.winfo_children():
                    w.destroy()
                students = get_all_students()
                if not students:
                    ctk.CTkLabel(list_frame, text="Aucun étudiant inscrit.",
                                 font=ctk.CTkFont(size=13),
                                 text_color=COLORS["text_muted"]).pack(pady=20)
                    return
                for s in students:
                    card = ctk.CTkFrame(list_frame, fg_color=COLORS["card_bg"],
                                        corner_radius=10, border_width=1,
                                        border_color=COLORS["card_border"])
                    card.pack(fill="x", pady=2)
                    card.grid_columnconfigure(0, weight=1)

                    ctk.CTkLabel(card, text=f"👤 {s['name']}",
                                 font=ctk.CTkFont(size=14, weight="bold"),
                                 text_color=COLORS["primary"]
                                 ).grid(row=0, column=0, sticky="w", padx=14, pady=(8, 0))
                    ctk.CTkLabel(card,
                        text=f"Quiz: {s['quiz_count']}  |  {s['modules_attempted']} modules",
                        font=ctk.CTkFont(size=11),
                        text_color=COLORS["text_sec"]
                    ).grid(row=1, column=0, sticky="w", padx=14, pady=(0, 8))

                    reset_frame = ctk.CTkFrame(card, fg_color="transparent")
                    reset_frame.grid(row=0, column=1, rowspan=2, sticky="e", padx=8)

                    rpw_var = ctk.StringVar()
                    rpw_entry = ctk.CTkEntry(reset_frame, width=120,
                                             placeholder_text="Nouveau mdp",
                                             font=ctk.CTkFont(size=11),
                                             textvariable=rpw_var, show="*",
                                             corner_radius=8, border_width=1,
                                             border_color=COLORS["card_border"])
                    rpw_entry.pack(side="left", padx=(0, 4))

                    rpw_err = ctk.StringVar()

                    def do_reset(sid=s["id"], var=rpw_var):
                        pw = var.get()
                        if not pw:
                            return
                        set_student_password(sid, pw)
                        var.set("")
                        ctk.CTkLabel(reset_frame, text="✅",
                                     font=ctk.CTkFont(size=14),
                                     text_color=COLORS["success"]).pack(side="left")

                    ctk.CTkButton(reset_frame, text="Réinitialiser",
                                  command=do_reset,
                                  fg_color=COLORS["warning"],
                                  font=ctk.CTkFont(size=10, weight="bold"),
                                  width=90, height=26, corner_radius=13).pack(side="left", padx=(0, 4))

                    def do_delete(sid=s["id"], sname=s["name"]):
                        from tkinter import messagebox
                        ok = messagebox.askyesno(
                            "Confirmation",
                            f"Supprimer définitivement l'étudiant « {sname} » ?\n"
                            "Tout son historique (quiz, progression, présence) sera effacé."
                        )
                        if ok:
                            delete_student(sid)
                            refresh_list()

                    ctk.CTkButton(reset_frame, text="Supprimer",
                                  command=do_delete,
                                  fg_color=COLORS["danger"],
                                  font=ctk.CTkFont(size=10, weight="bold"),
                                  width=80, height=26, corner_radius=13).pack(side="left")

            refresh_list()

        # ── Concept Maps management ──
        def render_concept_maps():
            scroll = ctk.CTkScrollableFrame(panel_frame, fg_color="transparent")
            scroll.grid(row=0, column=0, sticky="nsew")
            scroll.grid_columnconfigure(0, weight=1)

            from database import get_teacher_concept_maps, save_concept_map, delete_concept_map
            import json

            # Create new card
            create_card = ctk.CTkFrame(scroll, fg_color=COLORS["card_bg"],
                                       corner_radius=16, border_width=1,
                                       border_color=COLORS["card_border"])
            create_card.pack(fill="x", pady=(0, 12))
            create_card.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(create_card, text="🗺️  Ajouter une carte conceptuelle",
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color=COLORS["primary"]).grid(row=0, column=0, columnspan=2,
                                                             pady=(14, 8))

            cm_name_var = ctk.StringVar()
            ctk.CTkLabel(create_card, text="Nom du module :",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=COLORS["text_sec"]).grid(row=1, column=0, sticky="w", padx=16)
            ctk.CTkEntry(create_card, width=250, textvariable=cm_name_var,
                         corner_radius=8, border_width=1,
                         border_color=COLORS["card_border"],
                         font=ctk.CTkFont(size=13)).grid(row=1, column=1, sticky="w", padx=(0, 16))

            cm_emoji_var = ctk.StringVar(value="📚")
            ctk.CTkLabel(create_card, text="Emoji :",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=COLORS["text_sec"]).grid(row=2, column=0, sticky="w", padx=16,
                                                              pady=(6, 0))
            ctk.CTkEntry(create_card, width=80, textvariable=cm_emoji_var,
                         corner_radius=8, border_width=1,
                         border_color=COLORS["card_border"],
                         font=ctk.CTkFont(size=13)).grid(row=2, column=1, sticky="w", padx=(0, 16),
                                                          pady=(6, 0))

            cm_color_var = ctk.StringVar(value="#2563EB")
            ctk.CTkLabel(create_card, text="Couleur (hex) :",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=COLORS["text_sec"]).grid(row=3, column=0, sticky="w", padx=16,
                                                              pady=(6, 0))
            ctk.CTkEntry(create_card, width=120, textvariable=cm_color_var,
                         corner_radius=8, border_width=1,
                         border_color=COLORS["card_border"],
                         font=ctk.CTkFont(size=13)).grid(row=3, column=1, sticky="w", padx=(0, 16),
                                                          pady=(6, 0))

            cm_nodes_var = ctk.CTkTextbox(create_card, width=400, height=120,
                                          corner_radius=8, border_width=1,
                                          border_color=COLORS["card_border"],
                                          font=ctk.CTkFont(size=11))
            cm_nodes_var.grid(row=4, column=0, columnspan=2, pady=8, padx=16)
            cm_nodes_var.insert("0.0", """[
  {"label": "Concept 1", "color": "#3B82F6", "icon": "📌", "items": ["Point clé 1", "Point clé 2"], "details": "Description détaillée du concept 1..."},
  {"label": "Concept 2", "color": "#059669", "icon": "💡", "items": ["Point clé 1", "Point clé 2"], "details": "Description détaillée du concept 2..."}
]""")

            ctk.CTkLabel(create_card, text="JSON des nœuds (voir format ci-dessus) :",
                         font=ctk.CTkFont(size=10),
                         text_color=COLORS["text_muted"]).grid(row=5, column=0, columnspan=2)

            cm_err = ctk.StringVar()
            ctk.CTkLabel(create_card, text="", font=ctk.CTkFont(size=12),
                         text_color=COLORS["danger"],
                         textvariable=cm_err).grid(row=6, column=0, columnspan=2)

            cm_ok = ctk.StringVar()
            ctk.CTkLabel(create_card, text="", font=ctk.CTkFont(size=12),
                         text_color=COLORS["success"],
                         textvariable=cm_ok).grid(row=7, column=0, columnspan=2)

            def do_save():
                name = cm_name_var.get().strip()
                if not name:
                    cm_err.set("Nom du module requis")
                    return
                try:
                    nodes = json.loads(cm_nodes_var.get("0.0", "end").strip())
                    if not isinstance(nodes, list):
                        raise ValueError
                except:
                    cm_err.set("JSON invalide")
                    return
                save_concept_map(name, name, cm_emoji_var.get().strip(),
                                cm_color_var.get().strip(), json.dumps(nodes, ensure_ascii=False))
                cm_err.set("")
                cm_ok.set("✅ Carte enregistrée !")
                refresh_list()

            ctk.CTkButton(create_card, text="💾 Enregistrer", command=do_save,
                          fg_color=COLORS["success"], hover_color="#388E3C",
                          font=ctk.CTkFont(size=14, weight="bold"),
                          height=36, corner_radius=18).grid(row=8, column=0, columnspan=2,
                                                             pady=(4, 14))

            # List existing maps
            list_frame = ctk.CTkFrame(scroll, fg_color="transparent")
            list_frame.pack(fill="x")
            list_frame.grid_columnconfigure(0, weight=1)

            def refresh_list():
                for w in list_frame.winfo_children():
                    w.destroy()
                ctk.CTkLabel(list_frame, text="📋 Cartes conceptuelles existantes",
                             font=ctk.CTkFont(size=15, weight="bold"),
                             text_color=COLORS["primary"]).pack(anchor="w", pady=(8, 8))
                maps = get_teacher_concept_maps()
                if not maps:
                    ctk.CTkLabel(list_frame, text="Aucune carte créée.",
                                 font=ctk.CTkFont(size=13),
                                 text_color=COLORS["text_muted"]).pack(pady=10)
                    return
                for m in maps:
                    card = ctk.CTkFrame(list_frame, fg_color=COLORS["card_bg"],
                                        corner_radius=10, border_width=1,
                                        border_color=COLORS["card_border"])
                    card.pack(fill="x", pady=2)
                    card.grid_columnconfigure(0, weight=1)
                    ctk.CTkLabel(card, text=f"{m.get('emoji', '📚')}  {m['title']}",
                                 font=ctk.CTkFont(size=14, weight="bold"),
                                 text_color=COLORS["primary"]).grid(row=0, column=0, sticky="w",
                                                                     padx=14, pady=(8, 0))
                    ctk.CTkLabel(card, text=f"Module: {m['module_name']}  |  {len(json.loads(m['nodes_data'] or '[]'))} nœuds",
                                 font=ctk.CTkFont(size=11),
                                 text_color=COLORS["text_sec"]).grid(row=1, column=0, sticky="w",
                                                                      padx=14, pady=(0, 8))
                    ctk.CTkButton(card, text="🗑 Supprimer",
                                  command=lambda mid=m["id"]: [delete_concept_map(mid), refresh_list()],
                                  fg_color=COLORS["danger"],
                                  font=ctk.CTkFont(size=10, weight="bold"),
                                  width=80, height=26, corner_radius=13).grid(row=0, column=1,
                                                                               rowspan=2,
                                                                               sticky="e", padx=8)

            refresh_list()

        if show_authenticated:
            render_content()
