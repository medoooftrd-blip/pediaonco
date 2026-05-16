import os, sys, json, random, subprocess, secrets, io, re
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_file
from datetime import datetime, timedelta
from flask_session import Session
from flask_wtf.csrf import CSRFProtect, generate_csrf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import (
    init_db, get_or_create_user, verify_user_password, get_user_by_id,
    get_or_create_student, get_progress, update_progress, get_all_sessions,
    get_student_name, get_all_students, get_student_details,
    add_course, get_courses, delete_course, save_quiz_session,
    check_teacher_password, update_teacher_password,
    create_student_with_password, set_student_password, verify_student_password,
    delete_student, clear_all_history,
    record_login, record_logout, get_logs_for_date, get_logs_for_student,
    get_log_summary, get_log_dates,
    get_notes, save_note, delete_note,
    get_user_badges, check_and_award_badges,
    search_course_content, rebuild_search_index,
    get_module_stats, get_quiz_trends,
    validate_pdf, PDF_MAGIC, MAX_PDF_SIZE,
    get_all_attendance_summary, get_attendance_for_date,
    get_all_users, toggle_user_active, set_user_password, create_student_user,
    get_teacher_concept_maps, save_concept_map, delete_concept_map,
)
from quiz.engine import load_questions, add_question, delete_question, get_quiz
from report import generate_report, generate_certificate
from jeux import generate_vf, generate_vf_all, generate_flashcards, generate_flashcards_all, generate_matching, generate_matching_all
import importlib

init_db()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_FILE_DIR"] = os.path.join(os.path.dirname(__file__), ".flask_sessions")
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)
app.config["WTF_CSRF_ENABLED"] = True
app.config["WTF_CSRF_TIME_LIMIT"] = 3600
app.config["MAX_CONTENT_LENGTH"] = MAX_PDF_SIZE
Session(app)
CSRFProtect(app)

MODULES_ORDER = ["Chimiothérapie", "CVC", "CCI", "Transfusion, Diabète, SNG"]
MODULE_EMOJI = {"Chimiothérapie": "💊", "CVC": "🩹", "CCI": "💉", "Transfusion, Diabète, SNG": "🩸"}
MODULE_IMPORT = {"Chimiothérapie": "chimio", "CVC": "cvc", "CCI": "cci", "Transfusion, Diabète, SNG": "transfusion_diabete_sng"}
MODULE_COLORS = {"Chimiothérapie": "#2563eb", "CVC": "#059669", "CCI": "#d97706", "Transfusion, Diabète, SNG": "#7c3aed"}
MODULE_DESCS = {"Chimiothérapie": "Médicaments cytotoxiques, voies, effets, sécurité", "CVC": "Définition, soins, complications du CVC", "CCI": "Anatomie, pose, entretien du cathéter", "Transfusion, Diabète, SNG": "Transfusion, diabète, sonde gastrique"}

def get_module_content(name):
    mod = importlib.import_module(f"modules.{MODULE_IMPORT[name]}")
    return mod.TITLE, list(mod.CONTENT)

def get_module_sections(name):
    title, content = get_module_content(name)
    sections = []
    for sec_title, items in content:
        paragraphs = []
        i = 0
        while i < len(items):
            t = items[i]
            if t == "text" and i+1 < len(items):
                i += 1
                paragraphs.append(("p", items[i]))
            elif t == "bullet" and i+1 < len(items):
                i += 1
                paragraphs.append(("li", items[i]))
            elif t == "subtitle" and i+1 < len(items):
                i += 1
                paragraphs.append(("h4", items[i]))
            i += 1
        sections.append({"title": sec_title, "content": paragraphs})
    return title, sections

def login_required(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*a, **kw):
        if not session.get("uid"):
            return redirect(url_for("student_login"))
        return f(*a, **kw)
    return wrapper

def teacher_required(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*a, **kw):
        if not session.get("uid"):
            return redirect(url_for("student_login"))
        if session.get("role") not in ("teacher", "admin"):
            return "Accès non autorisé", 403
        return f(*a, **kw)
    return wrapper

@app.template_filter("timefmt")
def timefmt_filter(s):
    if not s:
        return ""
    try:
        return datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S").strftime("%H:%M")
    except:
        return s[11:16] if len(s) > 16 else s

