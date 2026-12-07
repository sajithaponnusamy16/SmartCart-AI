"""Admin Dashboard analytics, product CRUD, and order status management endpoints."""

from __future__ import annotations

from flask import Blueprint, jsonify, request

from backend.auth_utils import require_admin
from backend.database import get_connection, row_to_dict

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")

VALID_STATUSES = {"Pending", "Processing", "Shipped", "Delivered", "Cancelled"}


@admin_bp.get("/dashboard")
@require_admin
def dashboard_overview():
    conn = get_connection()
    try:
        kpis = conn.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM products) AS total_products,
                (SELECT COUNT(DISTINCT brand) FROM products) AS total_brands,
                (SELECT COUNT(*) FROM products WHERE stock <= 10) AS low_stock_count,
                (SELECT ROUND(AVG(rating), 2) FROM products) AS avg_rating,
                (SELECT COUNT(*) FROM orders WHERE status != 'Cancelled') AS total_orders,
                (SELECT ROUND(COALESCE(SUM(total), 0), 2) FROM orders WHERE status != 'Cancelled') AS total_revenue,
                (SELECT COUNT(*) FROM users) AS total_users
            """
        ).fetchone()

        category_stats = [
            row_to_dict(r)
            for r in conn.execute(
                """
                SELECT category, COUNT(*) AS product_count, ROUND(AVG(price), 2) AS avg_price,
                       SUM(stock) AS total_stock
                FROM products
                GROUP BY category
                ORDER BY product_count DESC
                """
            ).fetchall()
        ]

        brand_stats = [
            row_to_dict(r)
            for r in conn.execute(
                """
                SELECT brand, COUNT(*) AS product_count, ROUND(AVG(rating), 2) AS avg_rating,
                       ROUND(AVG(price), 2) AS avg_price, SUM(stock) AS total_stock
                FROM products
                GROUP BY brand
                ORDER BY product_count DESC, brand ASC
                """
            ).fetchall()
        ]

        low_stock_products = [
            row_to_dict(r)
            for r in conn.execute(
                "SELECT id, sku, name, brand, category, price, stock FROM products WHERE stock <= 10 ORDER BY stock ASC LIMIT 12"
            ).fetchall()
        ]

        recent_orders = []
        for o in conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 25").fetchall():
            od = row_to_dict(o)
            od["item_count"] = conn.execute(
                "SELECT COALESCE(SUM(quantity), 0) FROM order_items WHERE order_id = ?",
                (od["id"],),
            ).fetchone()[0]
            recent_orders.append(od)

        users = [
            row_to_dict(r)
            for r in conn.execute(
                "SELECT id, name, email, role, skin_profile, created_at FROM users ORDER BY id DESC"
            ).fetchall()
        ]
    finally:
        conn.close()

    return jsonify(
        {
            "kpis": row_to_dict(kpis),
            "category_stats": category_stats,
            "brand_stats": brand_stats,
            "low_stock_products": low_stock_products,
            "orders": recent_orders,
            "users": users,
        }
    )


@admin_bp.post("/products")
@require_admin
def create_product():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    brand = (data.get("brand") or "").strip()
    category = (data.get("category") or "Skincare").strip()
    subcategory = (data.get("subcategory") or "Serum").strip()
    description = (data.get("description") or f"Signature {subcategory.lower()} by {brand}.").strip()
    ingredients = (data.get("ingredients") or "Hyaluronic Acid, Niacinamide").strip()
    skin_type = (data.get("skin_type") or "All").strip()
    concerns = (data.get("concerns") or "Daily Glow").strip()
    shade_or_size = (data.get("shade_or_size") or "30 ml").strip()
    accent_color = (data.get("accent_color") or "#B84A62").strip()

    try:
        original_price = float(data.get("original_price", 0))
        discount_percent = max(0, min(80, int(data.get("discount_percent", 0))))
        stock = max(0, int(data.get("stock", 25)))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid numeric fields for price, discount, or stock."}), 400

    if not name or not brand or original_price <= 0:
        return jsonify({"error": "Product name, brand, and positive price are required."}), 400

    sale_price = round(original_price * (1 - discount_percent / 100.0), 2)

    conn = get_connection()
    try:
        next_num = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM products").fetchone()[0]
        sku = (data.get("sku") or f"SC-ADM-{next_num:04d}").strip()
        cursor = conn.execute(
            """
            INSERT INTO products (
                sku, name, brand, category, subcategory, description, ingredients,
                skin_type, concerns, shade_or_size, original_price, discount_percent,
                price, rating, review_count, stock, image_url, accent_color,
                is_bestseller, is_featured
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 4.8, 12, ?, ?, ?, ?, ?)
            """,
            (
                sku,
                name,
                brand,
                category,
                subcategory,
                description,
                ingredients,
                skin_type,
                concerns,
                shade_or_size,
                round(original_price, 2),
                discount_percent,
                sale_price,
                stock,
                f"/api/products/{next_num}/image.svg",
                accent_color,
                1 if data.get("is_bestseller") else 0,
                1 if data.get("is_featured") else 0,
            ),
        )
        new_id = int(cursor.lastrowid)
        conn.execute(
            "UPDATE products SET image_url = ? WHERE id = ?",
            (f"/api/products/{new_id}/image.svg", new_id),
        )
        conn.commit()
        product = row_to_dict(conn.execute("SELECT * FROM products WHERE id = ?", (new_id,)).fetchone())
    finally:
        conn.close()

    return jsonify({"product": product}), 201


@admin_bp.put("/products/<int:product_id>")
@require_admin
def update_product(product_id: int):
    data = request.get_json(silent=True) or {}
    conn = get_connection()
    try:
        existing = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        if not existing:
            return jsonify({"error": "Product not found."}), 404

        name = (data.get("name") or existing["name"]).strip()
        brand = (data.get("brand") or existing["brand"]).strip()
        category = (data.get("category") or existing["category"]).strip()
        subcategory = (data.get("subcategory") or existing["subcategory"]).strip()
        description = (data.get("description") or existing["description"]).strip()
        original_price = float(data.get("original_price", existing["original_price"]))
        discount_percent = max(0, min(80, int(data.get("discount_percent", existing["discount_percent"]))))
        stock = max(0, int(data.get("stock", existing["stock"])))
        price = round(original_price * (1 - discount_percent / 100.0), 2)

        conn.execute(
            """
            UPDATE products
            SET name = ?, brand = ?, category = ?, subcategory = ?, description = ?,
                original_price = ?, discount_percent = ?, price = ?, stock = ?
            WHERE id = ?
            """,
            (
                name,
                brand,
                category,
                subcategory,
                description,
                round(original_price, 2),
                discount_percent,
                price,
                stock,
                product_id,
            ),
        )
        conn.commit()
        product = row_to_dict(conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone())
    finally:
        conn.close()

    return jsonify({"product": product})


@admin_bp.delete("/products/<int:product_id>")
@require_admin
def delete_product(product_id: int):
    conn = get_connection()
    try:
        res = conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        if res.rowcount == 0:
            return jsonify({"error": "Product not found."}), 404
    finally:
        conn.close()
    return jsonify({"deleted": True, "id": product_id})


@admin_bp.patch("/orders/<int:order_id>/status")
@require_admin
def update_order_status(order_id: int):
    data = request.get_json(silent=True) or {}
    status = (data.get("status") or "").strip()
    if status not in VALID_STATUSES:
        return jsonify({"error": f"Invalid status. Must be one of: {', '.join(sorted(VALID_STATUSES))}."}), 400

    conn = get_connection()
    try:
        res = conn.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        conn.commit()
        if res.rowcount == 0:
            return jsonify({"error": "Order not found."}), 404
        order = row_to_dict(conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone())
    finally:
        conn.close()

    return jsonify({"order": order})
