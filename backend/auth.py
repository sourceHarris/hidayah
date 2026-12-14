"""
auth.py
-------
Password hashing and signed session tokens for the Hidayah API.

Uses only the Python standard library:
  * Passwords: PBKDF2-HMAC-SHA256 with a random 16-byte salt per user.
    Legacy unsalted SHA-256 hashes still verify, and are upgraded on the
    next successful login (see ``needs_rehash``).
  * Sessions: HMAC-SHA256 signed tokens carrying the user id and expiry,
    sent by the app as ``Authorization: Bearer <token>``.

Environment:
  SECRET_KEY  — long random string used to sign tokens. Required in
                production; without it a random key is generated at startup,
                which signs everyone out whenever the server restarts.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

logger = logging.getLogger("hidayah.auth")

PBKDF2_ITERATIONS = 600_000
TOKEN_TTL_SECONDS = 60 * 60 * 24 * 30  # 30 days
MIN_PASSWORD_LENGTH = 8

_secret = os.getenv("SECRET_KEY", "").strip()
if not _secret:
    logger.warning(
        "SECRET_KEY is not set. Using a temporary key: every restart signs all users out. "
        "Set SECRET_KEY in backend/.env before deploying."
    )
    _secret = secrets.token_urlsafe(48)
_SECRET = _secret.encode()

_LEGACY_SHA256 = re.compile(r"^[0-9a-f]{64}$")


# ── Passwords ──────────────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return "pbkdf2_sha256${}${}${}".format(
        PBKDF2_ITERATIONS,
        base64.b64encode(salt).decode(),
        base64.b64encode(digest).decode(),
    )


def verify_password(password: str, stored: str | None) -> bool:
    if not stored:
        return False
    if stored.startswith("pbkdf2_sha256$"):
        try:
            _, iterations, salt_b64, digest_b64 = stored.split("$")
            salt = base64.b64decode(salt_b64)
            expected = base64.b64decode(digest_b64)
            actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, int(iterations))
        except (ValueError, TypeError):
            return False
        return hmac.compare_digest(actual, expected)
    if _LEGACY_SHA256.match(stored):
        return hmac.compare_digest(hashlib.sha256(password.encode()).hexdigest(), stored)
    return False


def needs_rehash(stored: str | None) -> bool:
    if not stored or not stored.startswith("pbkdf2_sha256$"):
        return True
    try:
        return int(stored.split("$")[1]) < PBKDF2_ITERATIONS
    except (IndexError, ValueError):
        return True


# ── Tokens ─────────────────────────────────────────────────────────────────────

def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(data: str) -> bytes:
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))


def _sign(payload: str) -> str:
    return _b64(hmac.new(_SECRET, payload.encode(), hashlib.sha256).digest())


def create_token(user_id: int, password_hash: str | None) -> str:
    """Token bound to the user and to their current password hash, so a
    password change or account deletion invalidates existing sessions."""
    body = {
        "uid": user_id,
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
        "pw": hashlib.sha256((password_hash or "").encode()).hexdigest()[:16],
    }
    payload = _b64(json.dumps(body, separators=(",", ":")).encode())
    return f"{payload}.{_sign(payload)}"


def read_token(token: str) -> dict | None:
    """Returns the token body when the signature and expiry are valid."""
    try:
        payload, signature = token.split(".", 1)
    except ValueError:
        return None
    if not hmac.compare_digest(_sign(payload), signature):
        return None
    try:
        body = json.loads(_unb64(payload))
    except (ValueError, json.JSONDecodeError):
        return None
    if not isinstance(body, dict) or not isinstance(body.get("uid"), int):
        return None
    if int(body.get("exp", 0)) < time.time():
        return None
    return body


def token_matches_password(body: dict, password_hash: str | None) -> bool:
    expected = hashlib.sha256((password_hash or "").encode()).hexdigest()[:16]
    return hmac.compare_digest(str(body.get("pw", "")), expected)
