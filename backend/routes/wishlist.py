"""Wishlist CRUD endpoints backed by SQLite."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.auth_utils import resolve_owner_key
from backend.database import get_connection, row_to_dict

wishlist_bp = Blueprint("wishlist", __name__, url_prefix="/api/wishlist")


def _get_wishlist_items(conn, owner_key: str) -> list[dict]:
    rows = conn.execute(
        """
        SELECT w.id AS wishlist_item_id, p.*
        FROM wishlist_items w
        JOIN products p ON p.id = w.product_id
        WHERE w.owner_key = ?
        ORDER BY w.id DESC
        """,
        (owner_key,),
    ).fetchall()
    return [d for r in rows if (d := row_to_dict(r)) is not None]


@wishlist_bp.get("")
def get_wishlist():
    owner_key, _ = resolve_owner_key()
    conn = get_connection()
    try:
        items = _get_wishlist_items(conn, owner_key)
    finally:
        conn.close()
    return jsonify({"items": items, "count": len(items), "ids": [i["id"] for i in items]})


@wishlist_bp.post("/toggle")
def toggle_wishlist():
    owner_key, user_id = resolve_owner_key()
    data = request.get_json(silent=True) or {}
    raw_product_id = data.get("product_id")
    if raw_product_id is None:
        return jsonify({"error": "Valid product_id is required."}), 400
    try:
        product_id = int(raw_product_id)
    except (TypeError, ValueError):
        return jsonify({"error": "Valid product_id is required."}), 400

    conn = get_connection()
    try:
        prod = conn.execute("SELECT id FROM products WHERE id = ?", (product_id,)).fetchone()
        if not prod:
            return jsonify({"error": "Product not found."}), 404

        existing = conn.execute(
            "SELECT id FROM wishlist_items WHERE owner_key = ? AND product_id = ?",
            (owner_key, product_id),
        ).fetchone()

        if existing:
            conn.execute("DELETE FROM wishlist_items WHERE id = ?", (existing["id"],))
            wishlisted = False
        else:
            conn.execute(
                "INSERT INTO wishlist_items (owner_key, user_id, product_id) VALUES (?, ?, ?)",
                (owner_key, user_id, product_id),
            )
            wishlisted = True
        conn.commit()
        items = _get_wishlist_items(conn, owner_key)
    finally:
        conn.close()

    return jsonify(
        {
            "wishlisted": wishlisted,
            "items": items,
            "count": len(items),
            "ids": [i["id"] for i in items],
        }
    )


@wishlist_bp.delete("/<int:product_id>")
def remove_wishlist_item(product_id: int):
    owner_key, _ = resolve_owner_key()
    conn = get_connection()
    try:
        conn.execute(
            "DELETE FROM wishlist_items WHERE owner_key = ? AND product_id = ?",
            (owner_key, product_id),
        )
        conn.commit()
        items = _get_wishlist_items(conn, owner_key)
    finally:
        conn.close()
    return jsonify({"items": items, "count": len(items), "ids": [i["id"] for i in items]})
