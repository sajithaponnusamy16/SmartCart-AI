"""Authentication routes: signup, login, current user, and guest-to-user cart/wishlist merge."""

from __future__ import annotations

import re
import sqlite3
from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from backend.auth_utils import create_auth_token, get_current_user, require_auth
from backend.database import get_connection, row_to_dict

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _merge_guest_items(conn: sqlite3.Connection, user_id: int) -> None:
    """Merge guest session cart and wishlist items into the logged-in user's account."""
    guest_id = request.headers.get("X-Session-Id", "").strip()
    if not guest_id:
        return
    safe_guest = "".join(ch for ch in guest_id if ch.isalnum() or ch in "-_")[:64]
    if not safe_guest:
        return
    guest_key = f"guest:{safe_guest}"
    user_key = f"user:{user_id}"

    # Merge cart items
    guest_cart = conn.execute(
        "SELECT product_id, quantity FROM cart_items WHERE owner_key = ?", (guest_key,)
    ).fetchall()
    for item in guest_cart:
        existing = conn.execute(
            "SELECT id, quantity FROM cart_items WHERE owner_key = ? AND product_id = ?",
            (user_key, item["product_id"]),
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE cart_items SET quantity = quantity + ? WHERE id = ?",
                (item["quantity"], existing["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO cart_items (owner_key, user_id, product_id, quantity) VALUES (?, ?, ?, ?)",
                (user_key, user_id, item["product_id"], item["quantity"]),
            )
    conn.execute("DELETE FROM cart_items WHERE owner_key = ?", (guest_key,))

    # Merge wishlist items
    guest_wish = conn.execute(
        "SELECT product_id FROM wishlist_items WHERE owner_key = ?", (guest_key,)
    ).fetchall()
    for item in guest_wish:
        conn.execute(
            """
            INSERT OR IGNORE INTO wishlist_items (owner_key, user_id, product_id)
            VALUES (?, ?, ?)
            """,
            (user_key, user_id, item["product_id"]),
        )
    conn.execute("DELETE FROM wishlist_items WHERE owner_key = ?", (guest_key,))


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    skin_profile = (data.get("skin_profile") or "Combination").strip() or "Combination"

    if len(name) < 2:
        return jsonify({"error": "Please enter your full name (at least 2 characters)."}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"error": "Please enter a valid email address."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    conn = get_connection()
    try:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            return jsonify({"error": "An account with this email already exists."}), 409

        cursor = conn.execute(
            """
            INSERT INTO users (name, email, password_hash, role, skin_profile)
            VALUES (?, ?, ?, 'customer', ?)
            """,
            (name, email, generate_password_hash(password), skin_profile),
        )
        user_id = int(cursor.lastrowid)
        _merge_guest_items(conn, user_id)
        conn.commit()

        user = row_to_dict(
            conn.execute(
                "SELECT id, name, email, role, skin_profile, created_at FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
        )
    finally:
        conn.close()

    token = create_auth_token(user["id"], user["email"], user["role"])
    return jsonify({"token": token, "user": user}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not row or not check_password_hash(row["password_hash"], password):
            return jsonify({"error": "Invalid email or password."}), 401

        _merge_guest_items(conn, int(row["id"]))
        conn.commit()
        user = {
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "role": row["role"],
            "skin_profile": row["skin_profile"],
            "created_at": row["created_at"],
        }
    finally:
        conn.close()

    token = create_auth_token(user["id"], user["email"], user["role"])
    return jsonify({"token": token, "user": user})


@auth_bp.get("/me")
@require_auth
def me():
    return jsonify({"user": get_current_user()})


@auth_bp.patch("/profile")
@require_auth
def update_profile():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or user["name"]).strip()
    skin_profile = (data.get("skin_profile") or user["skin_profile"]).strip()

    if len(name) < 2:
        return jsonify({"error": "Name must be at least 2 characters."}), 400

    conn = get_connection()
    try:
        conn.execute(
            "UPDATE users SET name = ?, skin_profile = ? WHERE id = ?",
            (name, skin_profile, user["id"]),
        )
        conn.commit()
        updated = row_to_dict(
            conn.execute(
                "SELECT id, name, email, role, skin_profile, created_at FROM users WHERE id = ?",
                (user["id"],),
            ).fetchone()
        )
    finally:
        conn.close()

    return jsonify({"user": updated})
