"""Database abstraction (SQLite local /tmp + PostgreSQL via DATABASE_URL) and seed data."""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import sqlite3
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

try:
    from .security import STAGE_AUTHORIZED_ROLE, compute_audit_hash, generate_signature_code, hash_password
except ImportError:
    try:
        from api.security import STAGE_AUTHORIZED_ROLE, compute_audit_hash, generate_signature_code, hash_password
    except ImportError:
        from security import STAGE_AUTHORIZED_ROLE, compute_audit_hash, generate_signature_code, hash_password

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_LOCAL_DB = BASE_DIR / "data" / "nvu_investigations.db"


def _get_database_url() -> str:
    return (
        os.environ.get("DATABASE_URL")
        or os.environ.get("POSTGRES_URL")
        or os.environ.get("POSTGRES_PRISMA_URL")
        or ""
    ).strip()


def is_postgres() -> bool:
    url = _get_database_url()
    return url.startswith("postgres://") or url.startswith("postgresql://")


def get_sqlite_path() -> Path:
    if os.environ.get("VERCEL"):
        return Path(tempfile.gettempdir()) / "nvu_investigations.db"
    DEFAULT_LOCAL_DB.parent.mkdir(parents=True, exist_ok=True)
    return DEFAULT_LOCAL_DB


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_iso() -> str:
    return date.today().isoformat()


def future_date_iso(days: int) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


def past_date_iso(days: int) -> str:
    return (date.today() - timedelta(days=days)).isoformat()


