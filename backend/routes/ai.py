"""AI Beauty Assistant chat endpoints backed by real SQLite catalog retrieval."""

from __future__ import annotations

import json
from flask import Blueprint, jsonify, request

from backend.auth_utils import get_current_user, resolve_owner_key
from backend.database import get_connection, row_to_dict
from backend.services.ai_service import generate_beauty_advice

ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")


@ai_bp.post("/chat")
def ai_chat():
    owner_key, user_id = resolve_owner_key()
    user = get_current_user()
    data = request.get_json(silent=True) or {}

    message = (data.get("message") or "").strip()
    product_id = data.get("product_id")
    if product_id is not None:
        try:
            product_id = int(product_id)
        except (TypeError, ValueError):
            product_id = None

    skin_profile = (user.get("skin_profile") if user else None) or (data.get("skin_profile") or "Combination")

    try:
        result = generate_beauty_advice(
            user_message=message,
            product_id=product_id,
            user_skin_profile=skin_profile,
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    rec_ids = [p["id"] for p in result["recommended_products"]]

    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO ai_chat_history (session_key, user_id, role, message, recommended_ids)
            VALUES (?, ?, 'user', ?, '[]')
            """,
            (owner_key, user_id, message[:800]),
        )
        conn.execute(
            """
            INSERT INTO ai_chat_history (session_key, user_id, role, message, recommended_ids)
            VALUES (?, ?, 'assistant', ?, ?)
            """,
            (owner_key, user_id, result["reply"], json.dumps(rec_ids)),
        )
        conn.commit()
    finally:
        conn.close()

    return jsonify(result)


@ai_bp.get("/history")
def ai_history():
    owner_key, _ = resolve_owner_key()
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, role, message, recommended_ids, created_at
            FROM ai_chat_history
            WHERE session_key = ?
            ORDER BY id ASC
            LIMIT 40
            """,
            (owner_key,),
        ).fetchall()

        history = []
        for r in rows:
            entry = row_to_dict(r)
            try:
                ids = json.loads(entry.get("recommended_ids") or "[]")
            except Exception:
                ids = []
            products = []
            if ids:
                placeholders = ",".join("?" for _ in ids)
                prod_rows = conn.execute(
                    f"SELECT * FROM products WHERE id IN ({placeholders})", ids
                ).fetchall()
                by_id = {p["id"]: row_to_dict(p) for p in prod_rows}
                products = [by_id[pid] for pid in ids if pid in by_id]
            entry["recommended_products"] = products
            history.append(entry)
    finally:
        conn.close()

    return jsonify({"history": history})


@ai_bp.delete("/history")
def clear_ai_history():
    owner_key, _ = resolve_owner_key()
    conn = get_connection()
    try:
        conn.execute("DELETE FROM ai_chat_history WHERE session_key = ?", (owner_key,))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"cleared": True})
