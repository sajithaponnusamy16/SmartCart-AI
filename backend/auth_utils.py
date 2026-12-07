"""Stateless HMAC-SHA256 token authentication and session owner resolution helpers."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from functools import wraps
from typing import Any, Callable

from flask import g, jsonify, request

from backend.database import get_connection, row_to_dict

DEFAULT_DEV_SECRET = "smartcart-ai-dev-secret-change-in-production"
TOKEN_TTL_SECONDS = 60 * 60 * 24 * 7  # 7 days


def _get_secret() -> bytes:
    secret = os.getenv("SECRET_KEY", "").strip() or DEFAULT_DEV_SECRET
    return secret.encode("utf-8")


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(text: str) -> bytes:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def create_auth_token(user_id: int, email: str, role: str) -> str:
    """Create a signed HMAC token containing user identity and expiry."""
    payload = {
        "uid": user_id,
        "email": email,
        "role": role,
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    encoded_payload = _b64url_encode(
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    signature = hmac.new(
        _get_secret(), encoded_payload.encode("ascii"), hashlib.sha256
    ).digest()
    return f"{encoded_payload}.{_b64url_encode(signature)}"


def verify_auth_token(token: str) -> dict[str, Any] | None:
    """Verify token signature and expiration; return payload or None."""
    if not token or "." not in token:
        return None
    try:
        encoded_payload, encoded_sig = token.split(".", 1)
        expected_sig = hmac.new(
            _get_secret(), encoded_payload.encode("ascii"), hashlib.sha256
        ).digest()
        actual_sig = _b64url_decode(encoded_sig)
        if not hmac.compare_digest(expected_sig, actual_sig):
            return None
        payload = json.loads(_b64url_decode(encoded_payload).decode("utf-8"))
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload
    except Exception:
        return None


def get_current_user() -> dict[str, Any] | None:
    """Resolve authenticated user from Authorization Bearer header if valid."""
    if hasattr(g, "_cached_user"):
        return g._cached_user

    auth_header = request.headers.get("Authorization", "")
    user = None
    if auth_header.startswith("Bearer "):
        token = auth_header[7:].strip()
        payload = verify_auth_token(token)
        if payload and "uid" in payload:
            conn = get_connection()
            try:
                row = conn.execute(
                    "SELECT id, name, email, role, skin_profile, created_at FROM users WHERE id = ?",
                    (payload["uid"],),
                ).fetchone()
                user = row_to_dict(row)
            finally:
                conn.close()

    g._cached_user = user
    return user


def resolve_owner_key() -> tuple[str, int | None]:
    """Return a stable owner key ('user:<id>' or 'guest:<session>') and optional user_id."""
    user = get_current_user()
    if user:
        return f"user:{user['id']}", int(user["id"])

    guest_id = request.headers.get("X-Session-Id", "").strip()
    if not guest_id:
        guest_id = "default-guest"
    # Sanitize guest session identifier
    safe_guest = "".join(ch for ch in guest_id if ch.isalnum() or ch in "-_")[:64] or "default-guest"
    return f"guest:{safe_guest}", None


def require_auth(fn: Callable) -> Callable:
    """Decorator enforcing a valid authenticated user."""

    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any):
        user = get_current_user()
        if not user:
            return jsonify({"error": "Authentication required. Please log in."}), 401
        return fn(*args, **kwargs)

    return wrapper


def require_admin(fn: Callable) -> Callable:
    """Decorator enforcing an authenticated administrator account."""

    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any):
        user = get_current_user()
        if not user:
            return jsonify({"error": "Authentication required."}), 401
        if user.get("role") != "admin":
            return jsonify({"error": "Administrator privileges required."}), 403
        return fn(*args, **kwargs)

    return wrapper
