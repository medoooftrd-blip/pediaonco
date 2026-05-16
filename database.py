import os, re, sqlite3
from datetime import datetime, timedelta

_DATABASE_URL = os.environ.get("DATABASE_URL")

if _DATABASE_URL:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    _backend = "postgres"
else:
    _backend = "sqlite"

SCHEMA_VERSION = 2

def _get_db_dir():
    private = os.environ.get('ANDROID_PRIVATE')
    if private:
        return private
    return os.path.join(os.path.dirname(__file__), "data")

DB_DIR = _get_db_dir()
DB_PATH = os.path.join(DB_DIR, "students.db")

# ── helpers ──

def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def _hash_password(password):
    import bcrypt
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def _check_password(password, stored_hash):
    import bcrypt
    if stored_hash and stored_hash.startswith("$2"):
        try:
            return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8"))
        except Exception:
            return False
    return stored_hash == password

def _insert_return_id(conn, sql, params=()):
    if _backend == "postgres":
        cur = conn.execute(sql + " RETURNING id", params)
        return cur.fetchone()["id"]
    else:
        cur = conn.execute(sql, params)
        return cur.lastrowid

def _ignore_insert(conn, sql, params=()):
    if _backend == "postgres":
        sql = sql.replace("INSERT OR IGNORE INTO", "INSERT INTO") + " ON CONFLICT DO NOTHING"
    conn.execute(sql, params)

def _is_integrity_error(e):
    if _backend == "postgres":
        return isinstance(e, psycopg2.errors.UniqueViolation)
    return isinstance(e, sqlite3.IntegrityError)

def _is_operational_error(e):
    if _backend == "postgres":
        return isinstance(e, psycopg2.errors.DuplicateColumn)
    return isinstance(e, sqlite3.OperationalError)

# ── connection ──

def get_conn():
    if _backend == "postgres":
        conn = psycopg2.connect(_DATABASE_URL, sslmode="require")
        conn.cursor_factory = RealDictCursor
        conn.autocommit = False
        return conn
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(os.path.join(DB_DIR, "students.db"), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=5000")
    return conn

# ── schema ──

SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    password TEXT,
    created_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    module_name TEXT NOT NULL,
    completed INTEGER DEFAULT 0,
    last_score REAL DEFAULT 0,
    questions_answered INTEGER DEFAULT 0,
    questions_correct INTEGER DEFAULT 0,
    last_accessed TEXT,
    UNIQUE(student_id, module_name),
    FOREIGN KEY (student_id) REFERENCES students(id)
);
CREATE TABLE IF NOT EXISTS quiz_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    module_name TEXT NOT NULL,
    score INTEGER NOT NULL,
    total INTEGER NOT NULL,
    answers TEXT,
    completed_at TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (student_id) REFERENCES students(id)
);
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    filename TEXT NOT NULL,
    filepath TEXT NOT NULL,
    filesize INTEGER DEFAULT 0,
    mime_verified INTEGER DEFAULT 0,
    uploaded_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'present',
    updated_at TEXT NOT NULL DEFAULT '',
    UNIQUE(student_id, date),
    FOREIGN KEY (student_id) REFERENCES students(id)
);
CREATE TABLE IF NOT EXISTS log_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    login_time TEXT NOT NULL,
    logout_time TEXT,
    date TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id)
);
CREATE TABLE IF NOT EXISTS concept_maps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module_name TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    emoji TEXT DEFAULT '📚',
    color TEXT DEFAULT '#2563EB',
    nodes_data TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL DEFAULT '',
    display_name TEXT NOT NULL DEFAULT '',
    role TEXT NOT NULL DEFAULT 'student' CHECK(role IN ('student','teacher','admin')),
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    module_name TEXT NOT NULL,
    section_title TEXT DEFAULT '',
    content TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS badges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    badge_key TEXT NOT NULL,
    badge_label TEXT NOT NULL,
    earned_at TEXT NOT NULL DEFAULT '',
    UNIQUE(user_id, badge_key),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS search_index (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module_name TEXT NOT NULL,
    section_title TEXT NOT NULL,
    content TEXT NOT NULL,
    content_type TEXT NOT NULL DEFAULT 'text'
);
CREATE TABLE IF NOT EXISTS student_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    login_time TEXT NOT NULL,
    logout_time TEXT,
    date TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
