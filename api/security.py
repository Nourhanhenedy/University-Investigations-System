"""Security, authentication, RBAC, digital signature, and tamper-evident audit helpers."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Any, Optional

try:
    from argon2 import PasswordHasher
    from argon2.exceptions import VerifyMismatchError

    _PH = PasswordHasher()
    HAS_ARGON2 = True
except ImportError:  # pragma: no cover
    _PH = None
    HAS_ARGON2 = False

# In production (Vercel), set SESSION_SECRET in environment variables.
_SECRET = os.environ.get("SESSION_SECRET") or "nvu-local-dev-secret-change-in-production-2026"
SESSION_COOKIE_NAME = "nvu_session"
SESSION_TTL_SECONDS = 60 * 60 * 12  # 12 hours

ROLES = ("sa", "vd", "cm", "dn", "ad")

# Stage index (0..5) -> authorized primary role
STAGE_AUTHORIZED_ROLE = {
    0: "sa",  # Receipt & registration (Student Affairs)
    1: "vd",  # Open investigation & assign investigator (Vice Dean)
    2: "cm",  # Summon student & hear statements (Committee Chair)
    3: "cm",  # Committee opinion & penalty recommendation (Committee Chair)
    4: "dn",  # Decision approval (Dean)
    5: "sa",  # Notify student, execute decision & close file (Student Affairs)
}


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id (or PBKDF2-SHA256 fallback)."""
    if HAS_ARGON2 and _PH is not None:
        return _PH.hash(password)
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000)
    return f"pbkdf2_sha256${salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against its stored Argon2 or PBKDF2 hash."""
    if not stored_hash:
        return False
    if stored_hash.startswith("$argon2") and HAS_ARGON2 and _PH is not None:
        try:
            return _PH.verify(stored_hash, password)
        except VerifyMismatchError:
            return False
        except Exception:
            return False
    if stored_hash.startswith("pbkdf2_sha256$"):
        try:
            _, salt, expected_hex = stored_hash.split("$", 2)
            dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000)
            return hmac.compare_digest(dk.hex(), expected_hex)
        except Exception:
            return False
    return False


def _b64u_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64u_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_session_token(user_id: int, role: str, email: str) -> str:
    """Create an HMAC-SHA256 signed session token."""
    now = int(time.time())
    payload = {
        "sub": user_id,
        "role": role,
        "email": email,
        "iat": now,
        "exp": now + SESSION_TTL_SECONDS,
        "jti": secrets.token_hex(8),
    }
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    body = _b64u_encode(raw)
    sig = hmac.new(_SECRET.encode("utf-8"), body.encode("ascii"), hashlib.sha256).digest()
    return f"{body}.{_b64u_encode(sig)}"


def verify_session_token(token: Optional[str]) -> Optional[dict[str, Any]]:
    """Verify signature and expiry of a session token; return payload or None."""
    if not token or "." not in token:
        return None
    try:
        body, sig_b64 = token.split(".", 1)
        expected_sig = hmac.new(_SECRET.encode("utf-8"), body.encode("ascii"), hashlib.sha256).digest()
        actual_sig = _b64u_decode(sig_b64)
        if not hmac.compare_digest(expected_sig, actual_sig):
            return None
        payload = json.loads(_b64u_decode(body).decode("utf-8"))
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload
    except Exception:
        return None


def generate_signature_code(case_id: int, stage_index: int, user_id: int, timestamp: str) -> str:
    """Generate a tamper-evident digital verification stamp for stage sign-off."""
    msg = f"NVU-SIG:{case_id}:{stage_index}:{user_id}:{timestamp}".encode("utf-8")
    digest = hmac.new(_SECRET.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return f"NVU-{digest[:12].upper()}"


def compute_audit_hash(prev_hash: str, entry: dict[str, Any]) -> str:
    """Compute SHA-256 hash chaining prev_hash with immutable audit entry fields."""
    canonical = {
        "case_id": entry.get("case_id"),
        "appeal_id": entry.get("appeal_id"),
        "actor_user_id": entry.get("actor_user_id"),
        "actor_name": entry.get("actor_name"),
        "actor_role": entry.get("actor_role"),
        "action": entry.get("action"),
        "details": entry.get("details"),
        "ip_address": entry.get("ip_address") or "",
        "created_at": entry.get("created_at"),
        "prev_hash": prev_hash,
    }
    encoded = json.dumps(canonical, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def can_sign_stage(role: str, stage_index: int) -> bool:
    """Check whether a role is authorized to act on a given investigation stage."""
    if role == "ad":
        return True
    return STAGE_AUTHORIZED_ROLE.get(stage_index) == role


def can_view_confidential(role: str, confidentiality: str) -> bool:
    """Control visibility of restricted/confidential/top-secret case details."""
    if confidentiality in ("normal", "restricted", "", None):
        return True
    if confidentiality == "confidential":
        return role in ("sa", "vd", "cm", "dn", "ad")
    if confidentiality == "top_secret":
        return role in ("vd", "cm", "dn", "ad")
    return True
