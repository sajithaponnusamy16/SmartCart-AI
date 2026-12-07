"""Shopping cart CRUD endpoints backed by SQLite."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.auth_utils import resolve_owner_key
from backend.database import get_connection, row_to_dict

cart_bp = Blueprint("cart", __name__, url_prefix="/api/cart")

FREE_SHIPPING_THRESHOLD = 50.0


def _build_cart_payload(conn, owner_key: str) -> dict:
    rows = conn.execute(
        """
        SELECT c.id AS cart_item_id, c.quantity, p.*
        FROM cart_items c
        JOIN products p ON p.id = c.product_id
        WHERE c.owner_key = ?
        ORDER BY c.id DESC
        """,
        (owner_key,),
    ).fetchall()

    items = []
    subtotal = 0.0
    original_subtotal = 0.0
    total_qty = 0

    for r in rows:
        item = row_to_dict(r)
        qty = int(item["quantity"])
        line_total = round(float(item["price"]) * qty, 2)
        line_original = round(float(item["original_price"]) * qty, 2)
        item["line_total"] = line_total
        items.append(item)
        subtotal += line_total
        original_subtotal += line_original
        total_qty += qty

    subtotal = round(subtotal, 2)
    savings = round(max(0.0, original_subtotal - subtotal), 2)
    shipping = 0.0 if (subtotal == 0 or subtotal >= FREE_SHIPPING_THRESHOLD) else 6.95
    return {
        "items": items,
        "count": total_qty,
        "subtotal": subtotal,
        "savings": savings,
        "estimated_shipping": shipping,
        "free_shipping_threshold": FREE_SHIPPING_THRESHOLD,
        "amount_to_free_shipping": round(max(0.0, FREE_SHIPPING_THRESHOLD - subtotal), 2),
    }


@cart_bp.get("")
def get_cart():
    owner_key, _ = resolve_owner_key()
    conn = get_connection()
    try:
        payload = _build_cart_payload(conn, owner_key)
    finally:
        conn.close()
    return jsonify(payload)


@cart_bp.post("")
def add_to_cart():
    owner_key, user_id = resolve_owner_key()
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    quantity = data.get("quantity", 1)

    try:
        product_id = int(product_id)
        quantity = int(quantity)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid product_id or quantity."}), 400

    if quantity < 1:
        return jsonify({"error": "Quantity must be at least 1."}), 400

    conn = get_connection()
    try:
        prod = conn.execute(
            "SELECT id, stock, name FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        if not prod:
            return jsonify({"error": "Product not found."}), 404
        if int(prod["stock"]) <= 0:
            return jsonify({"error": f"{prod['name']} is currently out of stock."}), 400

        existing = conn.execute(
            "SELECT id, quantity FROM cart_items WHERE owner_key = ? AND product_id = ?",
            (owner_key, product_id),
        ).fetchone()

        new_qty = min(int(prod["stock"]), (int(existing["quantity"]) if existing else 0) + quantity)
        if existing:
            conn.execute(
                "UPDATE cart_items SET quantity = ?, user_id = COALESCE(user_id, ?) WHERE id = ?",
                (new_qty, user_id, existing["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO cart_items (owner_key, user_id, product_id, quantity) VALUES (?, ?, ?, ?)",
                (owner_key, user_id, product_id, new_qty),
            )
        conn.commit()
        payload = _build_cart_payload(conn, owner_key)
    finally:
        conn.close()

    return jsonify(payload)


@cart_bp.put("/<int:product_id>")
def update_cart_quantity(product_id: int):
    owner_key, _ = resolve_owner_key()
    data = request.get_json(silent=True) or {}
    try:
        quantity = int(data.get("quantity", 1))
    except (TypeError, ValueError):
        return jsonify({"error": "Quantity must be an integer."}), 400

    conn = get_connection()
    try:
        if quantity <= 0:
            conn.execute(
                "DELETE FROM cart_items WHERE owner_key = ? AND product_id = ?",
                (owner_key, product_id),
            )
        else:
            prod = conn.execute("SELECT stock FROM products WHERE id = ?", (product_id,)).fetchone()
            if not prod:
                return jsonify({"error": "Product not found."}), 404
            capped_qty = min(int(prod["stock"]), quantity)
            conn.execute(
                "UPDATE cart_items SET quantity = ? WHERE owner_key = ? AND product_id = ?",
                (capped_qty, owner_key, product_id),
            )
        conn.commit()
        payload = _build_cart_payload(conn, owner_key)
    finally:
        conn.close()

    return jsonify(payload)


@cart_bp.delete("/<int:product_id>")
def remove_from_cart(product_id: int):
    owner_key, _ = resolve_owner_key()
    conn = get_connection()
    try:
        conn.execute(
            "DELETE FROM cart_items WHERE owner_key = ? AND product_id = ?",
            (owner_key, product_id),
        )
        conn.commit()
        payload = _build_cart_payload(conn, owner_key)
    finally:
        conn.close()
    return jsonify(payload)


@cart_bp.delete("")
def clear_cart():
    owner_key, _ = resolve_owner_key()
    conn = get_connection()
    try:
        conn.execute("DELETE FROM cart_items WHERE owner_key = ?", (owner_key,))
        conn.commit()
        payload = _build_cart_payload(conn, owner_key)
    finally:
        conn.close()
    return jsonify(payload)