"""

PG_SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id SERIAL PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    password TEXT,
    created_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS progress (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id),
    module_name TEXT NOT NULL,
    completed INTEGER DEFAULT 0,
    last_score DOUBLE PRECISION DEFAULT 0,
    questions_answered INTEGER DEFAULT 0,
    questions_correct INTEGER DEFAULT 0,
    last_accessed TEXT,
    UNIQUE(student_id, module_name)
);
CREATE TABLE IF NOT EXISTS quiz_sessions (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id),
    module_name TEXT NOT NULL,
    score INTEGER NOT NULL,
    total INTEGER NOT NULL,
    answers TEXT,
    completed_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS courses (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    filename TEXT NOT NULL,
    filepath TEXT NOT NULL,
    filesize INTEGER DEFAULT 0,
    mime_verified INTEGER DEFAULT 0,
    uploaded_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS attendance (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id),
    date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'present',
    updated_at TEXT NOT NULL DEFAULT '',
    UNIQUE(student_id, date)
);
CREATE TABLE IF NOT EXISTS log_sessions (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id),
    login_time TEXT NOT NULL,
    logout_time TEXT,
    date TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS concept_maps (
    id SERIAL PRIMARY KEY,
    module_name TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    emoji TEXT DEFAULT '📚',
    color TEXT DEFAULT '#2563EB',
    nodes_data TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL DEFAULT '',
    display_name TEXT NOT NULL DEFAULT '',
    role TEXT NOT NULL DEFAULT 'student' CHECK(role IN ('student','teacher','admin')),
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS notes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    module_name TEXT NOT NULL,
    section_title TEXT DEFAULT '',
    content TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS badges (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    badge_key TEXT NOT NULL,
    badge_label TEXT NOT NULL,
    earned_at TEXT NOT NULL DEFAULT '',
    UNIQUE(user_id, badge_key)
);
CREATE TABLE IF NOT EXISTS search_index (
    id SERIAL PRIMARY KEY,
    module_name TEXT NOT NULL,
    section_title TEXT NOT NULL,
    content TEXT NOT NULL,
    content_type TEXT NOT NULL DEFAULT 'text'
);
CREATE TABLE IF NOT EXISTS student_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    login_time TEXT NOT NULL,
    logout_time TEXT,
    date TEXT NOT NULL
);
"""

def _get_schema_version():
    if _backend == "postgres":
        conn = get_conn()
        try:
            row = conn.execute("SELECT version FROM schema_migrations ORDER BY version DESC LIMIT 1").fetchone()
            return row["version"] if row else 0
        except Exception:
            conn.rollback()
            return 0
        finally:
            conn.close()
    conn = get_conn()
    cur = conn.execute("PRAGMA user_version")
    v = cur.fetchone()[0]
    conn.close()
    return v

def _set_schema_version(version):
    ts = _now()
    if _backend == "postgres":
        conn = get_conn()
        conn.execute("INSERT INTO schema_migrations (version, applied_at) VALUES (%s, %s) ON CONFLICT (version) DO UPDATE SET applied_at = %s", (version, ts, ts))
        conn.commit()
        conn.close()
        return
    conn = get_conn()
    conn.execute(f"PRAGMA user_version = {version}")
    conn.commit()
    conn.close()

