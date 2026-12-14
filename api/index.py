"""FastAPI backend for Wadi El-Nile University Student Investigations System (Vercel + Local)."""

from __future__ import annotations

import csv
import hashlib
import hmac
import io
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Optional
from urllib.parse import quote, unquote

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

if __package__ in (None, ""):
    _ROOT_DIR = str(Path(__file__).resolve().parent.parent)
    _API_DIR = str(Path(__file__).resolve().parent)
    if _ROOT_DIR not in sys.path:
        sys.path.insert(0, _ROOT_DIR)
    if _API_DIR not in sys.path:
        sys.path.insert(0, _API_DIR)
    try:
        from api.db import DB, append_audit, get_json_setting, init_db, is_postgres, set_json_setting, today_iso, utc_now_iso
        from api.rag import LEGAL_SOURCES, ingest_legal_document, predict_penalty_with_rag
        from api.security import (
            ROLES,
            SESSION_COOKIE_NAME,
            SESSION_TTL_SECONDS,
            STAGE_AUTHORIZED_ROLE,
            can_sign_stage,
            can_view_confidential,
            compute_audit_hash,
            create_session_token,
            generate_signature_code,
            hash_password,
            verify_password,
            verify_session_token,
        )
    except ImportError:
        from db import DB, append_audit, get_json_setting, init_db, is_postgres, set_json_setting, today_iso, utc_now_iso
        from rag import LEGAL_SOURCES, ingest_legal_document, predict_penalty_with_rag
        from security import (
            ROLES,
            SESSION_COOKIE_NAME,
            SESSION_TTL_SECONDS,
            STAGE_AUTHORIZED_ROLE,
            can_sign_stage,
            can_view_confidential,
            compute_audit_hash,
            create_session_token,
            generate_signature_code,
            hash_password,
            verify_password,
            verify_session_token,
        )
else:
    from .db import DB, append_audit, get_json_setting, init_db, is_postgres, set_json_setting, today_iso, utc_now_iso
    from .rag import LEGAL_SOURCES, ingest_legal_document, predict_penalty_with_rag
    from .security import (
        ROLES,
        SESSION_COOKIE_NAME,
        SESSION_TTL_SECONDS,
        STAGE_AUTHORIZED_ROLE,
        can_sign_stage,
        can_view_confidential,
        compute_audit_hash,
        create_session_token,
        generate_signature_code,
        hash_password,
        verify_password,
        verify_session_token,
    )

STAGE_SLA_DAYS = [2, 3, 7, 5, 5, 3]
MAX_FILE_BYTES = 4 * 1024 * 1024  # 4 MB safe for Vercel serverless payloads
REPEAT_THRESHOLD = 2

app = FastAPI(title="Wadi El-Nile University - Student Investigations API", version="2.0.0", redirect_slashes=False)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501",
        "http://127.0.0.1:3000",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    init_db()


def _client_ip(request: Request) -> str:
    xff = request.headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()
    return request.client.host if request.client else ""


def _ensure_init() -> None:
    init_db()


def _extract_token(request: Request) -> Optional[str]:
    cookie_tok = request.cookies.get(SESSION_COOKIE_NAME)
    if cookie_tok:
        return cookie_tok
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    q_tok = request.query_params.get("token")
    if q_tok:
        return q_tok.strip()
    return None


def get_current_user(request: Request) -> dict[str, Any]:
    _ensure_init()
    token = _extract_token(request)
    payload = verify_session_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    with DB() as db:
        user = db.fetchone(
            """
            SELECT id, email, full_name_ar, full_name_en, role, faculty_id, active
            FROM users WHERE id = ?
            """,
            (int(payload["sub"]),),
        )
    if not user or not user.get("active"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account disabled or not found")
    return user


def _case_classification(c: dict[str, Any]) -> str:
    if c["is_dismissed"]:
        return "dismissed"
    if c["is_closed"] or int(c["current_stage"]) >= 6:
        return "confirmed"
    return "pending"


def _stage_due_date(c: dict[str, Any]) -> str:
    st = int(c["current_stage"])
    if st >= 6:
        return ""
    base = c.get("stage_started_at") or c.get("incident_date") or today_iso()
    try:
        dt = date.fromisoformat(base[:10])
    except ValueError:
        dt = date.today()
    return (dt + timedelta(days=STAGE_SLA_DAYS[st])).isoformat()


def _is_overdue(c: dict[str, Any]) -> bool:
    if c["is_closed"] or c["is_dismissed"] or int(c["current_stage"]) >= 6:
        return False
    due = _stage_due_date(c)
    return bool(due and due < today_iso())


def _enrich_case_summary(c: dict[str, Any], repeat_map: dict[str, int]) -> dict[str, Any]:
    out = dict(c)
    out["classification"] = _case_classification(c)
    out["due_date"] = _stage_due_date(c)
    out["overdue"] = _is_overdue(c)
    out["repeat_count"] = repeat_map.get(c["student_id"], 1)
    return out


def _repeat_counts(db: DB) -> dict[str, int]:
    rows = db.fetchall(
        "SELECT student_id, COUNT(*) AS cnt FROM cases WHERE is_dismissed = 0 GROUP BY student_id"
    )
    return {r["student_id"]: int(r["cnt"]) for r in rows}


def _next_complaint_number(db: DB) -> str:
    year = str(date.today().year)
    prefix = f"NVU-{year}-"
    rows = db.fetchall(
        "SELECT complaint_number FROM cases WHERE complaint_number LIKE ?",
        (prefix + "%",),
    )
    max_num = 0
    for r in rows:
        try:
            max_num = max(max_num, int(r["complaint_number"].split("-")[-1]))
        except Exception:
            pass
    return f"{prefix}{max_num + 1:04d}"


def _next_appeal_number(db: DB) -> str:
    year = str(date.today().year)
    prefix = f"APL-{year}-"
    rows = db.fetchall(
        "SELECT appeal_number FROM appeals WHERE appeal_number LIKE ?",
        (prefix + "%",),
    )
    max_num = 0
    for r in rows:
        try:
            max_num = max(max_num, int(r["appeal_number"].split("-")[-1]))
        except Exception:
            pass
    return f"{prefix}{max_num + 1:04d}"


# --- Pydantic Schemas ---


class LoginIn(BaseModel):
    email: str
    password: str


class FacultyIn(BaseModel):
    name_ar: str = Field(..., min_length=2)
    name_en: str = Field(..., min_length=2)


class RegulationIn(BaseModel):
    type_ar: str = Field(..., min_length=2)
    type_en: str = Field(..., min_length=2)
    article_ar: str = ""
    article_en: str = ""
    text_ar: str = ""
    text_en: str = ""
    penalty_ar: str = ""
    penalty_en: str = ""
    repeat_penalty_ar: str = ""
    repeat_penalty_en: str = ""


class CaseCreateIn(BaseModel):
    faculty_id: str
    student_name: str = Field(..., min_length=2)
    student_id: str = Field(..., min_length=2)
    academic_level: str
    subject_type: str = "student"
    civil_service_employee: int = 0
    violation_type_ar: str
    violation_type_en: str = ""
    incident_date: str
    incident_time: str = ""
    location: str = Field(..., min_length=2)
    complaint_source: str = "faculty_member"
    priority: str = "medium"
    confidentiality: str = "normal"
    complainant_name: str = ""
    witnesses: str = ""
    description: str = Field(..., min_length=5)


class CaseUpdateIn(BaseModel):
    student_name: Optional[str] = None
    student_id: Optional[str] = None
    academic_level: Optional[str] = None
    subject_type: Optional[str] = None
    civil_service_employee: Optional[int] = None
    violation_type_ar: Optional[str] = None
    violation_type_en: Optional[str] = None
    incident_date: Optional[str] = None
    incident_time: Optional[str] = None
    location: Optional[str] = None
    complaint_source: Optional[str] = None
    priority: Optional[str] = None
    confidentiality: Optional[str] = None
    complainant_name: Optional[str] = None
    witnesses: Optional[str] = None
    description: Optional[str] = None
    legal_article: Optional[str] = None
    penalty: Optional[str] = None
    committee_members: Optional[str] = None


class StageAdvanceIn(BaseModel):
    notes: str = ""
    legal_article: Optional[str] = None
    penalty: Optional[str] = None


class StageReturnIn(BaseModel):
    target_stage: int = Field(..., ge=0, le=4)
    reason: str = Field(..., min_length=3)


class DismissIn(BaseModel):
    reason: str = Field(..., min_length=3)


class SessionCreateIn(BaseModel):
    session_date: str
    session_time: str = ""
    location: str = ""
    topic: str = Field(..., min_length=2)
    notes: str = ""
    committee_members: Optional[str] = None


class SessionStatusIn(BaseModel):
    status: str


class AppealCreateIn(BaseModel):
    reasons: str = Field(..., min_length=5)
    hearing_date: str = ""
    reviewer_name: str = ""


class AppealAdvanceIn(BaseModel):
    hearing_date: Optional[str] = None
    reviewer_name: Optional[str] = None
    decision_outcome: Optional[str] = None
    result_notes: Optional[str] = None
    notified_at: Optional[str] = None


class UserCreateIn(BaseModel):
    email: str = Field(..., min_length=4)
    password: str = Field(..., min_length=6)
    full_name_ar: str = Field(..., min_length=2)
    full_name_en: str = Field(..., min_length=2)
    role: str
    faculty_id: str = "all"


class UserPatchIn(BaseModel):
    active: Optional[int] = None
    role: Optional[str] = None


class UserUpdateIn(BaseModel):
    email: str = Field(..., min_length=4)
    full_name_ar: str = Field(..., min_length=2)
    full_name_en: str = Field(..., min_length=2)
    role: str
    faculty_id: str = "all"
    password: Optional[str] = None


class RecentActivitySettingsIn(BaseModel):
    roles: list[str]


class PortalIntegrationIn(BaseModel):
    enabled: bool = False
    webhook_url: str = ""
    api_key: Optional[str] = None


class StudentNotifyIn(BaseModel):
    title_ar: str = Field(..., min_length=2)
    message_ar: str = Field(..., min_length=3)
    title_en: str = ""
    message_en: str = ""


# --- Endpoints ---


@app.get("/api/health")
def health() -> Any:
    try:
        _ensure_init()
        return {
            "ok": True,
            "database": "postgresql" if is_postgres() else "sqlite",
            "ephemeral_vercel_sqlite": bool(os.environ.get("VERCEL") and not is_postgres()),
            "server_time": utc_now_iso(),
        }
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={"ok": False, "detail": f"Database initialization error: {type(exc).__name__}: {exc}"},
        )


