"""Signed, expiring browser sessions for the existing Supabase user table."""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import hmac
import json

COOKIE_NAME = "ginez_session"
SESSION_TTL = dt.timedelta(hours=8)


def create_session_cookie(user_id: str | int, secret: str, now: dt.datetime | None = None) -> tuple[str, dt.datetime]:
    """Return a signed cookie value and its UTC expiration time.

    Only the user identifier and expiry are stored. Passwords are never included.
    """
    if not secret:
        raise ValueError("A session signing secret is required")
    now = now or dt.datetime.now(dt.timezone.utc)
    expires = now + SESSION_TTL
    payload = json.dumps({"sub": str(user_id), "exp": int(expires.timestamp())}, separators=(",", ":")).encode()
    encoded = base64.urlsafe_b64encode(payload).rstrip(b"=").decode()
    signature = hmac.new(secret.encode(), encoded.encode(), hashlib.sha256).digest()
    signed = base64.urlsafe_b64encode(signature).rstrip(b"=").decode()
    return f"{encoded}.{signed}", expires


def read_session_cookie(value: str | None, secret: str, now: dt.datetime | None = None) -> str | None:
    """Validate signature and expiry, returning the subject on success."""
    if not value or not secret or "." not in value:
        return None
    encoded, supplied_signature = value.rsplit(".", 1)
    expected = base64.urlsafe_b64encode(hmac.new(secret.encode(), encoded.encode(), hashlib.sha256).digest()).rstrip(b"=").decode()
    if not hmac.compare_digest(supplied_signature, expected):
        return None
    try:
        payload = json.loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)))
        now = now or dt.datetime.now(dt.timezone.utc)
        if int(payload["exp"]) <= int(now.timestamp()):
            return None
        return str(payload["sub"])
    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        return None
