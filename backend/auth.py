"""Lightweight, zero-dependency authentication helpers (stdlib scrypt + HMAC tokens)."""

import base64
import hashlib
import hmac
import json
import secrets
import time

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from config import AUTH_SECRET
from database import get_db
from models import User

TOKEN_TTL_SECONDS = 60 * 60 * 24 * 30  # 30 days convenience login


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=16384,
        r=8,
        p=1,
    ).hex()
    return f"{salt}${derived}"


def verify_password(password: str, stored_hash: str) -> bool:
    if "$" not in (stored_hash or ""):
        return False
    salt, expected_hex = stored_hash.split("$", 1)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=16384,
        r=8,
        p=1,
    ).hex()
    return hmac.compare_digest(derived, expected_hex)


def create_auth_token(user_id: int, username: str) -> str:
    payload = {
        "uid": int(user_id),
        "usr": username,
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    b64 = base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")
    sig = hmac.new(AUTH_SECRET.encode("utf-8"), b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def decode_auth_token(token: str) -> dict | None:
    if not token or "." not in token:
        return None
    b64, sig = token.split(".", 1)
    expected = hmac.new(AUTH_SECRET.encode("utf-8"), b64.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    try:
        padded = b64 + "=" * (-len(b64) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))
    except Exception:
        return None
    if int(payload.get("exp", 0)) < int(time.time()):
        return None
    return payload


def get_optional_user(
    x_auth_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User | None:
    """
    Return authenticated User when a valid X-Auth-Token header is provided,
    otherwise None (Guest / default legacy library).
    """
    if not x_auth_token:
        return None
    payload = decode_auth_token(x_auth_token.strip())
    if not payload:
        return None
    return db.query(User).filter(User.id == int(payload["uid"])).first()