@app.post("/api/auth/login")
def login(body: LoginIn, request: Request, response: Response) -> dict[str, Any]:
    _ensure_init()
    email = body.email.strip().lower()
    with DB() as db:
        user = db.fetchone("SELECT * FROM users WHERE LOWER(email) = ?", (email,))
        if not user or not verify_password(body.password, user["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
        if not user["active"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled")

        token = create_session_token(int(user["id"]), user["role"], user["email"])
        append_audit(
            db,
            actor_user_id=int(user["id"]),
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="user_login",
            details=f"تسجيل دخول موثق ({user['email']})",
            ip_address=_client_ip(request),
        )

    is_https = request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https"
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=is_https,
        max_age=SESSION_TTL_SECONDS,
        path="/",
    )
    safe_user = {k: user[k] for k in ("id", "email", "full_name_ar", "full_name_en", "role", "faculty_id", "active")}
    return {"user": safe_user, "token": token}


@app.post("/api/auth/logout")
def logout(request: Request, response: Response) -> dict[str, bool]:
    token = _extract_token(request)
    payload = verify_session_token(token)
    if payload:
        with DB() as db:
            user = db.fetchone("SELECT id, full_name_ar, role, email FROM users WHERE id = ?", (int(payload["sub"]),))
            if user:
                append_audit(
                    db,
                    actor_user_id=int(user["id"]),
                    actor_name=user["full_name_ar"],
                    actor_role=user["role"],
                    action="user_logout",
                    details=f"تسجيل خروج ({user['email']})",
                    ip_address=_client_ip(request),
                )
    response.delete_cookie(SESSION_COOKIE_NAME, path="/")
    return {"ok": True}


@app.get("/api/auth/me")
def auth_me(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with DB() as db:
        faculties = db.fetchall("SELECT id, name_ar, name_en FROM faculties ORDER BY created_at")
        regulations = db.fetchall("SELECT * FROM regulations ORDER BY id")
    return {
        "user": user,
        "faculties": faculties,
        "regulations": regulations,
        "ephemeral_vercel_sqlite": bool(os.environ.get("VERCEL") and not is_postgres()),
    }


@app.get("/api/users")
def list_users(user: dict[str, Any] = Depends(get_current_user)) -> list[dict[str, Any]]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    with DB() as db:
        return db.fetchall(
            "SELECT id, email, full_name_ar, full_name_en, role, faculty_id, active, created_at FROM users ORDER BY id"
        )


@app.post("/api/users")
def create_user(body: UserCreateIn, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    if body.role not in ROLES:
        raise HTTPException(status_code=400, detail="Invalid role")
    email = body.email.strip().lower()
    with DB() as db:
        if db.fetchone("SELECT id FROM users WHERE LOWER(email) = ?", (email,)):
            raise HTTPException(status_code=409, detail="Email already exists")
        uid = db.insert(
            """
            INSERT INTO users (email, password_hash, full_name_ar, full_name_en, role, faculty_id, active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (
                email,
                hash_password(body.password),
                body.full_name_ar.strip(),
                body.full_name_en.strip(),
                body.role,
                body.faculty_id,
                utc_now_iso(),
            ),
        )
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="user_created",
            details=f"إنشاء مستخدم جديد: {email} ({body.role})",
            ip_address=_client_ip(request),
        )
        return db.fetchone(
            "SELECT id, email, full_name_ar, full_name_en, role, faculty_id, active, created_at FROM users WHERE id = ?",
            (uid,),
        )


@app.patch("/api/users/{uid}")
def patch_user(
    uid: int, body: UserPatchIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    with DB() as db:
        target = db.fetchone("SELECT * FROM users WHERE id = ?", (uid,))
        if not target:
            raise HTTPException(status_code=404, detail="User not found")
        new_active = target["active"] if body.active is None else (1 if body.active else 0)
        new_role = target["role"] if body.role is None else body.role
        if new_role not in ROLES:
            raise HTTPException(status_code=400, detail="Invalid role")
        if uid == user["id"] and new_active == 0:
            raise HTTPException(status_code=400, detail="Cannot disable your own active account")
        if target["role"] == "ad" and target["active"] == 1 and (new_active == 0 or new_role != "ad"):
            cnt = db.fetchone("SELECT COUNT(*) AS cnt FROM users WHERE role = 'ad' AND active = 1")
            if cnt and int(cnt["cnt"]) <= 1:
                raise HTTPException(status_code=400, detail="Cannot disable or demote the last active admin")
        db.execute("UPDATE users SET active = ?, role = ? WHERE id = ?", (new_active, new_role, uid))
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="user_updated",
            details=f"تحديث صلاحية/حالة المستخدم {target['email']} -> role={new_role}, active={new_active}",
            ip_address=_client_ip(request),
        )
        return db.fetchone(
            "SELECT id, email, full_name_ar, full_name_en, role, faculty_id, active, created_at FROM users WHERE id = ?",
            (uid,),
        )


@app.put("/api/users/{uid}")
def update_user(
    uid: int, body: UserUpdateIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    if body.role not in ROLES:
        raise HTTPException(status_code=400, detail="Invalid role")
    email = body.email.strip().lower()
    with DB() as db:
        target = db.fetchone("SELECT * FROM users WHERE id = ?", (uid,))
        if not target:
            raise HTTPException(status_code=404, detail="User not found")
        dup = db.fetchone("SELECT id FROM users WHERE LOWER(email) = ? AND id != ?", (email, uid))
        if dup:
            raise HTTPException(status_code=409, detail="Email already in use")
        if target["role"] == "ad" and target["active"] == 1 and body.role != "ad":
            cnt = db.fetchone("SELECT COUNT(*) AS cnt FROM users WHERE role = 'ad' AND active = 1")
            if cnt and int(cnt["cnt"]) <= 1:
                raise HTTPException(status_code=400, detail="Cannot demote the last active admin")
        if body.password is not None and body.password != "" and len(body.password) < 6:
            raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
        new_hash = hash_password(body.password) if (body.password and len(body.password) >= 6) else target["password_hash"]
        db.execute(
            """
            UPDATE users
            SET email = ?, full_name_ar = ?, full_name_en = ?, role = ?, faculty_id = ?, password_hash = ?
            WHERE id = ?
            """,
            (
                email,
                body.full_name_ar.strip(),
                body.full_name_en.strip(),
                body.role,
                body.faculty_id,
                new_hash,
                uid,
            ),
        )
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="user_edited",
            details=f"تعديل بيانات الحساب: {email} ({body.role})",
            ip_address=_client_ip(request),
        )
        return db.fetchone(
            "SELECT id, email, full_name_ar, full_name_en, role, faculty_id, active, created_at FROM users WHERE id = ?",
            (uid,),
        )


@app.delete("/api/users/{uid}")
def delete_user(uid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, bool]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    if uid == user["id"]:
        raise HTTPException(status_code=400, detail="Cannot delete your own active account")
    with DB() as db:
        target = db.fetchone("SELECT * FROM users WHERE id = ?", (uid,))
        if not target:
            raise HTTPException(status_code=404, detail="User not found")
        if target["role"] == "ad" and target["active"] == 1:
            cnt = db.fetchone("SELECT COUNT(*) AS cnt FROM users WHERE role = 'ad' AND active = 1")
            if cnt and int(cnt["cnt"]) <= 1:
                raise HTTPException(status_code=400, detail="Cannot delete the last active admin")
        db.execute("DELETE FROM users WHERE id = ?", (uid,))
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="user_deleted",
            details=f"حذف حساب المستخدم: {target['email']}",
            ip_address=_client_ip(request),
        )
    return {"ok": True}


def _create_student_notification(
    db: DB,
    *,
    case_id: int,
    student_id: str,
    complaint_number: str,
    event_type: str,
    title_ar: str,
    title_en: str,
    message_ar: str,
    message_en: str,
) -> dict[str, Any]:
    """Save student notification and optionally push signed webhook to main university portal."""
    now = utc_now_iso()
    cfg = get_json_setting(db, "portal_integration", {"enabled": False, "webhook_url": "", "api_key": ""})
    wh_status = "queued"

    nid = db.insert(
        """
        INSERT INTO student_notifications (
            case_id, student_id, complaint_number, event_type,
            title_ar, title_en, message_ar, message_en, webhook_status, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (case_id, student_id, complaint_number, event_type, title_ar, title_en, message_ar, message_en, wh_status, now),
    )

    if cfg.get("enabled") and (cfg.get("webhook_url") or "").strip():
        body_bytes = json.dumps(
            {
                "notification_id": nid,
                "student_id": student_id,
                "complaint_number": complaint_number,
                "event_type": event_type,
                "title_ar": title_ar,
                "title_en": title_en,
                "message_ar": message_ar,
                "message_en": message_en,
                "created_at": now,
            },
            ensure_ascii=False,
        ).encode("utf-8")
        secret = (cfg.get("api_key") or "").encode("utf-8")
        sig = hmac.new(secret, body_bytes, hashlib.sha256).hexdigest() if secret else ""
        try:
            req = urllib.request.Request(
                cfg["webhook_url"].strip(),
                data=body_bytes,
                headers={
                    "Content-Type": "application/json; charset=utf-8",
                    "X-Portal-Api-Key": cfg.get("api_key") or "",
                    "X-NVU-Signature": sig,
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                wh_status = f"sent:{resp.status}"
        except Exception as exc:
            wh_status = f"failed:{type(exc).__name__}"
        db.execute("UPDATE student_notifications SET webhook_status = ? WHERE id = ?", (wh_status, nid))

    return db.fetchone("SELECT * FROM student_notifications WHERE id = ?", (nid,))


@app.get("/api/settings/recent-activities")
def get_recent_activity_settings(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    with DB() as db:
        roles = get_json_setting(db, "recent_activities_roles", ["ad"])
    return {"roles": roles}


@app.put("/api/settings/recent-activities")
def update_recent_activity_settings(
    body: RecentActivitySettingsIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    cleaned = [r for r in dict.fromkeys(body.roles) if r in ROLES]
    with DB() as db:
        set_json_setting(db, "recent_activities_roles", cleaned)
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="settings_updated",
            details=f"تحديث صلاحية ظهور آخر الأنشطة: {', '.join(cleaned) or 'لا أحد'}",
            ip_address=_client_ip(request),
        )
    return {"roles": cleaned}


@app.get("/api/settings/case-edit")
def get_case_edit_settings(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    with DB() as db:
        roles = get_json_setting(db, "case_edit_roles", ["sa", "vd", "ad"])
    return {"roles": roles}


@app.put("/api/settings/case-edit")
def update_case_edit_settings(
    body: RecentActivitySettingsIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    cleaned = [r for r in dict.fromkeys(body.roles) if r in ROLES]
    if "ad" not in cleaned:
        cleaned.append("ad")
    with DB() as db:
        set_json_setting(db, "case_edit_roles", cleaned)
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="settings_updated",
            details=f"تحديث صلاحية تعديل الشكاوى: {', '.join(cleaned)}",
            ip_address=_client_ip(request),
        )
    return {"roles": cleaned}


@app.get("/api/settings/portal-integration")
def get_portal_integration(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    with DB() as db:
        return get_json_setting(db, "portal_integration", {"enabled": False, "webhook_url": "", "api_key": ""})


@app.put("/api/settings/portal-integration")
def update_portal_integration(
    body: PortalIntegrationIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    with DB() as db:
        cur = get_json_setting(db, "portal_integration", {"enabled": False, "webhook_url": "", "api_key": ""})
        new_cfg = {
            "enabled": bool(body.enabled),
            "webhook_url": body.webhook_url.strip(),
            "api_key": (body.api_key or cur.get("api_key") or "").strip(),
        }
        set_json_setting(db, "portal_integration", new_cfg)
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="portal_integration_updated",
            details=f"تحديث إعدادات ربط إشعارات المنصة الرئيسية (enabled={new_cfg['enabled']})",
            ip_address=_client_ip(request),
        )
        return new_cfg


@app.post("/api/cases/{case_id}/notify")
def send_manual_student_notification(
    case_id: int, body: StudentNotifyIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] not in ("sa", "vd", "cm", "dn", "ad"):
        raise HTTPException(status_code=403, detail="Not authorized")
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        notif = _create_student_notification(
            db,
            case_id=case_id,
            student_id=c["student_id"],
            complaint_number=c["complaint_number"],
            event_type="manual_notice",
            title_ar=body.title_ar.strip(),
            title_en=(body.title_en or body.title_ar).strip(),
            message_ar=body.message_ar.strip(),
            message_en=(body.message_en or body.message_ar).strip(),
        )
        append_audit(
            db,
            case_id=case_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="student_notified",
            details=f"إرسال إشعار للطالب ({c['student_id']}) للمنصة الرئيسية: {body.title_ar.strip()}",
            ip_address=_client_ip(request),
        )
        return notif


@app.get("/api/integrations/student-notifications")
def pull_student_notifications(
    student_id: str = Query(..., min_length=2),
    request: Request = None,
) -> dict[str, Any]:
    """Secure integration endpoint for the Main University Platform to fetch student notifications by student_id."""
    _ensure_init()
    api_key = (request.headers.get("x-portal-api-key") if request else "") or ""
    token = _extract_token(request) if request else None
    payload = verify_session_token(token)

    with DB() as db:
        cfg = get_json_setting(db, "portal_integration", {"api_key": ""})
        valid_key = bool(cfg.get("api_key") and api_key and hmac.compare_digest(api_key, cfg["api_key"]))
        if not valid_key and not payload:
            raise HTTPException(status_code=401, detail="Valid X-Portal-Api-Key or authenticated session required")
        items = db.fetchall(
            """
            SELECT id, complaint_number, event_type, title_ar, title_en, message_ar, message_en, webhook_status, created_at
            FROM student_notifications
            WHERE student_id = ?
            ORDER BY id DESC LIMIT 50
            """,
            (student_id.strip(),),
        )
    return {"student_id": student_id.strip(), "notifications": items}


@app.get("/api/faculties")
def get_faculties(user: dict[str, Any] = Depends(get_current_user)) -> list[dict[str, Any]]:
    with DB() as db:
        return db.fetchall("SELECT id, name_ar, name_en FROM faculties ORDER BY created_at")


@app.post("/api/faculties")
def add_faculty(body: FacultyIn, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    fid = "f" + datetime.utcnow().strftime("%H%M%S%f")[:10]
    with DB() as db:
        db.execute(
            "INSERT INTO faculties (id, name_ar, name_en, created_at) VALUES (?, ?, ?, ?)",
            (fid, body.name_ar.strip(), body.name_en.strip(), utc_now_iso()),
        )
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="faculty_created",
            details=f"إضافة كلية: {body.name_ar.strip()}",
            ip_address=_client_ip(request),
        )
        return {"id": fid, "name_ar": body.name_ar.strip(), "name_en": body.name_en.strip()}


@app.put("/api/faculties/{fid}")
def update_faculty(
    fid: str, body: FacultyIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    with DB() as db:
        if not db.fetchone("SELECT id FROM faculties WHERE id = ?", (fid,)):
            raise HTTPException(status_code=404, detail="Faculty not found")
        db.execute(
            "UPDATE faculties SET name_ar = ?, name_en = ? WHERE id = ?",
            (body.name_ar.strip(), body.name_en.strip(), fid),
        )
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="faculty_updated",
            details=f"تعديل كلية ({fid}): {body.name_ar.strip()}",
            ip_address=_client_ip(request),
        )
        return {"id": fid, "name_ar": body.name_ar.strip(), "name_en": body.name_en.strip()}


@app.delete("/api/faculties/{fid}")
def delete_faculty(fid: str, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, bool]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Admin access required")
    with DB() as db:
        fac = db.fetchone("SELECT * FROM faculties WHERE id = ?", (fid,))
        if not fac:
            raise HTTPException(status_code=404, detail="Faculty not found")
        cnt = db.fetchone("SELECT COUNT(*) AS cnt FROM cases WHERE faculty_id = ?", (fid,))
        if cnt and int(cnt["cnt"]) > 0:
            raise HTTPException(status_code=409, detail="Cannot delete faculty with existing cases")
        db.execute("DELETE FROM faculties WHERE id = ?", (fid,))
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="faculty_deleted",
            details=f"حذف كلية: {fac['name_ar']}",
            ip_address=_client_ip(request),
        )
    return {"ok": True}


@app.get("/api/regulations")
def get_regulations(user: dict[str, Any] = Depends(get_current_user)) -> list[dict[str, Any]]:
    with DB() as db:
        return db.fetchall("SELECT * FROM regulations ORDER BY id")


@app.get("/api/bylaws/sources")
def list_bylaw_sources(user: dict[str, Any] = Depends(get_current_user)) -> list[dict[str, Any]]:
    return [
        {
            "id": sid,
            "name_ar": meta["name_ar"],
            "name_en": meta["name_en"],
            "audience": sorted(meta["audience"]),
            "level": meta["level"],
            "note": meta.get("note", ""),
        }
        for sid, meta in LEGAL_SOURCES.items()
    ]


@app.get("/api/bylaws")
def list_bylaws(user: dict[str, Any] = Depends(get_current_user)) -> list[dict[str, Any]]:
    with DB() as db:
        return db.fetchall("SELECT * FROM bylaw_documents ORDER BY id DESC")


@app.post("/api/bylaws/upload")
async def upload_bylaw_document(request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    if user["role"] not in ("ad", "vd", "dn"):
        raise HTTPException(status_code=403, detail="Only Vice Dean, Dean, or Admin can upload official bylaws")
    raw_bytes = await request.body()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(raw_bytes) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 4 MB limit")

    filename = Path(unquote(request.headers.get("x-filename", "bylaw.txt")).strip() or "bylaw.txt").name
    title = unquote(request.headers.get("x-title", "")).strip() or filename
    source_id = (request.headers.get("x-source-id", "uni_bylaw") or "uni_bylaw").strip()
    if source_id not in LEGAL_SOURCES:
        raise HTTPException(status_code=400, detail="Invalid legal source_id")
    mime_type = request.headers.get("content-type", "text/plain").split(";")[0].strip()

    chunks = ingest_legal_document(raw_bytes, filename, mime_type, source_id, title)
    if not chunks:
        raise HTTPException(status_code=400, detail="Could not extract readable text from the bylaw file")

    now = utc_now_iso()
    with DB() as db:
        doc_id = db.insert(
            """
            INSERT INTO bylaw_documents (source_id, title, filename, mime_type, file_size, chunk_count, uploaded_by_name, uploaded_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (source_id, title, filename, mime_type, len(raw_bytes), len(chunks), user["full_name_ar"], now),
        )
        for i, ch in enumerate(chunks):
            db.execute(
                """
                INSERT INTO bylaw_chunks (doc_id, source_id, chunk_index, article_ref, content)
                VALUES (?, ?, ?, ?, ?)
                """,
                (doc_id, source_id, i, ch["article_ref"], ch["content"]),
            )
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="bylaw_uploaded",
            details=f"رفع وفهرسة مصدر قانوني ({LEGAL_SOURCES[source_id]['name_ar']} — {filename}) — {len(chunks)} فقرة",
            ip_address=_client_ip(request),
        )
        return db.fetchone("SELECT * FROM bylaw_documents WHERE id = ?", (doc_id,))


@app.delete("/api/bylaws/{doc_id}")
def delete_bylaw_document(doc_id: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, bool]:
    if user["role"] not in ("ad", "vd", "dn"):
        raise HTTPException(status_code=403, detail="Not authorized")
    with DB() as db:
        doc = db.fetchone("SELECT * FROM bylaw_documents WHERE id = ?", (doc_id,))
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        db.execute("DELETE FROM bylaw_chunks WHERE doc_id = ?", (doc_id,))
        db.execute("DELETE FROM bylaw_documents WHERE id = ?", (doc_id,))
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="bylaw_deleted",
            details=f"حذف ملف اللائحة: {doc['filename']}",
            ip_address=_client_ip(request),
        )
    return {"ok": True}


@app.post("/api/cases/{case_id}/ai-predict")
def ai_predict_case_penalty(
    case_id: int, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        if not can_view_confidential(user["role"], c["confidentiality"]):
            raise HTTPException(status_code=403, detail="Insufficient clearance")
        prior_row = db.fetchone(
            "SELECT COUNT(*) AS cnt FROM cases WHERE student_id = ? AND id != ? AND is_dismissed = 0",
            (c["student_id"], case_id),
        )
        prior_count = int(prior_row["cnt"]) if prior_row else 0
        bylaw_chunks = db.fetchall(
            """
            SELECT bc.id, bc.doc_id, COALESCE(bc.source_id, bd.source_id, 'uni_bylaw') AS source_id,
                   bc.chunk_index, bc.article_ref, bc.content, bd.title AS doc_title
            FROM bylaw_chunks bc
            JOIN bylaw_documents bd ON bd.id = bc.doc_id
            """
        )
        regulations = db.fetchall("SELECT * FROM regulations ORDER BY id")
        pred = predict_penalty_with_rag(
            case=c,
            prior_count=prior_count,
            bylaw_chunks=bylaw_chunks,
            regulations=regulations,
        )
        append_audit(
            db,
            case_id=case_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="ai_penalty_predicted",
            details=f"التوصية القانونية ({pred['engine']}): {pred.get('decision_ar', '')} — {pred.get('penalty_ar') or pred.get('article_ar', '')}",
            ip_address=_client_ip(request),
        )
        return pred


@app.post("/api/regulations")
def create_regulation(
    body: RegulationIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] not in ("ad", "vd", "dn"):
        raise HTTPException(status_code=403, detail="Not authorized")
    with DB() as db:
        rid = db.insert(
            """
            INSERT INTO regulations (
                type_ar, type_en, article_ar, article_en, text_ar, text_en,
                penalty_ar, penalty_en, repeat_penalty_ar, repeat_penalty_en
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                body.type_ar.strip(),
                body.type_en.strip(),
                body.article_ar.strip(),
                body.article_en.strip(),
                body.text_ar.strip(),
                body.text_en.strip(),
                body.penalty_ar.strip(),
                body.penalty_en.strip(),
                body.repeat_penalty_ar.strip(),
                body.repeat_penalty_en.strip(),
            ),
        )
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="regulation_created",
            details=f"إضافة مادة لائحة: {body.type_ar.strip()}",
            ip_address=_client_ip(request),
        )
        return db.fetchone("SELECT * FROM regulations WHERE id = ?", (rid,))


@app.put("/api/regulations/{rid}")
def update_regulation(
    rid: int, body: RegulationIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] not in ("ad", "vd", "dn"):
        raise HTTPException(status_code=403, detail="Not authorized")
    with DB() as db:
        if not db.fetchone("SELECT id FROM regulations WHERE id = ?", (rid,)):
            raise HTTPException(status_code=404, detail="Regulation not found")
        db.execute(
            """
            UPDATE regulations SET
                type_ar = ?, type_en = ?, article_ar = ?, article_en = ?,
                text_ar = ?, text_en = ?, penalty_ar = ?, penalty_en = ?,
                repeat_penalty_ar = ?, repeat_penalty_en = ?
            WHERE id = ?
            """,
            (
                body.type_ar.strip(),
                body.type_en.strip(),
                body.article_ar.strip(),
                body.article_en.strip(),
                body.text_ar.strip(),
                body.text_en.strip(),
                body.penalty_ar.strip(),
                body.penalty_en.strip(),
                body.repeat_penalty_ar.strip(),
                body.repeat_penalty_en.strip(),
                rid,
            ),
        )
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="regulation_updated",
            details=f"تعديل مادة لائحة #{rid}: {body.type_ar.strip()}",
            ip_address=_client_ip(request),
        )
        return db.fetchone("SELECT * FROM regulations WHERE id = ?", (rid,))


@app.delete("/api/regulations/{rid}")
def delete_regulation(rid: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, bool]:
    if user["role"] not in ("ad", "vd", "dn"):
        raise HTTPException(status_code=403, detail="Not authorized")
    with DB() as db:
        r = db.fetchone("SELECT * FROM regulations WHERE id = ?", (rid,))
        if not r:
            raise HTTPException(status_code=404, detail="Regulation not found")
        db.execute("DELETE FROM regulations WHERE id = ?", (rid,))
        append_audit(
            db,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="regulation_deleted",
            details=f"حذف مادة لائحة: {r['type_ar']}",
            ip_address=_client_ip(request),
        )
    return {"ok": True}


@app.get("/api/dashboard")
def dashboard(
    faculty_id: str = Query("all"),
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    today = today_iso()
    with DB() as db:
        if faculty_id and faculty_id != "all":
            cases = db.fetchall("SELECT * FROM cases WHERE faculty_id = ? ORDER BY id DESC", (faculty_id,))
        else:
            cases = db.fetchall("SELECT * FROM cases ORDER BY id DESC")

        repeat_map = _repeat_counts(db)
        visible_cases = [c for c in cases if can_view_confidential(user["role"], c["confidentiality"])]
        enriched = [_enrich_case_summary(c, repeat_map) for c in visible_cases]

        today_cases = [
            c for c in enriched if c["incident_date"] == today or (c["created_at"] or "").startswith(today)
        ]
        pending_cases = [c for c in enriched if c["classification"] == "pending"]

        pending_actions = []
        for c in pending_cases:
            st = int(c["current_stage"])
            can_act = can_sign_stage(user["role"], st)
            item = dict(c)
            item["can_act"] = can_act
            item["required_role"] = STAGE_AUTHORIZED_ROLE.get(st, "sa")
            pending_actions.append(item)
        # Prioritize cases needing the current user's action
        pending_actions.sort(key=lambda x: (0 if x["can_act"] else 1, 0 if x["overdue"] else 1, -x["id"]))

        my_pending_count = sum(1 for x in pending_actions if x["can_act"])

        allowed_recent_roles = get_json_setting(db, "recent_activities_roles", ["ad"])
        can_view_recent = user["role"] in allowed_recent_roles

        if faculty_id and faculty_id != "all":
            upcoming_sessions = db.fetchall(
                """
                SELECT s.*, c.complaint_number, c.student_name, c.student_id, c.violation_type_ar, c.violation_type_en, c.committee_members
                FROM sessions s
                JOIN cases c ON c.id = s.case_id
                WHERE c.faculty_id = ? AND s.session_date >= ? AND s.status = 'scheduled'
                ORDER BY s.session_date ASC, s.session_time ASC
                LIMIT 10
                """,
                (faculty_id, today),
            )
            recent_activities = (
                db.fetchall(
                    """
                    SELECT a.*, c.complaint_number
                    FROM audit_logs a
                    LEFT JOIN cases c ON c.id = a.case_id
                    WHERE a.case_id IS NULL OR c.faculty_id = ?
                    ORDER BY a.id DESC LIMIT 12
                    """,
                    (faculty_id,),
                )
                if can_view_recent
                else []
            )
            active_appeals = db.fetchone(
                """
                SELECT COUNT(*) AS cnt FROM appeals ap
                JOIN cases c ON c.id = ap.case_id
                WHERE c.faculty_id = ? AND ap.status != 'closed'
                """,
                (faculty_id,),
            )
        else:
            upcoming_sessions = db.fetchall(
                """
                SELECT s.*, c.complaint_number, c.student_name, c.student_id, c.violation_type_ar, c.violation_type_en, c.committee_members
                FROM sessions s
                JOIN cases c ON c.id = s.case_id
                WHERE s.session_date >= ? AND s.status = 'scheduled'
                ORDER BY s.session_date ASC, s.session_time ASC
                LIMIT 10
                """,
                (today,),
            )
            recent_activities = (
                db.fetchall(
                    """
                    SELECT a.*, c.complaint_number
                    FROM audit_logs a
                    LEFT JOIN cases c ON c.id = a.case_id
                    ORDER BY a.id DESC LIMIT 12
                    """
                )
                if can_view_recent
                else []
            )
            active_appeals = db.fetchone("SELECT COUNT(*) AS cnt FROM appeals WHERE status != 'closed'")

        # Case distribution by violation type
        dist_map: dict[str, dict[str, Any]] = {}
        for c in enriched:
            k = c["violation_type_ar"]
            if k not in dist_map:
                dist_map[k] = {"type_ar": c["violation_type_ar"], "type_en": c["violation_type_en"], "count": 0}
            dist_map[k]["count"] += 1
        distribution = sorted(dist_map.values(), key=lambda x: -x["count"])

        # Repeat offender alerts
        stu_map: dict[str, dict[str, Any]] = {}
        for c in enriched:
            if c["is_dismissed"]:
                continue
            sid = c["student_id"]
            if sid not in stu_map:
                stu_map[sid] = {"student_id": sid, "student_name": c["student_name"], "count": 0}
            stu_map[sid]["count"] += 1
        repeat_alerts = [v for v in stu_map.values() if v["count"] >= REPEAT_THRESHOLD]

        stats = {
            "total": len(enriched),
            "today_cases": len(today_cases),
            "pending": len(pending_cases),
            "my_pending": my_pending_count,
            "upcoming_sessions": len(upcoming_sessions),
            "awaiting_dean": sum(1 for c in pending_cases if int(c["current_stage"]) == 4),
            "overdue": sum(1 for c in pending_cases if c["overdue"]),
            "confirmed": sum(1 for c in enriched if c["classification"] == "confirmed"),
            "dismissed": sum(1 for c in enriched if c["classification"] == "dismissed"),
            "active_appeals": int(active_appeals["cnt"]) if active_appeals else 0,
        }

    return {
        "stats": stats,
        "today_cases": today_cases[:8],
        "pending_actions": pending_actions[:10],
        "upcoming_sessions": upcoming_sessions,
        "can_view_recent_activities": can_view_recent,
        "recent_activities": recent_activities,
        "distribution": distribution,
        "repeat_alerts": repeat_alerts,
    }


@app.get("/api/cases")
def list_cases(
    faculty_id: str = Query("all"),
    q: str = Query(""),
    classification: str = Query(""),
    priority: str = Query(""),
    user: dict[str, Any] = Depends(get_current_user),
) -> list[dict[str, Any]]:
    with DB() as db:
        if faculty_id and faculty_id != "all":
            rows = db.fetchall("SELECT * FROM cases WHERE faculty_id = ? ORDER BY id DESC", (faculty_id,))
        else:
            rows = db.fetchall("SELECT * FROM cases ORDER BY id DESC")
        repeat_map = _repeat_counts(db)

    q_low = q.strip().lower()
    out = []
    for c in rows:
        if not can_view_confidential(user["role"], c["confidentiality"]):
            continue
        ec = _enrich_case_summary(c, repeat_map)
        if classification and ec["classification"] != classification:
            continue
        if priority and ec["priority"] != priority:
            continue
        if q_low:
            hay = " ".join(
                [
                    ec["complaint_number"],
                    ec["student_name"],
                    ec["student_id"],
                    ec["violation_type_ar"],
                    ec["violation_type_en"],
                    ec["location"],
                ]
            ).lower()
            if q_low not in hay:
                continue
        out.append(ec)
    return out


@app.post("/api/cases")
def create_case(body: CaseCreateIn, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    if user["role"] not in ("sa", "vd", "dn", "ad"):
        raise HTTPException(status_code=403, detail="Your role cannot register new complaints")
    now = utc_now_iso()
    today = today_iso()
    with DB() as db:
        reg = db.fetchone(
            "SELECT * FROM regulations WHERE type_ar = ? OR type_en = ?",
            (body.violation_type_ar, body.violation_type_ar),
        )
        v_ar = reg["type_ar"] if reg else body.violation_type_ar.strip()
        v_en = (reg["type_en"] if reg else body.violation_type_en.strip()) or v_ar
        art = reg["article_ar"] if reg else ""
        comp_num = _next_complaint_number(db)

        subj = body.subject_type if body.subject_type in ("student", "employee", "faculty", "other") else "student"
        cs_emp = 1 if (body.civil_service_employee and subj in ("employee", "other")) else 0
        cid = db.insert(
            """
            INSERT INTO cases (
                complaint_number, faculty_id, student_name, student_id, academic_level,
                subject_type, civil_service_employee,
                violation_type_ar, violation_type_en, incident_date, incident_time, location,
                complaint_source, priority, confidentiality, complainant_name, witnesses,
                description, legal_article, penalty, committee_members, current_stage,
                stage_started_at, is_closed, is_dismissed, created_by_id, created_by_name,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '', '', 0, ?, 0, 0, ?, ?, ?, ?)
            """,
            (
                comp_num,
                body.faculty_id,
                body.student_name.strip(),
                body.student_id.strip(),
                body.academic_level.strip(),
                subj,
                cs_emp,
                v_ar,
                v_en,
                body.incident_date,
                body.incident_time.strip(),
                body.location.strip(),
                body.complaint_source,
                body.priority,
                body.confidentiality,
                body.complainant_name.strip(),
                body.witnesses.strip(),
                body.description.strip(),
                art,
                today,
                user["id"],
                user["full_name_ar"],
                now,
                now,
            ),
        )

        # Initialize all 6 stages with explicit statuses
        for idx in range(6):
            r_code = STAGE_AUTHORIZED_ROLE[idx]
            st_status = "in_progress" if idx == 0 else "pending"
            started = today if idx == 0 else ""
            resp_id = user["id"] if idx == 0 else None
            resp_name = user["full_name_ar"] if idx == 0 else ""
            db.execute(
                """
                INSERT INTO case_stages (
                    case_id, stage_index, status, started_at, completed_at,
                    assigned_role, responsible_user_id, responsible_user_name,
                    notes, signature_code, signed_at
                ) VALUES (?, ?, ?, ?, '', ?, ?, ?, '', '', '')
                """,
                (cid, idx, st_status, started, r_code, resp_id, resp_name),
            )

        append_audit(
            db,
            case_id=cid,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="case_created",
            details=f"قيد شكوى جديدة {comp_num} ضد الطالب {body.student_name.strip()} ({body.student_id.strip()})",
            ip_address=_client_ip(request),
        )
        created = db.fetchone("SELECT * FROM cases WHERE id = ?", (cid,))
        return _enrich_case_summary(created, _repeat_counts(db))


@app.get("/api/cases/{case_id}")
def get_case_detail(case_id: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        if not can_view_confidential(user["role"], c["confidentiality"]):
            raise HTTPException(status_code=403, detail="Insufficient clearance for confidential file")

        stages = db.fetchall("SELECT * FROM case_stages WHERE case_id = ? ORDER BY stage_index", (case_id,))
        sessions = db.fetchall("SELECT * FROM sessions WHERE case_id = ? ORDER BY session_date ASC, id ASC", (case_id,))
        files = db.fetchall(
            """
            SELECT id, case_id, appeal_id, stage_index, category, filename, mime_type,
                   file_size, sha256, uploaded_by_id, uploaded_by_name, uploaded_at
            FROM case_files WHERE case_id = ? ORDER BY id DESC
            """,
            (case_id,),
        )
        appeals = db.fetchall("SELECT * FROM appeals WHERE case_id = ? ORDER BY id DESC", (case_id,))
        for ap in appeals:
            ap["files"] = [f for f in files if f.get("appeal_id") == ap["id"]]

        # Prior cases for the same student (separated cleanly)
        others = db.fetchall(
            "SELECT * FROM cases WHERE student_id = ? AND id != ? ORDER BY incident_date DESC, id DESC",
            (c["student_id"], case_id),
        )
        repeat_map = _repeat_counts(db)
        prior_confirmed = [_enrich_case_summary(x, repeat_map) for x in others if _case_classification(x) == "confirmed"]
        prior_pending = [_enrich_case_summary(x, repeat_map) for x in others if _case_classification(x) == "pending"]
        prior_dismissed = [_enrich_case_summary(x, repeat_map) for x in others if _case_classification(x) == "dismissed"]

        # Regulation suggestion
        reg = db.fetchone("SELECT * FROM regulations WHERE type_ar = ?", (c["violation_type_ar"],))
        is_repeat = any(x["violation_type_ar"] == c["violation_type_ar"] for x in prior_confirmed + prior_pending)

        # Throttled audit log on view (once per actor per day)
        today = today_iso()
        viewed_today = db.fetchone(
            """
            SELECT id FROM audit_logs
            WHERE case_id = ? AND actor_user_id = ? AND action = 'case_viewed' AND created_at LIKE ?
            """,
            (case_id, user["id"], today + "%"),
        )
        if not viewed_today:
            append_audit(
                db,
                case_id=case_id,
                actor_user_id=user["id"],
                actor_name=user["full_name_ar"],
                actor_role=user["role"],
                action="case_viewed",
                details=f"اطّلاع على الملف {c['complaint_number']}",
                ip_address=_client_ip(request),
            )

        logs = db.fetchall("SELECT * FROM audit_logs WHERE case_id = ? ORDER BY id DESC", (case_id,))

        faculty = db.fetchone("SELECT * FROM faculties WHERE id = ?", (c["faculty_id"],))

        enriched = _enrich_case_summary(c, repeat_map)
        allowed_edit = get_json_setting(db, "case_edit_roles", ["sa", "vd", "ad"])
        can_edit_flag = user["role"] == "ad" or (user["role"] in allowed_edit and not c["is_closed"])
        return {
            "case": enriched,
            "can_edit": can_edit_flag,
            "faculty": faculty,
            "stages": stages,
            "sessions": sessions,
            "files": files,
            "appeals": appeals,
            "prior": {
                "confirmed": prior_confirmed,
                "pending": prior_pending,
                "dismissed": prior_dismissed,
            },
            "suggestion": {
                "is_repeat": is_repeat,
                "article_ar": reg["article_ar"] if reg else "",
                "article_en": reg["article_en"] if reg else "",
                "penalty_ar": (reg["repeat_penalty_ar"] if is_repeat else reg["penalty_ar"]) if reg else "",
                "penalty_en": (reg["repeat_penalty_en"] if is_repeat else reg["penalty_en"]) if reg else "",
            },
            "audit_logs": logs,
        }


@app.put("/api/cases/{case_id}")
def update_case(
    case_id: int, body: CaseUpdateIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        allowed_edit = get_json_setting(db, "case_edit_roles", ["sa", "vd", "ad"])
        is_admin = user["role"] == "ad"
        if c["is_closed"] and not is_admin:
            raise HTTPException(status_code=400, detail="Confirmed closed cases can only be edited by Admin")
        if c["is_dismissed"] and not is_admin and user["role"] not in allowed_edit:
            raise HTTPException(status_code=403, detail="Not authorized to edit saved/dismissed cases")

        # Core complaint fields editable by Admin-configured roles; legal_article/penalty/committee editable by authorized roles
        core_fields = {
            "student_name",
            "student_id",
            "academic_level",
            "subject_type",
            "civil_service_employee",
            "violation_type_ar",
            "violation_type_en",
            "incident_date",
            "incident_time",
            "location",
            "complaint_source",
            "priority",
            "confidentiality",
            "complainant_name",
            "witnesses",
            "description",
        }
        provided = body.model_dump(exclude_none=True)
        if any(k in core_fields for k in provided) and not is_admin and user["role"] not in allowed_edit:
            raise HTTPException(status_code=403, detail="Not authorized to edit case fields")

        if not provided:
            return _enrich_case_summary(c, _repeat_counts(db))

        # Sync English violation type if only Arabic was changed
        if "violation_type_ar" in provided and "violation_type_en" not in provided:
            reg = db.fetchone("SELECT type_en FROM regulations WHERE type_ar = ?", (provided["violation_type_ar"],))
            if reg:
                provided["violation_type_en"] = reg["type_en"]
            else:
                provided["violation_type_en"] = provided["violation_type_ar"]

        provided["updated_at"] = utc_now_iso()
        cols = ", ".join(f"{k} = ?" for k in provided.keys())
        vals = list(provided.values()) + [case_id]
        db.execute(f"UPDATE cases SET {cols} WHERE id = ?", tuple(vals))

        append_audit(
            db,
            case_id=case_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="case_updated",
            details=f"تحديث بيانات الملف {c['complaint_number']}: {', '.join(k for k in provided if k != 'updated_at')}",
            ip_address=_client_ip(request),
        )
        updated = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        return _enrich_case_summary(updated, _repeat_counts(db))


@app.delete("/api/cases/{case_id}")
def delete_case(case_id: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, bool]:
    if user["role"] != "ad":
        raise HTTPException(status_code=403, detail="Only System Admin can delete cases")
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        db.execute("DELETE FROM case_stages WHERE case_id = ?", (case_id,))
        db.execute("DELETE FROM sessions WHERE case_id = ?", (case_id,))
        db.execute("DELETE FROM case_files WHERE case_id = ?", (case_id,))
        db.execute("DELETE FROM appeals WHERE case_id = ?", (case_id,))
        db.execute("DELETE FROM student_notifications WHERE case_id = ?", (case_id,))
        db.execute("DELETE FROM cases WHERE id = ?", (case_id,))
        append_audit(
            db,
            case_id=None,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="case_deleted",
            details=f"حذف الشكوى {c['complaint_number']} ({c['student_name']}) نهائياً بواسطة مدير النظام",
            ip_address=_client_ip(request),
        )
    return {"ok": True}


@app.post("/api/cases/{case_id}/stages/advance")
def advance_stage(
    case_id: int, body: StageAdvanceIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        if c["is_closed"] or c["is_dismissed"] or int(c["current_stage"]) >= 6:
            raise HTTPException(status_code=400, detail="Case is already closed or dismissed")

        st = int(c["current_stage"])
        if not can_sign_stage(user["role"], st):
            raise HTTPException(status_code=403, detail="Your role is not authorized to sign this stage")

        # Update optional article/penalty if supplied
        new_art = body.legal_article if body.legal_article is not None else c["legal_article"]
        new_pen = body.penalty if body.penalty is not None else c["penalty"]
        if st == 4 and not (new_pen or "").strip():
            raise HTTPException(status_code=400, detail="Penalty must be specified before Dean decision approval")

        now = utc_now_iso()
        today = today_iso()
        sig_code = generate_signature_code(case_id, st, int(user["id"]), now)

        db.execute(
            """
            UPDATE case_stages
            SET status = 'completed',
                completed_at = ?,
                responsible_user_id = ?,
                responsible_user_name = ?,
                notes = ?,
                signature_code = ?,
                signed_at = ?
            WHERE case_id = ? AND stage_index = ?
            """,
            (today, user["id"], user["full_name_ar"], body.notes.strip(), sig_code, now, case_id, st),
        )

        next_st = st + 1
        is_closed = 1 if next_st >= 6 else 0
        closed_at = today if is_closed else ""

        if next_st < 6:
            db.execute(
                """
                UPDATE case_stages
                SET status = 'in_progress', started_at = ?, completed_at = ''
                WHERE case_id = ? AND stage_index = ?
                """,
                (today, case_id, next_st),
            )

        db.execute(
            """
            UPDATE cases
            SET current_stage = ?, stage_started_at = ?, is_closed = ?, closed_at = ?,
                legal_article = ?, penalty = ?, updated_at = ?
            WHERE id = ?
            """,
            (next_st, today, is_closed, closed_at, new_art, new_pen, now, case_id),
        )

        append_audit(
            db,
            case_id=case_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="stage_signed",
            details=f"اعتماد المرحلة #{st + 1} بتوقيع رقمي {sig_code}" + (f" — {body.notes.strip()}" if body.notes.strip() else ""),
            ip_address=_client_ip(request),
        )
        if is_closed:
            append_audit(
                db,
                case_id=case_id,
                actor_user_id=user["id"],
                actor_name=user["full_name_ar"],
                actor_role=user["role"],
                action="case_closed",
                details=f"إغلاق الملف {c['complaint_number']} وتثبيت القرار النهائي",
                ip_address=_client_ip(request),
            )
            _create_student_notification(
                db,
                case_id=case_id,
                student_id=c["student_id"],
                complaint_number=c["complaint_number"],
                event_type="decision_issued",
                title_ar=f"قرار بخصوص الملف {c['complaint_number']}",
                title_en=f"Decision Issued for {c['complaint_number']}",
                message_ar=f"صدر قرار نهائي في الملف {c['complaint_number']}. يرجى مراجعة شؤون الطلاب أو التظلم خلال 15 يوماً.",
                message_en=f"A final decision was issued for case {c['complaint_number']}. You may review or appeal within 15 days.",
            )
    return get_case_detail(case_id, request, user)


@app.post("/api/cases/{case_id}/stages/return")
def return_stage(
    case_id: int, body: StageReturnIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    """Return a case from current stage to an earlier stage with mandatory reason."""
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        if c["is_closed"] or c["is_dismissed"] or int(c["current_stage"]) >= 6:
            raise HTTPException(status_code=400, detail="Case is already closed or dismissed")

        st = int(c["current_stage"])
        if st == 0 or body.target_stage >= st:
            raise HTTPException(status_code=400, detail="Target stage must be strictly earlier than current stage")
        if not can_sign_stage(user["role"], st) and user["role"] not in ("vd", "dn", "ad"):
            raise HTTPException(status_code=403, detail="Not authorized to return this stage")

        now = utc_now_iso()
        today = today_iso()

        # Mark current stage as returned
        db.execute(
            """
            UPDATE case_stages
            SET status = 'returned',
                completed_at = ?,
                responsible_user_id = ?,
                responsible_user_name = ?,
                notes = ?
            WHERE case_id = ? AND stage_index = ?
            """,
            (today, user["id"], user["full_name_ar"], body.reason.strip(), case_id, st),
        )
        # Reset any intermediate stages between target+1 and st-1 to pending
        for idx in range(body.target_stage + 1, st):
            db.execute(
                """
                UPDATE case_stages
                SET status = 'pending', started_at = '', completed_at = '', signature_code = '', signed_at = ''
                WHERE case_id = ? AND stage_index = ?
                """,
                (case_id, idx),
            )
        # Re-open target stage as in_progress
        db.execute(
            """
            UPDATE case_stages
            SET status = 'in_progress', started_at = ?, completed_at = '', signature_code = '', signed_at = ''
            WHERE case_id = ? AND stage_index = ?
            """,
            (today, case_id, body.target_stage),
        )
        db.execute(
            "UPDATE cases SET current_stage = ?, stage_started_at = ?, updated_at = ? WHERE id = ?",
            (body.target_stage, today, now, case_id),
        )

        append_audit(
            db,
            case_id=case_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="stage_returned",
            details=f"إرجاع الملف من المرحلة #{st + 1} إلى المرحلة #{body.target_stage + 1}: {body.reason.strip()}",
            ip_address=_client_ip(request),
        )
    return get_case_detail(case_id, request, user)


@app.post("/api/cases/{case_id}/dismiss")
def dismiss_case(
    case_id: int, body: DismissIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] not in ("vd", "cm", "dn", "ad"):
        raise HTTPException(status_code=403, detail="Only Vice Dean, Committee Chair, Dean, or Admin can dismiss a case")
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        if c["is_closed"] or c["is_dismissed"]:
            raise HTTPException(status_code=400, detail="Case is already closed or dismissed")

        st = int(c["current_stage"])
        today = today_iso()
        now = utc_now_iso()

        db.execute(
            """
            UPDATE case_stages
            SET status = 'rejected', completed_at = ?, responsible_user_id = ?,
                responsible_user_name = ?, notes = ?
            WHERE case_id = ? AND stage_index = ?
            """,
            (today, user["id"], user["full_name_ar"], body.reason.strip(), case_id, st),
        )
        db.execute(
            """
            UPDATE cases
            SET is_dismissed = 1, dismiss_reason = ?, closed_at = ?, updated_at = ?
            WHERE id = ?
            """,
            (body.reason.strip(), today, now, case_id),
        )
        append_audit(
            db,
            case_id=case_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="case_dismissed",
            details=f"حفظ الشكوى {c['complaint_number']} (لا وجه للإجراء): {body.reason.strip()}",
            ip_address=_client_ip(request),
        )
    return get_case_detail(case_id, request, user)


@app.post("/api/cases/{case_id}/sessions")
def add_session(
    case_id: int, body: SessionCreateIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        if c["is_closed"] or c["is_dismissed"]:
            raise HTTPException(status_code=400, detail="Case is locked")
        now = utc_now_iso()
        if body.committee_members is not None:
            db.execute(
                "UPDATE cases SET committee_members = ?, updated_at = ? WHERE id = ?",
                (body.committee_members.strip(), now, case_id),
            )
        db.insert(
            """
            INSERT INTO sessions (case_id, session_date, session_time, location, topic, notes, status, created_by_name, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 'scheduled', ?, ?)
            """,
            (
                case_id,
                body.session_date,
                body.session_time.strip(),
                body.location.strip(),
                body.topic.strip(),
                body.notes.strip(),
                user["full_name_ar"],
                now,
            ),
        )
        append_audit(
            db,
            case_id=case_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="session_scheduled",
            details=f"جدولة جلسة تحقيق بتاريخ {body.session_date} {body.session_time} — {body.topic.strip()}",
            ip_address=_client_ip(request),
        )
        _create_student_notification(
            db,
            case_id=case_id,
            student_id=c["student_id"],
            complaint_number=c["complaint_number"],
            event_type="session_scheduled",
            title_ar=f"موعد جلسة تحقيق ({c['complaint_number']})",
            title_en=f"Hearing Scheduled ({c['complaint_number']})",
            message_ar=f"تحدد موعد جلسة بتاريخ {body.session_date} {body.session_time.strip()} في {body.location.strip() or 'مقر اللجنة'}.",
            message_en=f"An investigation hearing is scheduled on {body.session_date} {body.session_time.strip()} at {body.location.strip() or 'Committee Room'}.",
        )
    return get_case_detail(case_id, request, user)


@app.patch("/api/cases/{case_id}/sessions/{session_id}")
def update_session_status(
    case_id: int, session_id: int, body: SessionStatusIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if body.status not in ("scheduled", "completed", "postponed"):
        raise HTTPException(status_code=400, detail="Invalid session status")
    with DB() as db:
        s = db.fetchone("SELECT * FROM sessions WHERE id = ? AND case_id = ?", (session_id, case_id))
        if not s:
            raise HTTPException(status_code=404, detail="Session not found")
        db.execute("UPDATE sessions SET status = ? WHERE id = ?", (body.status, session_id))
        append_audit(
            db,
            case_id=case_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="session_updated",
            details=f"تحديث حالة جلسة {s['session_date']} إلى {body.status}",
            ip_address=_client_ip(request),
        )
    return get_case_detail(case_id, request, user)


# --- Real Binary File Upload & Download ---


@app.post("/api/cases/{case_id}/files")
async def upload_case_file(
    case_id: int, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    raw_bytes = await request.body()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(raw_bytes) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 4 MB limit")

    filename = unquote(request.headers.get("x-filename", "evidence.bin")).strip() or "evidence.bin"
    # Prevent path traversal in filename
    filename = Path(filename).name
    mime_type = request.headers.get("content-type", "application/octet-stream").split(";")[0].strip()
    stage_hdr = request.headers.get("x-stage-index", "").strip()
    appeal_hdr = request.headers.get("x-appeal-id", "").strip()
    category = request.headers.get("x-category", "evidence").strip() or "evidence"

    stage_index = int(stage_hdr) if stage_hdr.isdigit() else None
    appeal_id = int(appeal_hdr) if appeal_hdr.isdigit() else None
    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
    now = utc_now_iso()

    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        # Allow appeal documents even when case is closed; otherwise block on locked case
        if (c["is_closed"] or c["is_dismissed"]) and not appeal_id:
            raise HTTPException(status_code=400, detail="Cannot upload case evidence to a closed/dismissed case")

        fid = db.insert(
            """
            INSERT INTO case_files (
                case_id, appeal_id, stage_index, category, filename, mime_type,
                file_size, sha256, content, uploaded_by_id, uploaded_by_name, uploaded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                case_id,
                appeal_id,
                stage_index,
                category,
                filename,
                mime_type,
                len(raw_bytes),
                sha256_hex,
                raw_bytes,
                user["id"],
                user["full_name_ar"],
                now,
            ),
        )
        append_audit(
            db,
            case_id=case_id,
            appeal_id=appeal_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="file_uploaded",
            details=f"رفع مرفق فعلي: {filename} ({len(raw_bytes)} bytes, sha256:{sha256_hex[:10]})",
            ip_address=_client_ip(request),
        )
        return db.fetchone(
            """
            SELECT id, case_id, appeal_id, stage_index, category, filename, mime_type,
                   file_size, sha256, uploaded_by_id, uploaded_by_name, uploaded_at
            FROM case_files WHERE id = ?
            """,
            (fid,),
        )


@app.get("/api/files/{file_id}")
def download_file(
    file_id: int,
    download: int = Query(0),
    user: dict[str, Any] = Depends(get_current_user),
) -> Response:
    with DB() as db:
        f = db.fetchone("SELECT * FROM case_files WHERE id = ?", (file_id,))
        if not f:
            raise HTTPException(status_code=404, detail="File not found")
        if f["case_id"]:
            c = db.fetchone("SELECT confidentiality FROM cases WHERE id = ?", (f["case_id"],))
            if c and not can_view_confidential(user["role"], c["confidentiality"]):
                raise HTTPException(status_code=403, detail="Insufficient clearance")

    content = bytes(f["content"])
    disposition = "attachment" if download else "inline"
    encoded_name = quote(f["filename"])
    return Response(
        content=content,
        media_type=f["mime_type"] or "application/octet-stream",
        headers={
            "Content-Disposition": f"{disposition}; filename*=UTF-8''{encoded_name}",
            "X-File-SHA256": f["sha256"],
        },
    )


@app.delete("/api/files/{file_id}")
def delete_file(file_id: int, request: Request, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, bool]:
    with DB() as db:
        f = db.fetchone("SELECT * FROM case_files WHERE id = ?", (file_id,))
        if not f:
            raise HTTPException(status_code=404, detail="File not found")
        if f["case_id"]:
            c = db.fetchone("SELECT is_closed, is_dismissed FROM cases WHERE id = ?", (f["case_id"],))
            if c and (c["is_closed"] or c["is_dismissed"]) and not f["appeal_id"]:
                raise HTTPException(status_code=400, detail="Case is locked")
        if user["role"] not in ("sa", "vd", "cm", "dn", "ad"):
            raise HTTPException(status_code=403, detail="Not authorized")
        db.execute("DELETE FROM case_files WHERE id = ?", (file_id,))
        append_audit(
            db,
            case_id=f["case_id"],
            appeal_id=f["appeal_id"],
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="file_deleted",
            details=f"حذف مرفق: {f['filename']}",
            ip_address=_client_ip(request),
        )
    return {"ok": True}


# --- Student Registry & Profile ---


@app.get("/api/students")
def list_students(
    q: str = Query(""),
    faculty_id: str = Query("all"),
    user: dict[str, Any] = Depends(get_current_user),
) -> list[dict[str, Any]]:
    with DB() as db:
        if faculty_id and faculty_id != "all":
            cases = db.fetchall("SELECT * FROM cases WHERE faculty_id = ? ORDER BY id DESC", (faculty_id,))
        else:
            cases = db.fetchall("SELECT * FROM cases ORDER BY id DESC")
        appeals = db.fetchall("SELECT id, case_id, status FROM appeals")
        facs = {f["id"]: f for f in db.fetchall("SELECT * FROM faculties")}

    appeals_by_case: dict[int, int] = {}
    for ap in appeals:
        appeals_by_case[ap["case_id"]] = appeals_by_case.get(ap["case_id"], 0) + 1

    students: dict[str, dict[str, Any]] = {}
    for c in cases:
        if not can_view_confidential(user["role"], c["confidentiality"]):
            continue
        sid = c["student_id"]
        if sid not in students:
            fac = facs.get(c["faculty_id"], {})
            students[sid] = {
                "student_id": sid,
                "student_name": c["student_name"],
                "subject_type": c.get("subject_type") or "student",
                "academic_level": c["academic_level"],
                "faculty_id": c["faculty_id"],
                "faculty_ar": fac.get("name_ar", c["faculty_id"]),
                "faculty_en": fac.get("name_en", c["faculty_id"]),
                "confirmed_count": 0,
                "pending_count": 0,
                "dismissed_count": 0,
                "appeals_count": 0,
                "latest_date": c["incident_date"],
            }
        cls = _case_classification(c)
        students[sid][f"{cls}_count"] += 1
        students[sid]["appeals_count"] += appeals_by_case.get(c["id"], 0)

    q_low = q.strip().lower()
    res = list(students.values())
    if q_low:
        res = [s for s in res if q_low in (s["student_name"] + " " + s["student_id"]).lower()]
    res.sort(key=lambda s: (-(s["confirmed_count"] + s["pending_count"]), s["student_name"]))
    return res


@app.get("/api/students/{student_id}")
def get_student_profile(student_id: str, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with DB() as db:
        cases = db.fetchall(
            "SELECT * FROM cases WHERE student_id = ? ORDER BY incident_date DESC, id DESC",
            (student_id,),
        )
        if not cases:
            raise HTTPException(status_code=404, detail="Student not found")

        visible = [c for c in cases if can_view_confidential(user["role"], c["confidentiality"])]
        if not visible:
            raise HTTPException(status_code=403, detail="Insufficient clearance")

        fac = db.fetchone("SELECT * FROM faculties WHERE id = ?", (visible[0]["faculty_id"],))
        repeat_map = _repeat_counts(db)

        confirmed, pending, dismissed = [], [], []
        decisions = []
        timeline = []
        case_ids = [c["id"] for c in visible]

        for c in visible:
            ec = _enrich_case_summary(c, repeat_map)
            cls = ec["classification"]
            if cls == "confirmed":
                confirmed.append(ec)
                decisions.append(
                    {
                        "case_id": ec["id"],
                        "complaint_number": ec["complaint_number"],
                        "violation_type_ar": ec["violation_type_ar"],
                        "violation_type_en": ec["violation_type_en"],
                        "legal_article": ec["legal_article"],
                        "penalty": ec["penalty"],
                        "closed_at": ec["closed_at"] or ec["updated_at"][:10],
                    }
                )
            elif cls == "pending":
                pending.append(ec)
            else:
                dismissed.append(ec)

            timeline.append(
                {
                    "date": ec["incident_date"],
                    "kind": "case_opened",
                    "case_id": ec["id"],
                    "ref": ec["complaint_number"],
                    "title_ar": f"قيد ملف ({ec['violation_type_ar']})",
                    "title_en": f"Case Filed ({ec['violation_type_en']})",
                    "classification": cls,
                }
            )
            if cls == "confirmed" and ec["closed_at"]:
                timeline.append(
                    {
                        "date": ec["closed_at"],
                        "kind": "decision",
                        "case_id": ec["id"],
                        "ref": ec["complaint_number"],
                        "title_ar": f"قرار مثبت: {ec['penalty'] or 'معتمد'}",
                        "title_en": f"Confirmed Decision: {ec['penalty'] or 'Approved'}",
                        "classification": "confirmed",
                    }
                )
            elif cls == "dismissed" and ec["closed_at"]:
                timeline.append(
                    {
                        "date": ec["closed_at"],
                        "kind": "dismissed",
                        "case_id": ec["id"],
                        "ref": ec["complaint_number"],
                        "title_ar": f"حفظ الشكوى: {ec['dismiss_reason']}",
                        "title_en": f"Case Dismissed: {ec['dismiss_reason']}",
                        "classification": "dismissed",
                    }
                )

        appeals = []
        if case_ids:
            placeholders = ",".join("?" for _ in case_ids)
            appeals = db.fetchall(
                f"""
                SELECT a.*, c.complaint_number
                FROM appeals a
                JOIN cases c ON c.id = a.case_id
                WHERE a.case_id IN ({placeholders})
                ORDER BY a.id DESC
                """,
                tuple(case_ids),
            )
            for ap in appeals:
                timeline.append(
                    {
                        "date": ap["submitted_at"],
                        "kind": "appeal",
                        "case_id": ap["case_id"],
                        "ref": ap["appeal_number"],
                        "title_ar": f"تقديم تظلم ({ap['appeal_number']}) — {ap['status']}",
                        "title_en": f"Appeal Submitted ({ap['appeal_number']}) — {ap['status']}",
                        "classification": "appeal",
                    }
                )

        timeline.sort(key=lambda x: x["date"], reverse=True)
        latest = visible[0]
        return {
            "profile": {
                "student_id": latest["student_id"],
                "student_name": latest["student_name"],
                "subject_type": latest.get("subject_type") or "student",
                "academic_level": latest["academic_level"],
                "faculty_id": latest["faculty_id"],
                "faculty_ar": fac["name_ar"] if fac else latest["faculty_id"],
                "faculty_en": fac["name_en"] if fac else latest["faculty_id"],
            },
            "confirmed_violations": confirmed,
            "pending_cases": pending,
            "dismissed_cases": dismissed,
            "previous_decisions": decisions,
            "appeals": appeals,
            "timeline": timeline,
        }


# --- 6-Step Appeals Workflow ---


APPEAL_STEPS = ["submitted", "scheduled", "under_review", "decided", "notified", "closed"]


@app.get("/api/appeals")
def list_appeals(faculty_id: str = Query("all"), user: dict[str, Any] = Depends(get_current_user)) -> list[dict[str, Any]]:
    with DB() as db:
        if faculty_id and faculty_id != "all":
            return db.fetchall(
                """
                SELECT a.*, c.complaint_number, c.student_name, c.student_id, c.violation_type_ar, c.violation_type_en, c.penalty
                FROM appeals a JOIN cases c ON c.id = a.case_id
                WHERE c.faculty_id = ?
                ORDER BY a.id DESC
                """,
                (faculty_id,),
            )
        return db.fetchall(
            """
            SELECT a.*, c.complaint_number, c.student_name, c.student_id, c.violation_type_ar, c.violation_type_en, c.penalty
            FROM appeals a JOIN cases c ON c.id = a.case_id
            ORDER BY a.id DESC
            """
        )


@app.post("/api/cases/{case_id}/appeals")
def create_appeal(
    case_id: int, body: AppealCreateIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    with DB() as db:
        c = db.fetchone("SELECT * FROM cases WHERE id = ?", (case_id,))
        if not c:
            raise HTTPException(status_code=404, detail="Case not found")
        if not c["is_closed"] or c["is_dismissed"]:
            raise HTTPException(status_code=400, detail="Appeals are only allowed on closed confirmed decisions")

        # 15-day statutory appeal window (admin can override)
        closed_dt = date.fromisoformat((c["closed_at"] or today_iso())[:10])
        deadline = (closed_dt + timedelta(days=15)).isoformat()
        if today_iso() > deadline and user["role"] != "ad":
            raise HTTPException(status_code=400, detail=f"Appeal deadline expired on {deadline}")

        ap_num = _next_appeal_number(db)
        now = utc_now_iso()
        today = today_iso()
        step = 2 if body.hearing_date.strip() else 1
        st_name = APPEAL_STEPS[step - 1]

        ap_id = db.insert(
            """
            INSERT INTO appeals (
                appeal_number, case_id, current_step, status, submitted_at, hearing_date,
                reasons, reviewer_id, reviewer_name, decision_outcome, result_notes,
                notified_at, closed_at, created_by_name, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, '', '', '', '', ?, ?)
            """,
            (
                ap_num,
                case_id,
                step,
                st_name,
                today,
                body.hearing_date.strip(),
                body.reasons.strip(),
                body.reviewer_name.strip(),
                user["full_name_ar"],
                now,
            ),
        )
        append_audit(
            db,
            case_id=case_id,
            appeal_id=ap_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="appeal_submitted",
            details=f"تقديم طلب تظلم {ap_num} للملف {c['complaint_number']}",
            ip_address=_client_ip(request),
        )
        return db.fetchone("SELECT * FROM appeals WHERE id = ?", (ap_id,))


@app.post("/api/appeals/{appeal_id}/advance")
def advance_appeal(
    appeal_id: int, body: AppealAdvanceIn, request: Request, user: dict[str, Any] = Depends(get_current_user)
) -> dict[str, Any]:
    if user["role"] not in ("sa", "vd", "cm", "dn", "ad"):
        raise HTTPException(status_code=403, detail="Not authorized")
    with DB() as db:
        ap = db.fetchone("SELECT * FROM appeals WHERE id = ?", (appeal_id,))
        if not ap:
            raise HTTPException(status_code=404, detail="Appeal not found")
        cur_step = int(ap["current_step"])
        if cur_step >= 6:
            raise HTTPException(status_code=400, detail="Appeal is already closed")

        next_step = cur_step + 1
        next_status = APPEAL_STEPS[next_step - 1]
        today = today_iso()
        now = utc_now_iso()

        hearing_date = body.hearing_date if body.hearing_date is not None else ap["hearing_date"]
        reviewer_name = body.reviewer_name if body.reviewer_name is not None else ap["reviewer_name"]
        decision_outcome = body.decision_outcome if body.decision_outcome is not None else ap["decision_outcome"]
        result_notes = body.result_notes if body.result_notes is not None else ap["result_notes"]
        notified_at = ap["notified_at"]
        closed_at = ap["closed_at"]

        if next_step == 2 and not (hearing_date or "").strip():
            raise HTTPException(status_code=400, detail="Hearing date is required to schedule the appeal")
        if next_step == 3 and not (reviewer_name or "").strip():
            reviewer_name = user["full_name_ar"]
        if next_step == 4:
            if user["role"] not in ("vd", "cm", "dn", "ad"):
                raise HTTPException(status_code=403, detail="Only Committee, Vice Dean, Dean, or Admin can record appeal decision")
            if not (decision_outcome or "").strip():
                raise HTTPException(status_code=400, detail="Decision outcome (accepted / modified / rejected) is required")
        if next_step == 5:
            notified_at = (body.notified_at or today).strip()
        if next_step == 6:
            closed_at = today

        db.execute(
            """
            UPDATE appeals
            SET current_step = ?, status = ?, hearing_date = ?, reviewer_name = ?,
                decision_outcome = ?, result_notes = ?, notified_at = ?, closed_at = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                next_step,
                next_status,
                (hearing_date or "").strip(),
                (reviewer_name or "").strip(),
                (decision_outcome or "").strip(),
                (result_notes or "").strip(),
                notified_at,
                closed_at,
                now,
                appeal_id,
            ),
        )
        append_audit(
            db,
            case_id=ap["case_id"],
            appeal_id=appeal_id,
            actor_user_id=user["id"],
            actor_name=user["full_name_ar"],
            actor_role=user["role"],
            action="appeal_advanced",
            details=f"ترقية التظلم {ap['appeal_number']} إلى الخطوة #{next_step} ({next_status})",
            ip_address=_client_ip(request),
        )
        return db.fetchone("SELECT * FROM appeals WHERE id = ?", (appeal_id,))


# --- Reports, Public Tracking & Audit Integrity ---


@app.get("/api/reports")
def reports(faculty_id: str = Query("all"), user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    if user["role"] not in ("vd", "dn", "ad"):
        raise HTTPException(status_code=403, detail="Reports are restricted to Vice Dean, Dean, and System Admin")
    with DB() as db:
        if faculty_id and faculty_id != "all":
            cases = db.fetchall("SELECT * FROM cases WHERE faculty_id = ?", (faculty_id,))
        else:
            cases = db.fetchall("SELECT * FROM cases")
        facs = {f["id"]: f for f in db.fetchall("SELECT * FROM faculties")}

    def count_by(fn):
        m: dict[str, int] = {}
        for c in cases:
            k = fn(c)
            m[k] = m.get(k, 0) + 1
        return [{"label": k, "count": v} for k, v in sorted(m.items(), key=lambda kv: -kv[1])]

    return {
        "total": len(cases),
        "by_faculty": count_by(lambda c: facs.get(c["faculty_id"], {}).get("name_ar", c["faculty_id"])),
        "by_faculty_en": count_by(lambda c: facs.get(c["faculty_id"], {}).get("name_en", c["faculty_id"])),
        "by_type": count_by(lambda c: c["violation_type_ar"]),
        "by_type_en": count_by(lambda c: c["violation_type_en"]),
        "by_level": count_by(lambda c: c["academic_level"]),
        "by_classification": count_by(lambda c: _case_classification(c)),
        "by_priority": count_by(lambda c: c["priority"]),
    }


@app.get("/api/reports/export")
def export_reports_csv(faculty_id: str = Query("all"), user: dict[str, Any] = Depends(get_current_user)) -> StreamingResponse:
    if user["role"] not in ("vd", "dn", "ad"):
        raise HTTPException(status_code=403, detail="Not authorized")
    with DB() as db:
        if faculty_id and faculty_id != "all":
            cases = db.fetchall("SELECT * FROM cases WHERE faculty_id = ? ORDER BY id", (faculty_id,))
        else:
            cases = db.fetchall("SELECT * FROM cases ORDER BY id")

    buf = io.StringIO()
    buf.write("\ufeff")  # UTF-8 BOM for Excel Arabic support
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Complaint Number",
            "Faculty",
            "Subject Type",
            "Level",
            "Violation Type (AR)",
            "Violation Type (EN)",
            "Incident Date",
            "Priority",
            "Confidentiality",
            "Classification",
            "Current Stage",
        ]
    )
    for c in cases:
        writer.writerow(
            [
                c["complaint_number"],
                c["faculty_id"],
                c.get("subject_type") or "student",
                c["academic_level"],
                c["violation_type_ar"],
                c["violation_type_en"],
                c["incident_date"],
                c["priority"],
                c["confidentiality"],
                _case_classification(c),
                c["current_stage"],
            ]
        )
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=nvu_anonymized_report.csv"},
    )


@app.get("/api/track")
def public_track(complaint_number: str = Query(...), student_id: str = Query(...)) -> dict[str, Any]:
    """Public non-sensitive complaint status lookup."""
    _ensure_init()
    ref_num = complaint_number.strip().upper()
    sid = student_id.strip()
    with DB() as db:
        c = db.fetchone(
            "SELECT complaint_number, current_stage, is_closed, is_dismissed, updated_at FROM cases WHERE UPPER(complaint_number) = ? AND student_id = ?",
            (ref_num, sid),
        )
        if not c:
            return {"found": False}
        ap = db.fetchone(
            """
            SELECT a.appeal_number, a.current_step, a.status, a.updated_at
            FROM appeals a JOIN cases cs ON cs.id = a.case_id
            WHERE UPPER(cs.complaint_number) = ? AND cs.student_id = ?
            ORDER BY a.id DESC LIMIT 1
            """,
            (ref_num, sid),
        )
    return {
        "found": True,
        "complaint_number": c["complaint_number"],
        "classification": _case_classification(c),
        "current_stage": int(c["current_stage"]),
        "updated_at": c["updated_at"],
        "appeal": ap,
    }


@app.get("/api/audit/verify")
def verify_audit_chain(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    """Verify the entire SHA-256 hash chain of the immutable audit log."""
    with DB() as db:
        rows = db.fetchall("SELECT * FROM audit_logs ORDER BY id ASC")
    expected_prev = "GENESIS"
    broken_id = None
    for r in rows:
        if r["prev_hash"] != expected_prev:
            broken_id = r["id"]
            break
        recomputed = compute_audit_hash(expected_prev, r)
        if recomputed != r["entry_hash"]:
            broken_id = r["id"]
            break
        expected_prev = r["entry_hash"]
    return {
        "valid": broken_id is None,
        "total_entries": len(rows),
        "broken_at_id": broken_id,
        "last_hash": expected_prev,
        "verified_at": utc_now_iso(),
    }


# Serve static frontend locally (on Vercel, public/ is served by Edge CDN)
PUBLIC_DIR = Path(__file__).resolve().parent.parent / "public"
if PUBLIC_DIR.exists() and not os.environ.get("VERCEL"):
    app.mount("/", StaticFiles(directory=str(PUBLIC_DIR), html=True), name="public")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api.index:app", host="127.0.0.1", port=8000, reload=True)