@app.context_processor
def inject_globals():
    return {
        "now": datetime.now(),
        "csrf_token": lambda: generate_csrf(),
        "modules": MODULES_ORDER,
        "modules_order": MODULES_ORDER,
        "emoji": MODULE_EMOJI,
        "mod_emoji": MODULE_EMOJI,
        "mod_colors": MODULE_COLORS,
        "mod_descs": MODULE_DESCS,
    }

# ─── Auth Routes ───

@app.route("/")
def landing():
    return render_template("landing.html")

@app.route("/student", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        password = request.form.get("password", "")
        if not name:
            return render_template("student_login.html", error="Veuillez entrer votre nom")

        user, err = verify_user_password(name, password)
        if not user:
            sid, err2 = verify_student_password(name, password)
            if err2:
                return render_template("student_login.html", error=err2)
            session["sid"] = sid
            session["sname"] = name
            session["uid"] = get_or_create_user(name, password, name, "student")
            session["role"] = "student"
            record_login(sid)
            return redirect(url_for("dashboard"))

        if user["role"] not in ("student",):
            return render_template("student_login.html", error="Compte non étudiant")

        sid = get_or_create_student(name)
        session["sid"] = sid
        session["sname"] = name
        session["uid"] = user["id"]
        session["role"] = user["role"]
        record_login(sid)
        return redirect(url_for("dashboard"))
    return render_template("student_login.html")

@app.route("/logout")
def logout():
    sid = session.get("sid")
    if sid:
        record_logout(sid)
    session.clear()
    return redirect(url_for("landing"))

# ─── Student Routes ───

@app.route("/dashboard")
def dashboard():
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    progress = get_progress(sid)
    sessions = get_all_sessions(sid)
    badges = get_user_badges(session.get("uid", 0))
    return render_template("dashboard.html", student_name=session["sname"],
                           progress=progress, sessions=sessions,
                           badges=badges)

@app.route("/module/<name>")
def view_module(name):
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    if name not in MODULE_IMPORT:
        return redirect(url_for("dashboard"))
    title, sections = get_module_sections(name)
    from concept_maps.data import get_data
    cm_data = get_data(name) or {}
    uid = session.get("uid", 0)
    notes = get_notes(uid, name)
    return render_template("module.html", module_name=name, title=title,
                           sections=sections, emoji=MODULE_EMOJI.get(name, "📚"),
                           concept_map=cm_data, notes=notes)

@app.route("/course/search")
def course_search():
    q = request.args.get("q", "").strip()
    results = []
    if len(q) >= 2:
        results = search_course_content(q)
    return render_template("search_results.html", query=q, results=results)

@app.route("/concept_map/<name>")
def view_concept_map(name):
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    from concept_maps.data import get_data
    data = get_data(name)
    if not data:
        return redirect(url_for("dashboard"))
    return render_template("concept_map.html", module_name=name, data=data)

@app.route("/concept_map/detail/<name>/<int:node_idx>")
def concept_map_detail(name, node_idx):
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    from concept_maps.data import get_data
    data = get_data(name)
    if not data or node_idx < 0 or node_idx >= len(data["nodes"]):
        return redirect(url_for("concept_map", name=name))
    node = data["nodes"][node_idx]
    return render_template("concept_map_detail.html", module_name=name, node=node)

# ─── Quiz Routes ───

@app.route("/quiz/<name>", methods=["GET", "POST"])
def quiz(name):
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    if name not in MODULE_IMPORT and name != "Examen final":
        return redirect(url_for("dashboard"))
    if request.method == "GET":
        if name == "Examen final":
            all_qs = []
            for m in MODULES_ORDER:
                all_qs.extend(load_questions(m))
            random.shuffle(all_qs)
            questions = all_qs[:20]
        else:
            questions = get_quiz(name, shuffle=True)
        session["quiz_questions"] = questions
        session["quiz_idx"] = 0
        session["quiz_score"] = 0
        session["quiz_wrong"] = []
        session["quiz_answers"] = []
        session["quiz_module"] = name
        session["quiz_total"] = len(questions)
        session["quiz_timer"] = (datetime.now() + timedelta(minutes=15 if name != "Examen final" else 30)).isoformat()
        return render_template("quiz.html", question=questions[0] if questions else None,
                               idx=0, total=len(questions), module_name=name)
    return jsonify({"ok": True})

@app.route("/quiz/answer", methods=["POST"])
def quiz_answer():
    data = request.get_json()
    idx = data["idx"]
    chosen = data["chosen"]
    questions = session.get("quiz_questions", [])
    if idx >= len(questions):
        return jsonify({"error": "bad index"})
    q = questions[idx]
    correct = q["correct"]
    is_correct = chosen == correct
    answers = session.get("quiz_answers", [])
    answers.append({"idx": idx, "chosen": chosen, "correct": correct, "is_correct": is_correct})
    session["quiz_answers"] = answers
    if is_correct:
        session["quiz_score"] = session.get("quiz_score", 0) + 1
    else:
        wrong = session.get("quiz_wrong", [])
        if idx not in wrong:
            wrong.append(idx)
        session["quiz_wrong"] = wrong
    last = idx >= len(questions) - 1
    return jsonify({"correct": correct, "is_correct": is_correct, "last": last})

@app.route("/quiz/results")
def quiz_results():
    questions = session.get("quiz_questions", [])
    answers = session.get("quiz_answers", [])
    score = session.get("quiz_score", 0)
    total = session.get("quiz_total", 0)
    module_name = session.get("quiz_module", "")
    sid = session.get("sid")
    wrong = session.get("quiz_wrong", [])
    uid = session.get("uid", 0)

    if sid and module_name:
        save_quiz_session(sid, module_name, score, total,
                          json.dumps([{"q": i, "correct": q["correct"]} for i, q in enumerate(questions)]))
        update_progress(sid, module_name, score, total)
        if uid:
            check_and_award_badges(uid, sid)

    pct = round(score / total * 100) if total else 0
    stars = 3 if pct >= 90 else 2 if pct >= 60 else 1
    msg = "Excellent !" if pct >= 90 else "Très bien !" if pct >= 75 else "Bien !" if pct >= 60 else "Des révisions sont nécessaires."

    details = []
    for a in answers:
        q = questions[a["idx"]]
        details.append({
            "num": a["idx"] + 1,
            "question": q["question"],
            "chosen": a["chosen"],
            "correct": a["correct"],
            "is_correct": a["is_correct"],
            "explanation": q.get("explanation", ""),
            "options": q["options"],
        })

    return render_template("results.html", score=score, total=total, pct=pct,
                           stars=stars, msg=msg, details=details,
                           module_name=module_name, wrong=wrong,
                           eligible_certificate=pct >= 70)

@app.route("/quiz/timeout", methods=["POST"])
def quiz_timeout():
    session["quiz_score"] = session.get("quiz_score", 0)
    session["quiz_answers"] = session.get("quiz_answers", [])
    return jsonify({"ok": True})

# ─── Game Routes ───

@app.route("/vf/<name>")
def vf_game(name):
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    questions = generate_vf(name) if name != "Tous" else generate_vf_all()
    return render_template("vf.html", questions=questions, module_name=name, emoji=MODULE_EMOJI.get(name, "🎯"))

@app.route("/flashcards/<name>")
def flashcards_game(name):
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    cards = generate_flashcards(name) if name != "Tous" else generate_flashcards_all()
    return render_template("flashcards.html", cards=cards, module_name=name, emoji=MODULE_EMOJI.get(name, "🃏"))

@app.route("/matching/<name>")
def matching_game(name):
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    game = generate_matching(name) if name != "Tous" else generate_matching_all()
    return render_template("matching.html", game=game, module_name=name, emoji=MODULE_EMOJI.get(name, "🧩"))

# ─── Courses ───

@app.route("/courses")
def courses():
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    courses_list = get_courses()
    return render_template("courses.html", courses=courses_list)

@app.route("/courses/open/<int:cid>")
def open_course(cid):
    courses_list = get_courses()
    for c in courses_list:
        if c["id"] == cid:
            path = c["filepath"]
            if os.path.exists(path):
                subprocess.run(["open", path])
            break
    return redirect(url_for("courses"))

# ─── Notes ───

@app.route("/notes", methods=["GET", "POST"])
@login_required
def notes():
    uid = session["uid"]
    if request.method == "POST":
        data = request.get_json()
        save_note(uid, data["module_name"], data.get("section_title", ""), data["content"])
        return jsonify({"ok": True})
    module = request.args.get("module")
    user_notes = get_notes(uid, module)
    return render_template("notes.html", notes=user_notes, current_module=module)

@app.route("/notes/delete/<int:nid>", methods=["POST"])
@login_required
def notes_delete(nid):
    delete_note(nid)
    return redirect(url_for("notes"))

# ─── Badges ───

@app.route("/badges")
@login_required
def badges():
    uid = session["uid"]
    sid = session.get("sid")
    user_badges = get_user_badges(uid)
    sessions = get_all_sessions(sid) if sid else []
    progress = get_progress(sid) if sid else []
    quiz_done = len(sessions)
    total_score = 0
    for s in sessions:
        if s["total"] > 0:
            total_score += int(s["score"] / s["total"] * 100)
    avg_score = round(total_score / quiz_done) if quiz_done else 0
    modules_done = sum(1 for p in progress if p["completed"])
    stats = {"quiz_done": quiz_done, "total_score": avg_score, "modules_done": modules_done}
    return render_template("badges.html", badges=user_badges, stats=stats)

# ─── Report & Certificate ───

@app.route("/report")
def report():
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    progress = get_progress(sid)
    sessions = get_all_sessions(sid)
    path = generate_report(session["sname"], progress, sessions)
    return f"<h3>✅ Rapport généré : {os.path.basename(path)}</h3><a href='/dashboard'>Retour</a>"

@app.route("/certificate")
def certificate():
    sid = session.get("sid")
    if not sid:
        return redirect(url_for("student_login"))
    progress = get_progress(sid)
    sessions = get_all_sessions(sid)
    avg = 0
    if sessions:
        avg = round(sum(s["score"]/max(s["total"],1) for s in sessions) / len(sessions) * 100)
    if avg < 70:
        return "<h3>❌ Score insuffisant (≥70% requis)</h3><a href='/dashboard'>Retour</a>"
    path = generate_certificate(session["sname"], avg, progress)
    return send_file(path, as_attachment=True, download_name=os.path.basename(path))

# ─── Teacher Routes ───

@app.route("/teacher", methods=["GET", "POST"])
def teacher_login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if check_teacher_password(password):
            session["teacher"] = True
            user = get_all_users("teacher")
            if user:
                session["uid"] = user[0]["id"]
                session["role"] = "teacher"
            return redirect(url_for("teacher_panel"))
        return render_template("teacher_login.html", error="Mot de passe incorrect")
    return render_template("teacher_login.html")

@app.route("/teacher/password", methods=["POST"])
def teacher_change_password():
    if not session.get("teacher"):
        return "Unauthorized", 403
    old = request.form.get("old_password", "")
    new = request.form.get("new_password", "")
    if not new or len(new) < 6:
        return jsonify({"error": "Minimum 6 caractères"}), 400
    if not check_teacher_password(old):
        return jsonify({"error": "Ancien mot de passe incorrect"}), 400
    update_teacher_password(new)
    return jsonify({"ok": True})

@app.route("/teacher/panel")
def teacher_panel():
    if not session.get("teacher"):
        return redirect(url_for("teacher_login"))
    students = get_all_students()
    users = get_all_users()
    stats = get_module_stats()
    trends = get_quiz_trends()
    return render_template("teacher.html", students=students, users=users,
                           stats=stats, trends=trends,
                           today=datetime.now().strftime("%Y-%m-%d"),
                           attendance=get_all_attendance_summary())

@app.route("/teacher/student/create", methods=["POST"])
def teacher_create_student():
    if not session.get("teacher"):
        return "Unauthorized", 403
    name = request.form.get("name", "").strip()
    pw = request.form.get("password", "")
    if name and pw:
        create_student_with_password(name, pw)
    return redirect(url_for("teacher_panel"))

@app.route("/teacher/student/delete/<int:sid>", methods=["POST"])
def teacher_delete_student(sid):
    if not session.get("teacher"):
        return "Unauthorized", 403
    delete_student(sid)
    return redirect(url_for("teacher_panel"))

@app.route("/teacher/student/reset/<int:sid>", methods=["POST"])
def teacher_reset_password(sid):
    if not session.get("teacher"):
        return "Unauthorized", 403
    pw = request.form.get("password", "")
    if pw:
        set_student_password(sid, pw)
    return redirect(url_for("teacher_panel"))

@app.route("/teacher/student/detail/<int:sid>")
def teacher_student_detail(sid):
    if not session.get("teacher"):
        return redirect(url_for("teacher_login"))
    progress, sessions = get_student_details(sid)
    name = get_student_name(sid)
    return render_template("student_detail.html", sname=name, progress=progress, sessions=sessions)

@app.route("/teacher/questions", methods=["GET", "POST"])
def teacher_questions():
    if not session.get("teacher"):
        return redirect(url_for("teacher_login"))
    if request.method == "POST":
        module = request.form.get("module", "")
        question = request.form.get("question", "")
        opt_a = request.form.get("opt_a", "")
        opt_b = request.form.get("opt_b", "")
        opt_c = request.form.get("opt_c", "")
        opt_d = request.form.get("opt_d", "")
        correct = int(request.form.get("correct", 1))
        explanation = request.form.get("explanation", "")
        if module in MODULES_ORDER and question:
            add_question(module, {
                "question": question,
                "options": [opt_a, opt_b, opt_c, opt_d],
                "correct": correct,
                "explanation": explanation,
            })
        return redirect(url_for("teacher_questions"))
    questions_data = {}
    for mod in MODULES_ORDER:
        questions_data[mod] = load_questions(mod)
    return render_template("teacher_questions.html", modules=MODULES_ORDER, questions=questions_data)

@app.route("/teacher/question/delete/<mod>/<int:idx>", methods=["POST"])
def teacher_delete_question(mod, idx):
    if not session.get("teacher"):
        return "Unauthorized", 403
    delete_question(mod, idx)
    return redirect(url_for("teacher_questions"))

@app.route("/teacher/courses/upload", methods=["POST"])
def teacher_upload_course():
    if not session.get("teacher"):
        return "Unauthorized", 403
    title = request.form.get("title", "").strip()
    if "file" not in request.files or not title:
        return redirect(url_for("teacher_panel"))
    file = request.files["file"]
    if file.filename == "":
        return redirect(url_for("teacher_panel"))
    file_bytes = file.read()
    valid, err = validate_pdf(file_bytes, file.filename)
    if not valid:
        return jsonify({"error": err}), 400
    from database import DB_DIR
    COURSES_DIR = os.path.join(os.path.dirname(__file__), "assets", "cours")
    os.makedirs(COURSES_DIR, exist_ok=True)
    safe = f"{int(datetime.now().timestamp())}_{re.sub(r'[^a-zA-Z0-9._-]', '_', file.filename)}"
    path = os.path.join(COURSES_DIR, safe)
    with open(path, "wb") as f:
        f.write(file_bytes)
    add_course(title, file.filename, path, len(file_bytes), 1)
    return redirect(url_for("teacher_panel"))

@app.route("/teacher/courses/delete/<int:cid>", methods=["POST"])
def teacher_delete_course(cid):
    if not session.get("teacher"):
        return "Unauthorized", 403
    delete_course(cid)
    return redirect(url_for("teacher_panel"))

@app.route("/teacher/attendance")
def teacher_attendance():
    if not session.get("teacher"):
        return redirect(url_for("teacher_login"))
    date = request.args.get("date", datetime.now().strftime("%Y-%m-%d"))
    students = get_all_students()
    logs = get_logs_for_date(date)
    log_map = {}
    for log in logs:
        sid = log["student_id"]
        if sid not in log_map:
            log_map[sid] = []
        log_map[sid].append(log)
    return render_template("teacher_attendance.html", students=students,
                           logs=log_map, date=date, today=datetime.now().strftime("%Y-%m-%d"))

@app.route("/teacher/attendance/clear", methods=["POST"])
def teacher_clear_attendance():
    if not session.get("teacher"):
        return "Unauthorized", 403
    clear_all_history()
    return redirect(url_for("teacher_attendance"))

@app.route("/teacher/analytics")
def teacher_analytics():
    if not session.get("teacher"):
        return redirect(url_for("teacher_login"))
    stats = get_module_stats()
    trends = get_quiz_trends()
    return render_template("teacher_analytics.html", stats=stats, trends=trends)

@app.route("/teacher/analytics/export")
def teacher_analytics_export():
    if not session.get("teacher"):
        return "Unauthorized", 403
    import csv, io
    stats = get_module_stats()
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Module", "Étudiants", "Score moyen", "Questions répondues", "Correctes"])
    for r in stats:
        w.writerow([r["module_name"], r["students_attempted"], r["avg_score"], r["total_answered"], r["total_correct"]])
    mem = io.BytesIO(out.getvalue().encode("utf-8"))
    return send_file(mem, mimetype="text/csv", as_attachment=True, download_name="analytics.csv")

@app.route("/teacher/concept_maps", methods=["GET", "POST"])
def teacher_concept_maps():
    if not session.get("teacher"):
        return redirect(url_for("teacher_login"))
    if request.method == "POST":
        module_name = request.form.get("module_name", "").strip()
        title = request.form.get("title", module_name)
        emoji = request.form.get("emoji", "📚")
        color = request.form.get("color", "#2563EB")
        nodes_raw = request.form.get("nodes_data", "[]")
        save_concept_map(module_name, title, emoji, color, nodes_raw)
        return redirect(url_for("teacher_concept_maps"))
    maps = get_teacher_concept_maps()
    return render_template("teacher_concept_maps.html", maps=maps)

@app.route("/teacher/concept_maps/delete/<int:cmid>", methods=["POST"])
def teacher_delete_concept_map(cmid):
    if not session.get("teacher"):
        return "Unauthorized", 403
    delete_concept_map(cmid)
    return redirect(url_for("teacher_concept_maps"))

@app.route("/teacher/users")
def teacher_users():
    if not session.get("teacher"):
        return redirect(url_for("teacher_login"))
    users = get_all_users()
    return render_template("teacher_users.html", users=users)

@app.route("/teacher/users/toggle/<int:uid>", methods=["POST"])
def teacher_toggle_user(uid):
    if not session.get("teacher"):
        return "Unauthorized", 403
    toggle_user_active(uid)
    return redirect(url_for("teacher_users"))

@app.route("/teacher/logout")
def teacher_logout():
    session.pop("teacher", None)
    session.pop("uid", None)
    session.pop("role", None)
    return redirect(url_for("landing"))

# ─── API ───

@app.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify([])
    return jsonify(search_course_content(q))

@app.route("/api/notes", methods=["POST"])
@login_required
def api_notes():
    save_note(request.json["module_name"], request.json.get("section_title", ""), request.json["content"])
    return jsonify({"ok": True})

@app.route("/api/modules/<name>/search")
def api_module_search(name):
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])
    results = search_course_content(q)
    return jsonify([r for r in results if r["module_name"] == name])

@app.route("/api/quiz/status")
@login_required
def api_quiz_status():
    timer_str = session.get("quiz_timer")
    remaining = 0
    if timer_str:
        try:
            remaining = max(0, int((datetime.fromisoformat(timer_str) - datetime.now()).total_seconds()))
        except:
            remaining = 0
    return jsonify({
        "idx": session.get("quiz_idx", 0),
        "total": session.get("quiz_total", 0),
        "score": session.get("quiz_score", 0),
        "timer_remaining": remaining,
    })

if __name__ == "__main__":
    rebuild_search_index()
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    print("=" * 50)
    print("  PédiaOnco — Serveur Web Sécurisé")
    print("=" * 50)
    import socket
    hostname = socket.gethostname()
    try:
        local_ip = socket.gethostbyname(hostname)
        print(f"  Local : http://localhost:{port}")
        print(f"  Réseau : http://{local_ip}:{port}")
    except socket.gaierror:
        print(f"  Local : http://localhost:{port}")
        print(f"  Réseau : non disponible (résolution DNS)");
    print("=" * 50)
    app.run(host="0.0.0.0", port=port, debug=debug)