def _migrate_schema():
    conn = get_conn()
    try:
        current_version = _get_schema_version()
        if current_version < 1:
            if _backend == "postgres":
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id SERIAL PRIMARY KEY, username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL DEFAULT '', display_name TEXT NOT NULL DEFAULT '',
                        role TEXT NOT NULL DEFAULT 'student' CHECK(role IN ('student','teacher','admin')),
                        is_active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL DEFAULT ''
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS schema_migrations (
                        version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT ''
                    )
                """)
            else:
                conn.executescript("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL DEFAULT '', display_name TEXT NOT NULL DEFAULT '',
                        role TEXT NOT NULL DEFAULT 'student' CHECK(role IN ('student','teacher','admin')),
                        is_active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL DEFAULT ''
                    );
                    CREATE TABLE IF NOT EXISTS schema_migrations (
                        version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT ''
                    );
                """)
            _set_schema_version(1)
        if current_version < 2:
            if _backend == "postgres":
                conn.execute("CREATE TABLE IF NOT EXISTS notes (id SERIAL PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, module_name TEXT NOT NULL, section_title TEXT DEFAULT '', content TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL DEFAULT '')")
                conn.execute("CREATE TABLE IF NOT EXISTS badges (id SERIAL PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, badge_key TEXT NOT NULL, badge_label TEXT NOT NULL, earned_at TEXT NOT NULL DEFAULT '', UNIQUE(user_id, badge_key))")
                conn.execute("CREATE TABLE IF NOT EXISTS search_index (id SERIAL PRIMARY KEY, module_name TEXT NOT NULL, section_title TEXT NOT NULL, content TEXT NOT NULL, content_type TEXT NOT NULL DEFAULT 'text')")
                conn.execute("CREATE TABLE IF NOT EXISTS student_sessions (id SERIAL PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, login_time TEXT NOT NULL, logout_time TEXT, date TEXT NOT NULL)")
            else:
                conn.executescript("""
                    CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, module_name TEXT NOT NULL, section_title TEXT DEFAULT '', content TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL DEFAULT '', FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE);
                    CREATE TABLE IF NOT EXISTS badges (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, badge_key TEXT NOT NULL, badge_label TEXT NOT NULL, earned_at TEXT NOT NULL DEFAULT '', UNIQUE(user_id, badge_key), FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE);
                    CREATE TABLE IF NOT EXISTS search_index (id INTEGER PRIMARY KEY AUTOINCREMENT, module_name TEXT NOT NULL, section_title TEXT NOT NULL, content TEXT NOT NULL, content_type TEXT NOT NULL DEFAULT 'text');
                    CREATE TABLE IF NOT EXISTS student_sessions (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, login_time TEXT NOT NULL, logout_time TEXT, date TEXT NOT NULL, FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE);
                """)
            _set_schema_version(2)
        conn.commit()
    finally:
        conn.close()

def _ensure_default_admin():
    conn = get_conn()
    try:
        row = conn.execute("SELECT id FROM users WHERE role = 'admin'").fetchone()
        if not row:
            pw = _hash_password("admin123")
            _insert_return_id(conn, "INSERT INTO users (username, password, display_name, role) VALUES (%s, %s, %s, %s)" if _backend == "postgres" else "INSERT INTO users (username, password, display_name, role) VALUES (?, ?, ?, ?)", ("admin", pw, "Administrateur", "admin"))
        row = conn.execute("SELECT id FROM users WHERE username = 'teacher'").fetchone()
        if not row:
            pw = _hash_password("Tarrad123")
            _insert_return_id(conn, "INSERT INTO users (username, password, display_name, role) VALUES (%s, %s, %s, %s)" if _backend == "postgres" else "INSERT INTO users (username, password, display_name, role) VALUES (?, ?, ?, ?)", ("teacher", pw, "Enseignant", "teacher"))
        conn.commit()
    finally:
        conn.close()

def init_db():
    conn = get_conn()
    try:
        if _backend == "postgres":
            for stmt in PG_SCHEMA.split(";"):
                s = stmt.strip()
                if s:
                    conn.execute(s)
        else:
            conn.executescript(SQLITE_SCHEMA)
        for col in ["password", "filesize", "mime_verified"]:
            try:
                conn.execute(f"ALTER TABLE courses ADD COLUMN {col} {'TEXT' if col == 'password' else 'INTEGER'} DEFAULT {'0'}")
            except Exception:
                pass
        conn.commit()
    finally:
        conn.close()
    _migrate_schema()
    _ensure_default_admin()

def _placeholder(count):
    return ",".join("%s" if _backend == "postgres" else "?" for _ in range(count))

def _args(args):
    return args

# ── User / Auth ──

def get_or_create_user(username, password="", display_name="", role="student"):
    conn = get_conn()
    try:
        ph = _placeholder(1)
        row = conn.execute(f"SELECT id FROM users WHERE username = {ph}", (username,)).fetchone()
        if row:
            return row["id"]
        hashed = _hash_password(password) if password else ""
        uid = _insert_return_id(conn, f"INSERT INTO users (username, password, display_name, role) VALUES ({_placeholder(4)})", (username, hashed, display_name or username, role))
        conn.commit()
        return uid
    finally:
        conn.close()

def verify_user_password(username, password):
    ph = _placeholder(1)
    conn = get_conn()
    try:
        row = conn.execute(f"SELECT id, username, password, display_name, role, is_active FROM users WHERE username = {ph}", (username,)).fetchone()
        if not row:
            return None, "Utilisateur introuvable"
        if not row["is_active"]:
            return None, "Compte désactivé"
        stored = row["password"] or ""
        if _check_password(password, stored):
            return dict(row), None
        return None, "Mot de passe incorrect"
    finally:
        conn.close()

