"""Checkout, promo validation, and customer order history endpoints."""

from __future__ import annotations

import random
import string
from datetime import datetime

from flask import Blueprint, jsonify, request

from backend.auth_utils import get_current_user, require_auth, resolve_owner_key
from backend.database import get_connection, row_to_dict

orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")

PROMO_CODES = {
    "GLOW15": 0.15,
    "WELCOME10": 0.10,
    "LUXE20": 0.20,
}

FREE_SHIPPING_THRESHOLD = 50.0


def _generate_order_number() -> str:
    suffix = "".join(random.choices(string.digits, k=4))
    return f"SC-{datetime.utcnow().strftime('%Y%m%d')}-{suffix}"


@orders_bp.post("/validate-promo")
def validate_promo():
    data = request.get_json(silent=True) or {}
    code = (data.get("code") or "").strip().upper()
    if code not in PROMO_CODES:
        return jsonify({"valid": False, "error": "Invalid promo code. Try GLOW15, WELCOME10, or LUXE20."}), 400
    rate = PROMO_CODES[code]
    return jsonify({"valid": True, "code": code, "discount_rate": rate, "percent": int(rate * 100)})


@orders_bp.post("")
def create_order():
    owner_key, user_id = resolve_owner_key()
    data = request.get_json(silent=True) or {}

    customer_name = (data.get("customer_name") or "").strip()
    customer_email = (data.get("customer_email") or "").strip()
    shipping_address = (data.get("shipping_address") or "").strip()
    city = (data.get("city") or "").strip()
    postal_code = (data.get("postal_code") or "").strip()
    country = (data.get("country") or "United States").strip()
    payment_method = (data.get("payment_method") or "Credit Card").strip()
    shipping_method = (data.get("shipping_method") or "Standard").strip()
    promo_code = (data.get("promo_code") or "").strip().upper()

    if not all([customer_name, customer_email, shipping_address, city, postal_code]):
        return jsonify({"error": "Please fill in all required shipping and contact fields."}), 400

    conn = get_connection()
    try:
        cart_rows = conn.execute(
            """
            SELECT c.quantity, p.id AS product_id, p.name, p.brand, p.price, p.stock, p.image_url
            FROM cart_items c
            JOIN products p ON p.id = c.product_id
            WHERE c.owner_key = ?
            """,
            (owner_key,),
        ).fetchall()

        if not cart_rows:
            return jsonify({"error": "Your shopping bag is empty."}), 400

        for item in cart_rows:
            if int(item["stock"]) < int(item["quantity"]):
                return jsonify(
                    {
                        "error": f"Insufficient stock for {item['name']} (only {item['stock']} remaining)."
                    }
                ), 400

        subtotal = round(sum(float(r["price"]) * int(r["quantity"]) for r in cart_rows), 2)
        discount_rate = PROMO_CODES.get(promo_code, 0.0)
        discount_amount = round(subtotal * discount_rate, 2)
        discounted_subtotal = max(0.0, subtotal - discount_amount)

        if shipping_method.lower() == "express":
            shipping_cost = 14.95
        else:
            shipping_cost = 0.0 if discounted_subtotal >= FREE_SHIPPING_THRESHOLD else 6.95

        total = round(discounted_subtotal + shipping_cost, 2)
        order_number = _generate_order_number()

        cursor = conn.execute(
            """
            INSERT INTO orders (
                order_number, user_id, customer_name, customer_email, shipping_address,
                city, postal_code, country, payment_method, shipping_method, promo_code,
                subtotal, discount_amount, shipping_cost, total, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Processing')
            """,
            (
                order_number,
                user_id,
                customer_name,
                customer_email,
                shipping_address,
                city,
                postal_code,
                country,
                payment_method,
                shipping_method,
                promo_code if discount_rate > 0 else "",
                subtotal,
                discount_amount,
                shipping_cost,
                total,
            ),
        )
        order_id = int(cursor.lastrowid)

        for item in cart_rows:
            conn.execute(
                """
                INSERT INTO order_items (
                    order_id, product_id, product_name, brand, price, quantity, image_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    item["product_id"],
                    item["name"],
                    item["brand"],
                    item["price"],
                    item["quantity"],
                    item["image_url"],
                ),
            )
            conn.execute(
                "UPDATE products SET stock = MAX(0, stock - ?) WHERE id = ?",
                (item["quantity"], item["product_id"]),
            )

        conn.execute("DELETE FROM cart_items WHERE owner_key = ?", (owner_key,))
        conn.commit()

        order = row_to_dict(conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone())
        items = [
            row_to_dict(r)
            for r in conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,)).fetchall()
        ]
        order["items"] = items
    finally:
        conn.close()

    return jsonify({"order": order}), 201


@orders_bp.get("/my")
@require_auth
def my_orders():
    user = get_current_user()
    conn = get_connection()
    try:
        order_rows = conn.execute(
            "SELECT * FROM orders WHERE user_id = ? OR LOWER(customer_email) = LOWER(?) ORDER BY id DESC",
            (user["id"], user["email"]),
        ).fetchall()
        orders = []
        for o in order_rows:
            od = row_to_dict(o)
            od["items"] = [
                row_to_dict(ir)
                for ir in conn.execute(
                    "SELECT * FROM order_items WHERE order_id = ?", (od["id"],)
                ).fetchall()
            ]
            orders.append(od)
    finally:
        conn.close()
    return jsonify({"orders": orders})
