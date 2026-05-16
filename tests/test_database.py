import sys, os, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest


@pytest.fixture(autouse=True)
def fresh_db():
    tmpdir = tempfile.mkdtemp()
    import database as _db
    orig_dir = _db.DB_DIR
    _db.DB_DIR = tmpdir
    _db.init_db()
    yield
    _db.DB_DIR = orig_dir


class TestPasswordHashing:
    def test_create_and_verify(self):
        from database import create_student_with_password, verify_student_password
        sid, err = create_student_with_password("testuser", "monpassword123")
        assert sid is not None
        assert err is None
        result, err = verify_student_password("testuser", "monpassword123")
        assert result == sid

    def test_wrong_password(self):
        from database import create_student_with_password, verify_student_password
        create_student_with_password("user2", "correctpw")
        result, err = verify_student_password("user2", "wrongpw")
        assert result is None

    def test_nonexistent_user(self):
        from database import verify_student_password
        result, err = verify_student_password("nobody", "pw")
        assert result is None

    def test_set_password(self):
        from database import create_student_with_password, set_student_password, verify_student_password
        sid, _ = create_student_with_password("changeme", "oldpw")
        set_student_password(sid, "newpw")
        result, err = verify_student_password("changeme", "newpw")
        assert result == sid


class TestUserRoles:
    def test_create_user(self):
        from database import get_or_create_user, verify_user_password
        uid = get_or_create_user("student1", "mypass", "Student One", "student")
        assert uid is not None
        user, err = verify_user_password("student1", "mypass")
        assert user is not None
        assert user["role"] == "student"

    def test_teacher_auth(self):
        from database import check_teacher_password, update_teacher_password
        assert check_teacher_password("Tarrad123") is True
        update_teacher_password("NewPass1")
        assert check_teacher_password("NewPass1") is True
        assert check_teacher_password("Tarrad123") is False


class TestProgress:
    def test_update(self):
        from database import get_or_create_student, update_progress, get_progress
        sid = get_or_create_student("progstudent")
        update_progress(sid, "Chimiothérapie", 8, 10)
        progress = get_progress(sid)
        chimio = [p for p in progress if p["module_name"] == "Chimiothérapie"]
        assert len(chimio) > 0
        assert chimio[0]["questions_correct"] == 8
        assert chimio[0]["last_score"] == 80.0


class TestQuizAndNotes:
    def test_quiz_sessions(self):
        from database import get_or_create_student, save_quiz_session, get_all_sessions
        sid = get_or_create_student("quizstudent")
        save_quiz_session(sid, "CVC", 7, 10, '[]')
        sessions = get_all_sessions(sid)
        assert len(sessions) == 1
        assert sessions[0]["score"] == 7

    def test_save_and_get_notes(self):
        from database import get_or_create_user, save_note, get_notes
        uid = get_or_create_user("notetaker", "pass", "Note Taker", "student")
        save_note(uid, "Chimiothérapie", "Section 1", "Mes notes")
        notes = get_notes(uid, "Chimiothérapie")
        assert len(notes) == 1
        assert notes[0]["content"] == "Mes notes"


class TestBadges:
    def test_award_and_get(self):
        from database import get_or_create_user, award_badge, get_user_badges
        uid = get_or_create_user("badgeuser", "pass", "", "student")
        award_badge(uid, "first_quiz")
        award_badge(uid, "score_100")
        badges = get_user_badges(uid)
        assert len(badges) == 2


class TestPDFValidation:
    def test_valid(self):
        from database import validate_pdf
        assert validate_pdf(b"%PDF-1.4\ncontent", "test.pdf") == (True, None)

    def test_invalid_magic(self):
        from database import validate_pdf
        ok, err = validate_pdf(b"not a pdf", "test.pdf")
        assert ok is False

    def test_wrong_extension(self):
        from database import validate_pdf
        ok, err = validate_pdf(b"%PDF-1.4\ncontent", "test.txt")
        assert ok is False

    def test_oversized(self):
        from database import validate_pdf, MAX_PDF_SIZE
        ok, err = validate_pdf(b"%PDF-" + b"x" * (MAX_PDF_SIZE + 1), "big.pdf")
        assert ok is False


class TestCache:
    def test_basic(self):
        from cache import get_cache
        c = get_cache()
        c.set("k", "v", ttl=60)
        assert c.get("k") == "v"
        c.delete("k")
        assert c.get("k") is None

    def test_expiry(self):
        from cache import get_cache
        c = get_cache()
        c.set("exp", "val", ttl=-1)
        import time
        time.sleep(0.05)
        assert c.get("exp") is None