def get_user_by_id(uid):
    ph = _placeholder(1)
    conn = get_conn()
    try:
        row = conn.execute(f"SELECT id, username, display_name, role, is_active FROM users WHERE id = {ph}", (uid,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def create_student_user(username, password, display_name=""):
    conn = get_conn()
    try:
        ph = _placeholder(1)
        existing = conn.execute(f"SELECT id FROM users WHERE username = {ph}", (username,)).fetchone()
        if existing:
            return None, "Ce nom d'utilisateur existe déjà"
        hashed = _hash_password(password)
        uid = _insert_return_id(conn, f"INSERT INTO users (username, password, display_name, role) VALUES ({_placeholder(4)})", (username, hashed, display_name or username, "student"))
        ph1 = _placeholder(1)
        cur2 = conn.execute(f"SELECT id FROM students WHERE name = {ph1}", (str(uid),))
        if not cur2.fetchone():
            conn.execute(f"INSERT INTO students (name) VALUES ({ph1})", (str(uid),))
        for mod in ["Chimiothérapie", "CVC", "CCI", "Transfusion, Diabète, SNG", "Examen final"]:
            _ignore_insert(conn, f"INSERT OR IGNORE INTO progress (student_id, module_name) VALUES ({_placeholder(2)})", (uid, mod))
        conn.commit()
        return uid, None
    except Exception as e:
        if _is_integrity_error(e):
            return None, "Ce nom d'utilisateur existe déjà"
        raise
    finally:
        conn.close()

def set_user_password(uid, new_password):
    hashed = _hash_password(new_password)
    ts = _now()
    ph = _placeholder(1)
    conn = get_conn()
    try:
        conn.execute(f"UPDATE users SET password = {ph}, updated_at = {ph} WHERE id = {ph}", (hashed, ts, uid))
        conn.commit()
    finally:
        conn.close()

def get_all_users(role_filter=None):
    conn = get_conn()
    try:
        if role_filter:
            ph = _placeholder(1)
            rows = conn.execute(f"SELECT id, username, display_name, role, is_active, created_at FROM users WHERE role = {ph} ORDER BY username", (role_filter,)).fetchall()
        else:
            rows = conn.execute("SELECT id, username, display_name, role, is_active, created_at FROM users ORDER BY username").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def toggle_user_active(uid):
    ph = _placeholder(1)
    conn = get_conn()
    try:
        row = conn.execute(f"SELECT is_active FROM users WHERE id = {ph}", (uid,)).fetchone()
        if row:
            ts = _now()
            conn.execute(f"UPDATE users SET is_active = {ph}, updated_at = {ph} WHERE id = {ph}", (0 if row["is_active"] else 1, ts, uid))
        conn.commit()
    finally:
        conn.close()

def delete_user(uid):
    ph = _placeholder(1)
    conn = get_conn()
    try:
        conn.execute(f"DELETE FROM users WHERE id = {ph}", (uid,))
        conn.commit()
    finally:
        conn.close()

# ── Student backward-compat layer ──

def ensure_student_progress(uid):
    conn = get_conn()
    try:
        ph = _placeholder(1)
        cur = conn.execute(f"SELECT id FROM students WHERE name = {ph}", (str(uid),))
        existing = cur.fetchone()
        if existing:
            sid = existing["id"]
        else:
            sid = _insert_return_id(conn, f"INSERT INTO students (name) VALUES ({ph})", (str(uid),))
        for mod in ["Chimiothérapie", "CVC", "CCI", "Transfusion, Diabète, SNG", "Examen final"]:
            _ignore_insert(conn, f"INSERT OR IGNORE INTO progress (student_id, module_name) VALUES ({_placeholder(2)})", (sid, mod))
        conn.commit()
        return sid
    finally:
        conn.close()

def get_or_create_student(name):
    conn = get_conn()
    try:
        ph = _placeholder(1)
        row = conn.execute(f"SELECT id FROM students WHERE name = {ph}", (name,)).fetchone()
        if row:
            sid = row["id"]
        else:
            sid = _insert_return_id(conn, f"INSERT INTO students (name) VALUES ({ph})", (name,))
        for mod in ["Chimiothérapie", "CVC", "CCI", "Transfusion, Diabète, SNG", "Examen final"]:
            _ignore_insert(conn, f"INSERT OR IGNORE INTO progress (student_id, module_name) VALUES ({_placeholder(2)})", (sid, mod))
        conn.commit()
        return sid
    finally:
        conn.close()

def get_progress(sid):
    ph = _placeholder(1)
    conn = get_conn()
    try:
        rows = conn.execute(f"SELECT * FROM progress WHERE student_id = {ph} ORDER BY module_name", (sid,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def update_progress(sid, module, correct, total):
    conn = get_conn()
    now = _now()
    try:
        conn.execute("""
            UPDATE progress SET
                completed = CASE WHEN ? > 0 THEN 1 ELSE completed END,
                last_score = ROUND(100.0 * ? / ?, 1),
                questions_answered = questions_answered + ?,
                questions_correct = questions_correct + ?,
                last_accessed = ?
            WHERE student_id = ? AND module_name = ?
        """, (total, correct, total, total, correct, now, sid, module))
        conn.commit()
    finally:
        conn.close()

def save_quiz_session(sid, module, score, total, answers_json):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO quiz_sessions (student_id, module_name, score, total, answers) VALUES (?, ?, ?, ?, ?)",
            (sid, module, score, total, answers_json),
        )
        conn.commit()
    finally:
        conn.close()

def get_all_sessions(sid):
    ph = _placeholder(1)
    conn = get_conn()
    try:
        rows = conn.execute(f"SELECT * FROM quiz_sessions WHERE student_id = {ph} ORDER BY completed_at DESC", (sid,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def get_student_name(sid):
    ph = _placeholder(1)
    conn = get_conn()
    try:
        row = conn.execute(f"SELECT name FROM students WHERE id = {ph}", (sid,)).fetchone()
        return row["name"] if row else None
    finally:
        conn.close()

def create_student_with_password(name, password):
    conn = get_conn()
    try:
        hashed = _hash_password(password)
        sid = _insert_return_id(conn, "INSERT INTO students (name, password) VALUES (?, ?)", (name, hashed))
        for mod in ["Chimiothérapie", "CVC", "CCI", "Transfusion, Diabète, SNG", "Examen final"]:
            _ignore_insert(conn, "INSERT OR IGNORE INTO progress (student_id, module_name) VALUES (?, ?)", (sid, mod))
        cur2 = conn.execute("SELECT id FROM users WHERE username = ?", (name,))
        if not cur2.fetchone():
            conn.execute("INSERT INTO users (username, password, display_name, role) VALUES (?, ?, ?, 'student')", (name, hashed, name))
        conn.commit()
        return sid, None
    except Exception as e:
        if _is_integrity_error(e):
            return None, "Ce nom d'utilisateur existe déjà"
        raise
    finally:
        conn.close()

def set_student_password(student_id, new_password):
    hashed = _hash_password(new_password)
    conn = get_conn()
    try:
        conn.execute("UPDATE students SET password = ? WHERE id = ?", (hashed, student_id))
        conn.commit()
    finally:
        conn.close()

def verify_student_password(name, password):
    conn = get_conn()
    try:
        row = conn.execute("SELECT id, password FROM students WHERE name = ?", (name,)).fetchone()
        if not row:
            return None, "Étudiant introuvable"
        stored = row["password"] or ""
        if not stored:
            return row["id"], None
        if _check_password(password, stored):
            if stored and not stored.startswith("$2"):
                set_student_password(row["id"], password)
            return row["id"], None
        return None, "Mot de passe incorrect"
    finally:
        conn.close()

# ── Teacher auth ──

def check_teacher_password(password):
    ph = _placeholder(1)
    conn = get_conn()
    try:
        row = conn.execute(f"SELECT password FROM users WHERE role = 'teacher' AND is_active = 1 LIMIT 1").fetchone()
        if not row:
            return password == "Tarrad123"
        return _check_password(password, row["password"])
    finally:
        conn.close()

def update_teacher_password(new_password):
    hashed = _hash_password(new_password)
    ts = _now()
    conn = get_conn()
    try:
        conn.execute("UPDATE users SET password = ?, updated_at = ? WHERE role = 'teacher'", (hashed, ts))
        conn.commit()
    finally:
        conn.close()

# ── Courses ──

PDF_MAGIC = b"%PDF"
MAX_PDF_SIZE = 50 * 1024 * 1024

def validate_pdf(file_bytes, filename=""):
    if len(file_bytes) > MAX_PDF_SIZE:
        return False, "Fichier trop volumineux (max 50 Mo)"
    if not file_bytes.startswith(PDF_MAGIC):
        return False, "Le fichier n'est pas un PDF valide"
    if filename and not filename.lower().endswith('.pdf'):
        return False, "L'extension doit être .pdf"
    return True, None

def add_course(title, filename, filepath, filesize=0, mime_verified=0):
    conn = get_conn()
    try:
        conn.execute("INSERT INTO courses (title, filename, filepath, filesize, mime_verified) VALUES (?, ?, ?, ?, ?)", (title, filename, filepath, filesize, mime_verified))
        conn.commit()
    finally:
        conn.close()

def get_courses():
    conn = get_conn()
    try:
        rows = conn.execute("SELECT * FROM courses ORDER BY uploaded_at DESC").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def delete_course(course_id):
    conn = get_conn()
    try:
        row = conn.execute("SELECT filepath FROM courses WHERE id = ?", (course_id,)).fetchone()
        if row:
            fp = row["filepath"]
            if os.path.exists(fp):
                os.remove(fp)
        conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
        conn.commit()
    finally:
        conn.close()

def init_courses_table():
    pass

# ── Concept Maps ──

def get_teacher_concept_maps():
    conn = get_conn()
    try:
        rows = conn.execute("SELECT * FROM concept_maps ORDER BY updated_at DESC").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def get_concept_map_by_module(module_name):
    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM concept_maps WHERE module_name = ?", (module_name,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def save_concept_map(module_name, title, emoji, color, nodes_data):
    ts = _now()
    conn = get_conn()
    try:
        existing = conn.execute("SELECT id FROM concept_maps WHERE module_name = ?", (module_name,)).fetchone()
        if existing:
            conn.execute("UPDATE concept_maps SET title=?, emoji=?, color=?, nodes_data=?, updated_at=? WHERE module_name=?", (title, emoji, color, nodes_data, ts, module_name))
        else:
            conn.execute("INSERT INTO concept_maps (module_name, title, emoji, color, nodes_data) VALUES (?, ?, ?, ?, ?)", (module_name, title, emoji, color, nodes_data))
        conn.commit()
    finally:
        conn.close()

def delete_concept_map(cmap_id):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM concept_maps WHERE id = ?", (cmap_id,))
        conn.commit()
    finally:
        conn.close()

# ── Student results ──

def get_all_students():
    conn = get_conn()
    try:
        rows = conn.execute("""
            SELECT s.id, s.name, s.created_at,
                   COUNT(DISTINCT p.module_name) as modules_attempted,
                   COALESCE(SUM(p.questions_answered), 0) as total_answered,
                   COALESCE(SUM(p.questions_correct), 0) as total_correct,
                   COUNT(qs.id) as quiz_count
            FROM students s
            LEFT JOIN progress p ON p.student_id = s.id
            LEFT JOIN quiz_sessions qs ON qs.student_id = s.id
            GROUP BY s.id
            ORDER BY s.name
        """).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def get_student_details(sid):
    conn = get_conn()
    try:
        progress = conn.execute("SELECT * FROM progress WHERE student_id = ? ORDER BY module_name", (sid,)).fetchall()
        sessions = conn.execute("SELECT * FROM quiz_sessions WHERE student_id = ? ORDER BY completed_at DESC LIMIT 20", (sid,)).fetchall()
        return [dict(r) for r in progress], [dict(r) for r in sessions]
    finally:
        conn.close()

# ── Log Sessions ──

def record_login(student_id):
    conn = get_conn()
    now = _now()
    today = now[:10]
    try:
        conn.execute("INSERT INTO log_sessions (student_id, login_time, date) VALUES (?, ?, ?)", (student_id, now, today))
        conn.commit()
    finally:
        conn.close()

def record_logout(student_id):
    conn = get_conn()
    now = _now()
    try:
        conn.execute("UPDATE log_sessions SET logout_time = ? WHERE student_id = ? AND logout_time IS NULL", (now, student_id))
        conn.commit()
    finally:
        conn.close()

def get_logs_for_date(date):
    conn = get_conn()
    try:
        rows = conn.execute("SELECT ls.*, s.name as student_name FROM log_sessions ls JOIN students s ON s.id = ls.student_id WHERE ls.date = ? ORDER BY s.name, ls.login_time", (date,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def get_logs_for_student(student_id):
    conn = get_conn()
    try:
        rows = conn.execute("SELECT * FROM log_sessions WHERE student_id = ? ORDER BY login_time DESC LIMIT 50", (student_id,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def get_log_summary(date):
    conn = get_conn()
    try:
        rows = conn.execute("""
            SELECT s.id, s.name, COUNT(ls.id) as sessions_count,
                   MIN(ls.login_time) as first_login, MAX(ls.logout_time) as last_logout
            FROM students s LEFT JOIN log_sessions ls ON ls.student_id = s.id AND ls.date = ?
            GROUP BY s.id ORDER BY s.name
        """, (date,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def get_log_dates():
    conn = get_conn()
    try:
        rows = conn.execute("SELECT DISTINCT date FROM log_sessions ORDER BY date DESC").fetchall()
        return [r["date"] for r in rows]
    finally:
        conn.close()

def delete_student(student_id):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM progress WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM quiz_sessions WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM log_sessions WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM attendance WHERE student_id = ?", (student_id,))
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
    finally:
        conn.close()

def clear_all_history():
    conn = get_conn()
    try:
        conn.execute("DELETE FROM log_sessions")
        conn.execute("DELETE FROM attendance")
        conn.commit()
    finally:
        conn.close()

# ── Attendance ──

def mark_attendance(student_id, date, status):
    ts = _now()
    conn = get_conn()
    try:
        conn.execute("INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?) ON CONFLICT(student_id, date) DO UPDATE SET status = ?, updated_at = ?", (student_id, date, status, status, ts))
        conn.commit()
    finally:
        conn.close()

def get_attendance_for_date(date):
    conn = get_conn()
    try:
        rows = conn.execute("SELECT a.*, s.name as student_name FROM attendance a JOIN students s ON s.id = a.student_id WHERE a.date = ? ORDER BY s.name", (date,)).fetchall()
        return {r["student_id"]: {"status": r["status"], "student_name": r["student_name"]} for r in rows}
    finally:
        conn.close()

def get_student_attendance_summary(student_id):
    conn = get_conn()
    try:
        total = conn.execute("SELECT COUNT(*) as cnt FROM attendance WHERE student_id = ?", (student_id,)).fetchone()["cnt"]
        absences = conn.execute("SELECT COUNT(*) as cnt FROM attendance WHERE student_id = ? AND status = 'absent'", (student_id,)).fetchone()["cnt"]
        return total, absences
    finally:
        conn.close()

def get_all_attendance_summary():
    conn = get_conn()
    try:
        rows = conn.execute("""
            SELECT s.id, s.name, COUNT(a.id) as total_days,
                   SUM(CASE WHEN a.status = 'absent' THEN 1 ELSE 0 END) as total_absences,
                   SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) as total_presents,
                   MAX(a.date) as last_date
            FROM students s LEFT JOIN attendance a ON a.student_id = s.id
            GROUP BY s.id ORDER BY s.name
        """).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def get_attendance_dates():
    conn = get_conn()
    try:
        rows = conn.execute("SELECT DISTINCT date FROM attendance ORDER BY date DESC").fetchall()
        return [r["date"] for r in rows]
    finally:
        conn.close()

# ── Notes ──

def get_notes(user_id, module_name=None):
    conn = get_conn()
    try:
        if module_name:
            rows = conn.execute("SELECT * FROM notes WHERE user_id = ? AND module_name = ? ORDER BY updated_at DESC", (user_id, module_name)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM notes WHERE user_id = ? ORDER BY updated_at DESC", (user_id,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def save_note(user_id, module_name, section_title, content):
    ts = _now()
    conn = get_conn()
    try:
        existing = conn.execute("SELECT id FROM notes WHERE user_id = ? AND module_name = ? AND section_title = ?", (user_id, module_name, section_title)).fetchone()
        if existing:
            conn.execute("UPDATE notes SET content = ?, updated_at = ? WHERE id = ?", (content, ts, existing["id"]))
        else:
            conn.execute("INSERT INTO notes (user_id, module_name, section_title, content) VALUES (?, ?, ?, ?)", (user_id, module_name, section_title, content))
        conn.commit()
    finally:
        conn.close()

def delete_note(note_id):
    conn = get_conn()
    try:
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()
    finally:
        conn.close()

# ── Badges ──

BADGE_DEFS = {
    "first_quiz": "Premier quiz",
    "score_100": "Score parfait",
    "all_modules": "Tous les modules",
    "ten_quizzes": "10 quiz complétés",
    "fast_learner": "Apprentissage rapide",
}

def award_badge(user_id, badge_key):
    label = BADGE_DEFS.get(badge_key, badge_key)
    conn = get_conn()
    try:
        _ignore_insert(conn, "INSERT OR IGNORE INTO badges (user_id, badge_key, badge_label) VALUES (?, ?, ?)", (user_id, badge_key, label))
        conn.commit()
        return True
    except Exception as e:
        if _is_integrity_error(e):
            return False
        raise
    finally:
        conn.close()

def get_user_badges(user_id):
    conn = get_conn()
    try:
        rows = conn.execute("SELECT * FROM badges WHERE user_id = ? ORDER BY earned_at", (user_id,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def check_and_award_badges(user_id, sid):
    conn = get_conn()
    try:
        session_count = conn.execute("SELECT COUNT(*) as cnt FROM quiz_sessions WHERE student_id = ?", (sid,)).fetchone()["cnt"]
    finally:
        conn.close()
    awards = []
    if session_count == 1:
        award_badge(user_id, "first_quiz")
        awards.append("first_quiz")
    if session_count >= 10:
        award_badge(user_id, "ten_quizzes")
        awards.append("ten_quizzes")
    progress = get_progress(sid)
    if all(p["completed"] for p in progress):
        award_badge(user_id, "all_modules")
        awards.append("all_modules")
    last_sessions = get_all_sessions(sid)
    if last_sessions and last_sessions[0]["score"] == last_sessions[0]["total"] and last_sessions[0]["total"] > 0:
        award_badge(user_id, "score_100")
        awards.append("score_100")
    return awards

# ── Search Index ──

def rebuild_search_index():
    conn = get_conn()
    try:
        conn.execute("DELETE FROM search_index")
        from modules import chimio, cvc, cci, transfusion_diabete_sng
        modules_data = [
            ("Chimiothérapie", chimio),
            ("CVC", cvc),
            ("CCI", cci),
            ("Transfusion, Diabète, SNG", transfusion_diabete_sng),
        ]
        for mod_name, mod in modules_data:
            for section_title, items in mod.CONTENT:
                i = 0
                while i < len(items):
                    t = items[i]
                    if t in ("text", "bullet", "subtitle") and i + 1 < len(items):
                        i += 1
                        conn.execute(
                            "INSERT INTO search_index (module_name, section_title, content, content_type) VALUES (?, ?, ?, ?)",
                            (mod_name, section_title, items[i], t),
                        )
                    i += 1
        conn.commit()
    finally:
        conn.close()

def search_course_content(query):
    conn = get_conn()
    like = f"%{query}%"
    try:
        if _backend == "postgres":
            rows = conn.execute(
                "SELECT DISTINCT module_name, section_title, content, content_type FROM search_index WHERE content ILIKE $1 ORDER BY module_name, section_title",
                (like,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT DISTINCT module_name, section_title, content, content_type FROM search_index WHERE content LIKE ? ORDER BY module_name, section_title",
                (like,),
            ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

# ── Analytics (teacher) ──

def get_module_stats():
    conn = get_conn()
    try:
        rows = conn.execute("""
            SELECT p.module_name,
                   COUNT(DISTINCT p.student_id) as students_attempted,
                   COALESCE(ROUND(AVG(p.last_score), 1), 0) as avg_score,
                   SUM(p.questions_answered) as total_answered,
                   SUM(p.questions_correct) as total_correct
            FROM progress p
            GROUP BY p.module_name
            ORDER BY p.module_name
        """).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def get_quiz_trends(days=30):
    conn = get_conn()
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    try:
        if _backend == "postgres":
            rows = conn.execute("""
                SELECT completed_at::date as day, module_name,
                       COUNT(*) as count, ROUND(AVG(100.0 * score / total), 1) as avg_score
                FROM quiz_sessions WHERE completed_at >= $1
                GROUP BY completed_at::date, module_name ORDER BY day
            """, (since,)).fetchall()
        else:
            rows = conn.execute("""
                SELECT DATE(completed_at) as day, module_name,
                       COUNT(*) as count, ROUND(AVG(100.0 * score / total), 1) as avg_score
                FROM quiz_sessions WHERE completed_at >= ?
                GROUP BY DATE(completed_at), module_name ORDER BY day
            """, (since,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