class DB:
    """Thin unified wrapper over sqlite3 and psycopg (PostgreSQL)."""

    def __init__(self) -> None:
        self.pg = is_postgres()
        if self.pg:
            psycopg = importlib.import_module("psycopg")
            dict_row = importlib.import_module("psycopg.rows").dict_row

            url = _get_database_url()
            if url.startswith("postgres://"):
                url = "postgresql://" + url[len("postgres://") :]
            self.conn = psycopg.connect(url, row_factory=dict_row, prepare_threshold=None)
        else:
            path = get_sqlite_path()
            self.conn = sqlite3.connect(str(path), check_same_thread=False)
            self.conn.row_factory = sqlite3.Row

    def __enter__(self) -> "DB":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        try:
            if exc_type is not None:
                self.conn.rollback()
            else:
                self.conn.commit()
        finally:
            self.conn.close()

    def _adapt_sql(self, sql: str) -> str:
        if self.pg:
            return sql.replace("?", "%s")
        return sql

    def fetchall(self, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        q = self._adapt_sql(sql)
        if self.pg:
            with self.conn.cursor() as cur:
                cur.execute(q, params)
                return [dict(r) for r in cur.fetchall()]
        cur = self.conn.execute(q, params)
        return [dict(r) for r in cur.fetchall()]

    def fetchone(self, sql: str, params: tuple[Any, ...] = ()) -> Optional[dict[str, Any]]:
        q = self._adapt_sql(sql)
        if self.pg:
            with self.conn.cursor() as cur:
                cur.execute(q, params)
                row = cur.fetchone()
                return dict(row) if row else None
        cur = self.conn.execute(q, params)
        row = cur.fetchone()
        return dict(row) if row else None

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        q = self._adapt_sql(sql)
        if self.pg:
            with self.conn.cursor() as cur:
                cur.execute(q, params)
                return cur.rowcount
        cur = self.conn.execute(q, params)
        return cur.rowcount

    def insert(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        q = self._adapt_sql(sql)
        if self.pg:
            if "RETURNING" not in q.upper():
                q = q.rstrip(";") + " RETURNING id"
            with self.conn.cursor() as cur:
                cur.execute(q, params)
                row = cur.fetchone()
                return int(row["id"]) if row and "id" in row else 0
        cur = self.conn.execute(q, params)
        return int(cur.lastrowid or 0)


_SCHEMA_INITIALIZED = False


def init_db() -> None:
    """Create tables if needed and seed initial data on first run."""
    global _SCHEMA_INITIALIZED
    if _SCHEMA_INITIALIZED and (is_postgres() or get_sqlite_path().exists()):
        return

    with DB() as db:
        pk = "SERIAL PRIMARY KEY" if db.pg else "INTEGER PRIMARY KEY AUTOINCREMENT"
        blob = "BYTEA" if db.pg else "BLOB"

        statements = [
            f"""
            CREATE TABLE IF NOT EXISTS faculties (
                id TEXT PRIMARY KEY,
                name_ar TEXT NOT NULL,
                name_en TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS users (
                id {pk},
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name_ar TEXT NOT NULL,
                full_name_en TEXT NOT NULL,
                role TEXT NOT NULL,
                faculty_id TEXT NOT NULL DEFAULT 'all',
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS regulations (
                id {pk},
                type_ar TEXT NOT NULL,
                type_en TEXT NOT NULL,
                article_ar TEXT NOT NULL DEFAULT '',
                article_en TEXT NOT NULL DEFAULT '',
                text_ar TEXT NOT NULL DEFAULT '',
                text_en TEXT NOT NULL DEFAULT '',
                penalty_ar TEXT NOT NULL DEFAULT '',
                penalty_en TEXT NOT NULL DEFAULT '',
                repeat_penalty_ar TEXT NOT NULL DEFAULT '',
                repeat_penalty_en TEXT NOT NULL DEFAULT ''
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS cases (
                id {pk},
                complaint_number TEXT UNIQUE NOT NULL,
                faculty_id TEXT NOT NULL,
                student_name TEXT NOT NULL,
                student_id TEXT NOT NULL,
                academic_level TEXT NOT NULL,
                subject_type TEXT NOT NULL DEFAULT 'student',
                civil_service_employee INTEGER NOT NULL DEFAULT 0,
                violation_type_ar TEXT NOT NULL,
                violation_type_en TEXT NOT NULL,
                incident_date TEXT NOT NULL,
                incident_time TEXT NOT NULL DEFAULT '',
                location TEXT NOT NULL DEFAULT '',
                complaint_source TEXT NOT NULL DEFAULT 'faculty_member',
                priority TEXT NOT NULL DEFAULT 'medium',
                confidentiality TEXT NOT NULL DEFAULT 'normal',
                complainant_name TEXT NOT NULL DEFAULT '',
                witnesses TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL,
                legal_article TEXT NOT NULL DEFAULT '',
                penalty TEXT NOT NULL DEFAULT '',
                committee_members TEXT NOT NULL DEFAULT '',
                current_stage INTEGER NOT NULL DEFAULT 0,
                stage_started_at TEXT NOT NULL,
                is_closed INTEGER NOT NULL DEFAULT 0,
                is_dismissed INTEGER NOT NULL DEFAULT 0,
                dismiss_reason TEXT NOT NULL DEFAULT '',
                closed_at TEXT NOT NULL DEFAULT '',
                created_by_id INTEGER,
                created_by_name TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS case_stages (
                id {pk},
                case_id INTEGER NOT NULL,
                stage_index INTEGER NOT NULL,
                status TEXT NOT NULL,
                started_at TEXT NOT NULL DEFAULT '',
                completed_at TEXT NOT NULL DEFAULT '',
                assigned_role TEXT NOT NULL,
                responsible_user_id INTEGER,
                responsible_user_name TEXT NOT NULL DEFAULT '',
                notes TEXT NOT NULL DEFAULT '',
                signature_code TEXT NOT NULL DEFAULT '',
                signed_at TEXT NOT NULL DEFAULT ''
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS sessions (
                id {pk},
                case_id INTEGER NOT NULL,
                session_date TEXT NOT NULL,
                session_time TEXT NOT NULL DEFAULT '',
                location TEXT NOT NULL DEFAULT '',
                topic TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'scheduled',
                created_by_name TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS case_files (
                id {pk},
                case_id INTEGER,
                appeal_id INTEGER,
                stage_index INTEGER,
                category TEXT NOT NULL DEFAULT 'evidence',
                filename TEXT NOT NULL,
                mime_type TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                sha256 TEXT NOT NULL,
                content {blob} NOT NULL,
                uploaded_by_id INTEGER,
                uploaded_by_name TEXT NOT NULL DEFAULT '',
                uploaded_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS appeals (
                id {pk},
                appeal_number TEXT UNIQUE NOT NULL,
                case_id INTEGER NOT NULL,
                current_step INTEGER NOT NULL DEFAULT 1,
                status TEXT NOT NULL DEFAULT 'submitted',
                submitted_at TEXT NOT NULL,
                hearing_date TEXT NOT NULL DEFAULT '',
                reasons TEXT NOT NULL,
                reviewer_id INTEGER,
                reviewer_name TEXT NOT NULL DEFAULT '',
                decision_outcome TEXT NOT NULL DEFAULT '',
                result_notes TEXT NOT NULL DEFAULT '',
                notified_at TEXT NOT NULL DEFAULT '',
                closed_at TEXT NOT NULL DEFAULT '',
                created_by_name TEXT NOT NULL DEFAULT '',
                updated_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id {pk},
                case_id INTEGER,
                appeal_id INTEGER,
                actor_user_id INTEGER,
                actor_name TEXT NOT NULL,
                actor_role TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT NOT NULL,
                ip_address TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                prev_hash TEXT NOT NULL,
                entry_hash TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS student_notifications (
                id {pk},
                case_id INTEGER NOT NULL,
                student_id TEXT NOT NULL,
                complaint_number TEXT NOT NULL,
                event_type TEXT NOT NULL,
                title_ar TEXT NOT NULL,
                title_en TEXT NOT NULL,
                message_ar TEXT NOT NULL,
                message_en TEXT NOT NULL,
                webhook_status TEXT NOT NULL DEFAULT 'queued',
                created_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS bylaw_documents (
                id {pk},
                source_id TEXT NOT NULL DEFAULT 'uni_bylaw',
                title TEXT NOT NULL,
                filename TEXT NOT NULL,
                mime_type TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                chunk_count INTEGER NOT NULL DEFAULT 0,
                uploaded_by_name TEXT NOT NULL DEFAULT '',
                uploaded_at TEXT NOT NULL
            )
            """,
            f"""
            CREATE TABLE IF NOT EXISTS bylaw_chunks (
                id {pk},
                doc_id INTEGER NOT NULL,
                source_id TEXT NOT NULL DEFAULT 'uni_bylaw',
                chunk_index INTEGER NOT NULL,
                article_ref TEXT NOT NULL DEFAULT '',
                content TEXT NOT NULL
            )
            """,
        ]
        for stmt in statements:
            db.execute(stmt)

        # Safe column migrations for existing SQLite / PostgreSQL databases
        for tbl, col, ddl in [
            ("cases", "subject_type", "TEXT NOT NULL DEFAULT 'student'"),
            ("cases", "civil_service_employee", "INTEGER NOT NULL DEFAULT 0"),
            ("bylaw_documents", "source_id", "TEXT NOT NULL DEFAULT 'uni_bylaw'"),
            ("bylaw_chunks", "source_id", "TEXT NOT NULL DEFAULT 'uni_bylaw'"),
        ]:
            if db.pg:
                has_col = db.fetchone(
                    "SELECT 1 AS ok FROM information_schema.columns WHERE table_schema = 'public' AND table_name = ? AND column_name = ?",
                    (tbl, col),
                )
            else:
                cols_info = db.fetchall(f"PRAGMA table_info({tbl})")
                has_col = any(c["name"] == col for c in cols_info)
            if not has_col:
                db.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} {ddl}")

        if not db.fetchone("SELECT key FROM app_settings WHERE key = 'recent_activities_roles'"):
            db.execute(
                "INSERT INTO app_settings (key, value, updated_at) VALUES (?, ?, ?)",
                ("recent_activities_roles", json.dumps(["ad"]), utc_now_iso()),
            )
        if not db.fetchone("SELECT key FROM app_settings WHERE key = 'case_edit_roles'"):
            db.execute(
                "INSERT INTO app_settings (key, value, updated_at) VALUES (?, ?, ?)",
                ("case_edit_roles", json.dumps(["sa", "vd", "ad"]), utc_now_iso()),
            )
        if not db.fetchone("SELECT key FROM app_settings WHERE key = 'portal_integration'"):
            import secrets

            db.execute(
                "INSERT INTO app_settings (key, value, updated_at) VALUES (?, ?, ?)",
                (
                    "portal_integration",
                    json.dumps({"enabled": False, "webhook_url": "", "api_key": "nvu_portal_" + secrets.token_hex(12)}),
                    utc_now_iso(),
                ),
            )

        existing = db.fetchone("SELECT COUNT(*) AS cnt FROM users")
        if existing and int(existing["cnt"]) == 0:
            _seed_data(db)

    _SCHEMA_INITIALIZED = True


def get_json_setting(db: DB, key: str, default: Any) -> Any:
    row = db.fetchone("SELECT value FROM app_settings WHERE key = ?", (key,))
    if not row:
        return default
    try:
        return json.loads(row["value"])
    except Exception:
        return default


def set_json_setting(db: DB, key: str, value: Any) -> None:
    raw = json.dumps(value, ensure_ascii=False)
    now = utc_now_iso()
    if db.fetchone("SELECT key FROM app_settings WHERE key = ?", (key,)):
        db.execute("UPDATE app_settings SET value = ?, updated_at = ? WHERE key = ?", (raw, now, key))
    else:
        db.execute("INSERT INTO app_settings (key, value, updated_at) VALUES (?, ?, ?)", (key, raw, now))


def append_audit(
    db: DB,
    *,
    case_id: Optional[int] = None,
    appeal_id: Optional[int] = None,
    actor_user_id: Optional[int] = None,
    actor_name: str,
    actor_role: str,
    action: str,
    details: str,
    ip_address: str = "",
    created_at: Optional[str] = None,
) -> int:
    """Append a tamper-evident hash-chained audit entry."""
    last = db.fetchone("SELECT entry_hash FROM audit_logs ORDER BY id DESC LIMIT 1")
    prev_hash = last["entry_hash"] if last else "GENESIS"
    ts = created_at or utc_now_iso()
    payload = {
        "case_id": case_id,
        "appeal_id": appeal_id,
        "actor_user_id": actor_user_id,
        "actor_name": actor_name,
        "actor_role": actor_role,
        "action": action,
        "details": details,
        "ip_address": ip_address,
        "created_at": ts,
    }
    entry_hash = compute_audit_hash(prev_hash, payload)
    return db.insert(
        """
        INSERT INTO audit_logs (
            case_id, appeal_id, actor_user_id, actor_name, actor_role,
            action, details, ip_address, created_at, prev_hash, entry_hash
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            case_id,
            appeal_id,
            actor_user_id,
            actor_name,
            actor_role,
            action,
            details,
            ip_address,
            ts,
            prev_hash,
            entry_hash,
        ),
    )


def _seed_data(db: DB) -> None:
    now = utc_now_iso()
    today = today_iso()

    # Faculties (start with default faculty; additional faculties are added via UI/Admin)
    faculties = [
        ("cs", "كلية الحاسبات والذكاء الاصطناعي", "Faculty of Computers & AI"),
    ]
    for fid, nar, nen in faculties:
        db.execute(
            "INSERT INTO faculties (id, name_ar, name_en, created_at) VALUES (?, ?, ?, ?)",
            (fid, nar, nen, now),
        )

    # Users (one per role for immediate evaluation + full RBAC)
    users = [
        ("sa@nvu.edu.eg", "Nvu@2026", "أ. سامي فؤاد", "Sami Fouad", "sa", "cs"),
        ("vd@nvu.edu.eg", "Nvu@2026", "د. هاني كمال", "Dr. Hani Kamal", "vd", "cs"),
        ("cm@nvu.edu.eg", "Nvu@2026", "د. ياسر عادل", "Dr. Yasser Adel", "cm", "cs"),
        ("dn@nvu.edu.eg", "Nvu@2026", "أ.د. طارق المنصوري", "Prof. Tarek El-Mansoury", "dn", "cs"),
        ("admin@nvu.edu.eg", "Admin@2026", "م. كريم نبيل", "Eng. Karim Nabil", "ad", "all"),
    ]
    user_ids: dict[str, int] = {}
    for email, pwd, nar, nen, role, fac in users:
        uid = db.insert(
            """
            INSERT INTO users (email, password_hash, full_name_ar, full_name_en, role, faculty_id, active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (email, hash_password(pwd), nar, nen, role, fac, now),
        )
        user_ids[role] = uid

    # Regulations
    regs = [
        (
            "غش في الامتحان",
            "Exam Cheating",
            "مادة (125) - اللائحة التنفيذية",
            "Article (125) - Executive Bylaws",
            "كل طالب يُضبط في حالة غش أو شروع فيه يُلغى امتحانه في المادة مع توقيع الجزاء المناسب.",
            "Any student caught cheating or attempting to cheat shall have the exam cancelled with appropriate disciplinary penalty.",
            "إلغاء امتحان المادة + إنذار رسمي",
            "Course exam cancellation + formal warning",
            "رسوب في دور الامتحان + إيقاف أسبوعين",
            "Fail all exams in session + 2-week suspension",
        ),
        (
            "انتحال شخصية",
            "Impersonation",
            "مادة (126) - انتحال الصفة",
            "Article (126) - Identity Fraud",
            "يُحظر دخول الامتحان أو التوقيع نيابة عن طالب آخر أو انتحال صفة جامعية.",
            "Entering an exam or signing on behalf of another student or impersonating university identity is strictly prohibited.",
            "فصل مؤقت لمدة فصل دراسي",
            "Temporary suspension for one semester",
            "فصل نهائي من الجامعة",
            "Permanent expulsion from the university",
        ),
        (
            "اعتداء على زميل أو موظف",
            "Assault on Peer or Staff",
            "مادة (128) - النظام العام",
            "Article (128) - Campus Conduct",
            "الاعتداء اللفظي أو البدني على أي من منسوبي الجامعة يستوجب المساءلة التأديبية الفورية.",
            "Verbal or physical assault against any university member requires immediate disciplinary action.",
            "فصل مؤقت + تعهد كتابي",
            "Temporary suspension + written undertaking",
            "فصل نهائي",
            "Permanent expulsion",
        ),
        (
            "إتلاف ممتلكات الكلية",
            "Damage to Faculty Property",
            "مادة (129) - صيانة المنشآت",
            "Article (129) - University Property",
            "يلتزم الطالب بتعويض قيمة التلفيات مع توقيع الجزاء التأديبي الملائم.",
            "The student shall compensate the cost of damages alongside the applicable disciplinary sanction.",
            "غرامة مالية بقيمة التلفيات + تعهد",
            "Financial restitution + written undertaking",
            "غرامة مضاعفة + إيقاف أسبوع",
            "Double fine + 1-week suspension",
        ),
        (
            "سلوك غير لائق",
            "Misconduct / Disruptive Behavior",
            "مادة (124) - الآداب الجامعية",
            "Article (124) - University Ethics",
            "الإخلال بالهدوء أو نظام المحاضرات والمعامل يُعد مخالفة تأديبية.",
            "Disrupting order in lectures or laboratories constitutes a disciplinary violation.",
            "إنذار / توبيخ رسمي",
            "Formal warning / reprimand",
            "إيقاف عن الدراسة لمدة أسبوع",
            "1-week academic suspension",
        ),
        (
            "تزوير مستند",
            "Document Forgery",
            "مادة (130) - النزاهة الأكاديمية",
            "Article (130) - Academic Integrity",
            "تقديم مستندات أو شهادات طبية مزورة يعرض الطالب للفصل النهائي والإحالة القانونية.",
            "Submitting forged documents or medical certificates subjects the student to expulsion and legal referral.",
            "فصل نهائي + إحالة للشؤون القانونية",
            "Permanent expulsion + legal referral",
            "فصل نهائي + إحالة للنيابة",
            "Permanent expulsion + prosecution referral",
        ),
    ]
    for r in regs:
        db.execute(
            """
            INSERT INTO regulations (
                type_ar, type_en, article_ar, article_en, text_ar, text_en,
                penalty_ar, penalty_en, repeat_penalty_ar, repeat_penalty_en
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            r,
        )

    # Helper to seed stages cleanly
    def seed_stages(case_id: int, current_stage: int, is_closed: bool, is_dismissed: bool, base_date: str) -> None:
        role_names = {
            "sa": "أ. سامي فؤاد",
            "vd": "د. هاني كمال",
            "cm": "د. ياسر عادل",
            "dn": "أ.د. طارق المنصوري",
        }
        for idx in range(6):
            r_code = STAGE_AUTHORIZED_ROLE[idx]
            if idx < current_stage or (is_closed and idx <= 5):
                st_status = "completed"
                s_at = base_date
                c_at = base_date
                resp_id = user_ids[r_code]
                resp_name = role_names[r_code]
                sig = generate_signature_code(case_id, idx, resp_id, c_at)
                signed = f"{c_at}T11:00:00Z"
                notes = "تمت المراجعة والاعتماد وفق اللائحة"
            elif idx == current_stage and is_dismissed:
                st_status = "rejected"
                s_at = base_date
                c_at = base_date
                resp_id = user_ids[r_code]
                resp_name = role_names[r_code]
                sig = ""
                signed = ""
                notes = "تم حفظ الشكوى لعدم كفاية الأدلة"
            elif idx == current_stage and not is_closed:
                st_status = "in_progress"
                s_at = base_date
                c_at = ""
                resp_id = user_ids[r_code]
                resp_name = role_names[r_code]
                sig = ""
                signed = ""
                notes = ""
            else:
                st_status = "pending"
                s_at = ""
                c_at = ""
                resp_id = None
                resp_name = ""
                sig = ""
                signed = ""
                notes = ""

            db.execute(
                """
                INSERT INTO case_stages (
                    case_id, stage_index, status, started_at, completed_at,
                    assigned_role, responsible_user_id, responsible_user_name,
                    notes, signature_code, signed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    case_id,
                    idx,
                    st_status,
                    s_at,
                    c_at,
                    r_code,
                    resp_id,
                    resp_name,
                    notes,
                    sig,
                    signed,
                ),
            )

    # Case 1: Active case at stage 3 (Repeat offender Ahmed Mohamed Ali)
    c1_date = past_date_iso(9)
    c1 = db.insert(
        """
        INSERT INTO cases (
            complaint_number, faculty_id, student_name, student_id, academic_level,
            violation_type_ar, violation_type_en, incident_date, incident_time, location,
            complaint_source, priority, confidentiality, complainant_name, witnesses,
            description, legal_article, penalty, committee_members, current_stage,
            stage_started_at, is_closed, is_dismissed, created_by_id, created_by_name,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?, ?, ?)
        """,
        (
            "NVU-2026-0001",
            "cs",
            "أحمد محمد علي",
            "20230145",
            "2",
            "غش في الامتحان",
            "Exam Cheating",
            c1_date,
            "10:30",
            "مدرج (2) - الدور الأرضي",
            "invigilator",
            "high",
            "restricted",
            "د. منى حسن",
            "أ. محمود رجب (ملاحظ اللجنة)",
            "ضبط الطالب بحوزته ورقة إجابات مدونة بخط اليد أثناء امتحان مادة البرمجة الهيكلية.",
            "مادة (125) - اللائحة التنفيذية",
            "",
            "د. ياسر عادل، د. نهى صلاح، أ. محمود رجب",
            3,
            past_date_iso(3),
            user_ids["sa"],
            "أ. سامي فؤاد",
            f"{c1_date}T09:00:00Z",
            now,
        ),
    )
    seed_stages(c1, 3, False, False, past_date_iso(8))

    # Case 2: Closed confirmed violation for Ahmed Mohamed Ali (prior violation + active appeal)
    c2_date = past_date_iso(18)
    c2_closed = past_date_iso(6)
    c2 = db.insert(
        """
        INSERT INTO cases (
            complaint_number, faculty_id, student_name, student_id, academic_level,
            violation_type_ar, violation_type_en, incident_date, incident_time, location,
            complaint_source, priority, confidentiality, complainant_name, witnesses,
            description, legal_article, penalty, committee_members, current_stage,
            stage_started_at, is_closed, is_dismissed, closed_at, created_by_id, created_by_name,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 6, ?, 1, 0, ?, ?, ?, ?, ?)
        """,
        (
            "NVU-2026-0002",
            "cs",
            "أحمد محمد علي",
            "20230145",
            "2",
            "سلوك غير لائق",
            "Misconduct / Disruptive Behavior",
            c2_date,
            "13:15",
            "معمل البرمجة (B3)",
            "security",
            "medium",
            "normal",
            "أمن الكلية",
            "فني المعمل أ. علاء سيد",
            "مشادة كلامية وإخلال بنظام معمل الحاسب أثناء السكشن العملي.",
            "مادة (124) - الآداب الجامعية",
            "إنذار رسمي",
            "د. ياسر عادل، د. كريم حسن",
            c2_closed,
            c2_closed,
            user_ids["sa"],
            "أ. سامي فؤاد",
            f"{c2_date}T12:00:00Z",
            now,
        ),
    )
    seed_stages(c2, 6, True, False, c2_closed)

    # Case 3: Active case at stage 1 (Sara Khaled)
    c3_date = past_date_iso(2)
    c3 = db.insert(
        """
        INSERT INTO cases (
            complaint_number, faculty_id, student_name, student_id, academic_level,
            violation_type_ar, violation_type_en, incident_date, incident_time, location,
            complaint_source, priority, confidentiality, complainant_name, witnesses,
            description, legal_article, penalty, committee_members, current_stage,
            stage_started_at, is_closed, is_dismissed, created_by_id, created_by_name,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, 0, 0, ?, ?, ?, ?)
        """,
        (
            "NVU-2026-0003",
            "cs",
            "سارة خالد إبراهيم",
            "20220310",
            "3",
            "إتلاف ممتلكات الكلية",
            "Damage to Faculty Property",
            c3_date,
            "11:45",
            "معمل الشبكات (402)",
            "admin_staff",
            "medium",
            "normal",
            "إدارة المعامل",
            "م. شريف طارق",
            "كسر شاشة جهاز حاسب رقم 14 بمعمل الشبكات نتيجة إهمال جسيم.",
            "مادة (129) - صيانة المنشآت",
            "",
            "",
            past_date_iso(1),
            user_ids["sa"],
            "أ. سامي فؤاد",
            f"{c3_date}T10:00:00Z",
            now,
        ),
    )
    seed_stages(c3, 1, False, False, past_date_iso(1))

    # Case 4: Today's new case at stage 0 (so Today's Cases & Pending Actions show immediately)
    c4 = db.insert(
        """
        INSERT INTO cases (
            complaint_number, faculty_id, student_name, student_id, academic_level,
            violation_type_ar, violation_type_en, incident_date, incident_time, location,
            complaint_source, priority, confidentiality, complainant_name, witnesses,
            description, legal_article, penalty, committee_members, current_stage,
            stage_started_at, is_closed, is_dismissed, created_by_id, created_by_name,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, 0, 0, ?, ?, ?, ?)
        """,
        (
            "NVU-2026-0004",
            "cs",
            "عمر حسام الدين",
            "20240088",
            "1",
            "تزوير مستند",
            "Document Forgery",
            today,
            "09:20",
            "مكتب شؤون الطلاب",
            "admin_staff",
            "urgent",
            "confidential",
            "أ. هبة الله مجدي",
            "مسؤول الأرشيف الطبي",
            "تقديم شهادة مرضية يشتبه في عدم صحتها لتبرير الغياب عن امتحان منتصف الفصل.",
            "مادة (130) - النزاهة الأكاديمية",
            "",
            "",
            today,
            user_ids["sa"],
            "أ. سامي فؤاد",
            now,
            now,
        ),
    )
    seed_stages(c4, 0, False, False, today)

    # Case 5: Dismissed case (no violation confirmed)
    c5_date = past_date_iso(12)
    c5 = db.insert(
        """
        INSERT INTO cases (
            complaint_number, faculty_id, student_name, student_id, academic_level,
            violation_type_ar, violation_type_en, incident_date, incident_time, location,
            complaint_source, priority, confidentiality, complainant_name, witnesses,
            description, legal_article, penalty, committee_members, current_stage,
            stage_started_at, is_closed, is_dismissed, dismiss_reason, closed_at,
            created_by_id, created_by_name, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 2, ?, 0, 1, ?, ?, ?, ?, ?, ?)
        """,
        (
            "NVU-2026-0005",
            "cs",
            "مريم طارق عبد الله",
            "20220419",
            "3",
            "سلوك غير لائق",
            "Misconduct / Disruptive Behavior",
            c5_date,
            "14:00",
            "ساحة الكلية",
            "student",
            "low",
            "normal",
            "طالب بالفرقة الثالثة",
            "لا يوجد",
            "بلاغ عن مشادة خارج القاعة، وبسماع الأقوال تبيّن عدم وجود مخالفة لائحية.",
            "مادة (124) - الآداب الجامعية",
            "",
            "د. ياسر عادل",
            past_date_iso(10),
            "عدم كفاية الأدلة وثبوت حسن النية",
            past_date_iso(10),
            user_ids["cm"],
            "د. ياسر عادل",
            f"{c5_date}T15:00:00Z",
            now,
        ),
    )
    seed_stages(c5, 2, False, True, past_date_iso(10))

    # Sample evidence file attached to Case 1 (real downloadable text/report evidence)
    sample_bytes = (
        "جامعة وادي النيل - محضر ضبط واقعة امتحان\n"
        "رقم الملف: NVU-2026-0001\n"
        "الطالب: أحمد محمد علي (20230145)\n"
        "المراقب: أ. محمود رجب\n"
        "الواقعة: تم ضبط ورقة إجابات أثناء امتحان مادة البرمجة الهيكلية.\n"
    ).encode("utf-8")
    db.execute(
        """
        INSERT INTO case_files (
            case_id, appeal_id, stage_index, category, filename, mime_type,
            file_size, sha256, content, uploaded_by_id, uploaded_by_name, uploaded_at
        ) VALUES (?, NULL, 0, 'evidence', ?, 'text/plain; charset=utf-8', ?, ?, ?, ?, ?, ?)
        """,
        (
            c1,
            "محضر_الضبط_NVU-2026-0001.txt",
            len(sample_bytes),
            hashlib.sha256(sample_bytes).hexdigest(),
            sample_bytes,
            user_ids["sa"],
            "أ. سامي فؤاد",
            f"{c1_date}T09:15:00Z",
        ),
    )

    # Upcoming sessions
    db.execute(
        """
        INSERT INTO sessions (case_id, session_date, session_time, location, topic, notes, status, created_by_name, created_at)
        VALUES (?, ?, '11:00', 'قاعة التحقيقات (1)', 'مناقشة توصية اللجنة في حالة التكرار', 'جلسة المداولة النهائية', 'scheduled', 'د. ياسر عادل', ?)
        """,
        (c1, future_date_iso(2), now),
    )
    db.execute(
        """
        INSERT INTO sessions (case_id, session_date, session_time, location, topic, notes, status, created_by_name, created_at)
        VALUES (?, ?, '10:00', 'مكتب وكيل الكلية', 'فحص محضر تلفيات معمل الشبكات', 'استدعاء فني المعمل والطالبة', 'scheduled', 'د. هاني كمال', ?)
        """,
        (c3, future_date_iso(4), now),
    )

    # Seed an active Appeal on Case 2 (step 3: Under Review)
    ap1_id = db.insert(
        """
        INSERT INTO appeals (
            appeal_number, case_id, current_step, status, submitted_at, hearing_date,
            reasons, reviewer_id, reviewer_name, decision_outcome, result_notes,
            notified_at, closed_at, created_by_name, updated_at
        ) VALUES (?, ?, 3, 'under_review', ?, ?, ?, ?, ?, '', '', '', '', ?, ?)
        """,
        (
            "APL-2026-0001",
            c2,
            past_date_iso(4),
            future_date_iso(3),
            "يلتمس الطالب إعادة النظر في الإنذار الرسمي لوجود التباس في ظروف المشادة بالمعمل.",
            user_ids["vd"],
            "د. هاني كمال",
            "أ. سامي فؤاد",
            now,
        ),
    )

    # Initial hash-chained audit entries
    append_audit(
        db,
        case_id=c1,
        actor_user_id=user_ids["sa"],
        actor_name="أ. سامي فؤاد",
        actor_role="sa",
        action="case_created",
        details="قيد الشكوى رقم NVU-2026-0001 وإرفاق محضر الضبط",
        created_at=f"{c1_date}T09:05:00Z",
    )
    append_audit(
        db,
        case_id=c2,
        actor_user_id=user_ids["dn"],
        actor_name="أ.د. طارق المنصوري",
        actor_role="dn",
        action="decision_approved",
        details="اعتماد قرار الإنذار الرسمي للملف NVU-2026-0002",
        created_at=f"{c2_closed}T14:00:00Z",
    )
    append_audit(
        db,
        case_id=c2,
        appeal_id=ap1_id,
        actor_user_id=user_ids["sa"],
        actor_name="أ. سامي فؤاد",
        actor_role="sa",
        action="appeal_submitted",
        details="تقديم طلب التظلم رقم APL-2026-0001 على القرار",
        created_at=f"{past_date_iso(4)}T10:30:00Z",
    )
    append_audit(
        db,
        case_id=c4,
        actor_user_id=user_ids["sa"],
        actor_name="أ. سامي فؤاد",
        actor_role="sa",
        action="case_created",
        details="قيد الشكوى العاجلة NVU-2026-0004 (شبهة تزوير شهادة مرضية)",
        created_at=now,
    )
