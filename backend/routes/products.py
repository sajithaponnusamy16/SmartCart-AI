"""Product catalog, metadata, reviews, and SVG product image endpoints."""

from __future__ import annotations

from flask import Blueprint, Response, jsonify, request

from backend.auth_utils import get_current_user, require_auth
from backend.database import get_connection, row_to_dict
from backend.services.image_service import render_product_svg

products_bp = Blueprint("products", __name__, url_prefix="/api/products")

SORT_MAP = {
    "featured": "is_featured DESC, is_bestseller DESC, rating DESC, id ASC",
    "price_asc": "price ASC, id ASC",
    "price_desc": "price DESC, id ASC",
    "rating_desc": "rating DESC, review_count DESC, id ASC",
    "discount_desc": "discount_percent DESC, rating DESC, id ASC",
    "newest": "id DESC",
}


@products_bp.get("")
def list_products():
    q = (request.args.get("q") or "").strip()
    brand_param = (request.args.get("brand") or "").strip()
    category = (request.args.get("category") or "").strip()
    subcategory = (request.args.get("subcategory") or "").strip()
    skin_type = (request.args.get("skin_type") or "").strip()
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    min_rating = request.args.get("min_rating", type=float)
    on_sale = request.args.get("on_sale", "").lower() in ("1", "true", "yes")
    sort_key = request.args.get("sort", "featured")
    page = max(1, request.args.get("page", default=1, type=int))
    per_page = min(60, max(1, request.args.get("per_page", default=24, type=int)))

    where_clauses = ["1=1"]
    params: list = []

    if q:
        like = f"%{q}%"
        where_clauses.append(
            "(name LIKE ? OR brand LIKE ? OR category LIKE ? OR subcategory LIKE ? "
            "OR description LIKE ? OR ingredients LIKE ? OR concerns LIKE ?)"
        )
        params.extend([like] * 7)

    if brand_param:
        brands = [b.strip() for b in brand_param.split(",") if b.strip()]
        if brands:
            placeholders = ",".join("?" for _ in brands)
            where_clauses.append(f"brand IN ({placeholders})")
            params.extend(brands)

    if category:
        where_clauses.append("LOWER(category) = LOWER(?)")
        params.append(category)

    if subcategory:
        where_clauses.append("LOWER(subcategory) = LOWER(?)")
        params.append(subcategory)

    if skin_type:
        where_clauses.append("(LOWER(skin_type) LIKE LOWER(?) OR LOWER(skin_type) = 'all')")
        params.append(f"%{skin_type}%")

    if min_price is not None:
        where_clauses.append("price >= ?")
        params.append(min_price)

    if max_price is not None:
        where_clauses.append("price <= ?")
        params.append(max_price)

    if min_rating is not None:
        where_clauses.append("rating >= ?")
        params.append(min_rating)

    if on_sale:
        where_clauses.append("discount_percent > 0")

    where_sql = " AND ".join(where_clauses)
    order_sql = SORT_MAP.get(sort_key, SORT_MAP["featured"])
    offset = (page - 1) * per_page

    conn = get_connection()
    try:
        total = conn.execute(
            f"SELECT COUNT(*) FROM products WHERE {where_sql}", params
        ).fetchone()[0]
        rows = conn.execute(
            f"""
            SELECT * FROM products
            WHERE {where_sql}
            ORDER BY {order_sql}
            LIMIT ? OFFSET ?
            """,
            [*params, per_page, offset],
        ).fetchall()
        products = [row_to_dict(r) for r in rows]
    finally:
        conn.close()

    total_pages = max(1, (total + per_page - 1) // per_page)
    return jsonify(
        {
            "products": products,
            "pagination": {
                "total": total,
                "page": page,
                "per_page": per_page,
                "total_pages": total_pages,
            },
        }
    )


@products_bp.get("/meta")
def catalog_metadata():
    """Return brands with counts, categories, subcategories, skin types, and price bounds."""
    conn = get_connection()
    try:
        brand_rows = conn.execute(
            """
            SELECT brand, COUNT(*) AS count, MIN(accent_color) AS accent_color
            FROM products
            GROUP BY brand
            ORDER BY brand ASC
            """
        ).fetchall()
        cat_rows = conn.execute(
            """
            SELECT category, COUNT(*) AS count
            FROM products
            GROUP BY category
            ORDER BY count DESC, category ASC
            """
        ).fetchall()
        sub_rows = conn.execute(
            """
            SELECT DISTINCT subcategory
            FROM products
            ORDER BY subcategory ASC
            """
        ).fetchall()
        bounds = conn.execute(
            "SELECT MIN(price) AS min_price, MAX(price) AS max_price, COUNT(*) AS total_products FROM products"
        ).fetchone()
    finally:
        conn.close()

    return jsonify(
        {
            "brands": [row_to_dict(r) for r in brand_rows],
            "categories": [row_to_dict(r) for r in cat_rows],
            "subcategories": [r["subcategory"] for r in sub_rows],
            "skin_types": ["All", "Dry", "Oily", "Combination", "Sensitive", "Acne-Prone", "Mature"],
            "price_range": {
                "min": round(float(bounds["min_price"] or 0), 2),
                "max": round(float(bounds["max_price"] or 500), 2),
            },
            "total_products": int(bounds["total_products"] or 0),
        }
    )


@products_bp.get("/<int:product_id>")
def get_product(product_id: int):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        if not row:
            return jsonify({"error": "Product not found."}), 404
        product = row_to_dict(row)

        review_rows = conn.execute(
            """
            SELECT id, product_id, author_name, rating, title, comment, created_at
            FROM reviews
            WHERE product_id = ?
            ORDER BY id DESC
            LIMIT 20
            """,
            (product_id,),
        ).fetchall()

        related_rows = conn.execute(
            """
            SELECT * FROM products
            WHERE id != ? AND (brand = ? OR subcategory = ?)
            ORDER BY CASE WHEN brand = ? THEN 0 ELSE 1 END, rating DESC
            LIMIT 4
            """,
            (product_id, product["brand"], product["subcategory"], product["brand"]),
        ).fetchall()
    finally:
        conn.close()

    return jsonify(
        {
            "product": product,
            "reviews": [row_to_dict(r) for r in review_rows],
            "related": [row_to_dict(r) for r in related_rows],
        }
    )


@products_bp.post("/<int:product_id>/reviews")
@require_auth
def add_review(product_id: int):
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    rating = data.get("rating")
    title = (data.get("title") or "").strip()
    comment = (data.get("comment") or "").strip()

    try:
        rating_int = int(rating)
    except (TypeError, ValueError):
        return jsonify({"error": "Rating must be an integer between 1 and 5."}), 400

    if rating_int < 1 or rating_int > 5:
        return jsonify({"error": "Rating must be between 1 and 5."}), 400
    if len(title) < 2 or len(comment) < 4:
        return jsonify({"error": "Please enter a short review title and comment."}), 400

    conn = get_connection()
    try:
        product = conn.execute("SELECT id, rating, review_count FROM products WHERE id = ?", (product_id,)).fetchone()
        if not product:
            return jsonify({"error": "Product not found."}), 404

        cursor = conn.execute(
            """
            INSERT INTO reviews (product_id, user_id, author_name, rating, title, comment)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (product_id, user["id"], user["name"], rating_int, title[:100], comment[:800]),
        )
        new_count = int(product["review_count"]) + 1
        updated_rating = round(
            (float(product["rating"]) * int(product["review_count"]) + rating_int) / new_count,
            1,
        )
        conn.execute(
            "UPDATE products SET rating = ?, review_count = ? WHERE id = ?",
            (updated_rating, new_count, product_id),
        )
        conn.commit()
        review = row_to_dict(
            conn.execute("SELECT * FROM reviews WHERE id = ?", (cursor.lastrowid,)).fetchone()
        )
    finally:
        conn.close()

    return jsonify({"review": review, "rating": updated_rating, "review_count": new_count}), 201


@products_bp.get("/<int:product_id>/image.svg")
def product_image(product_id: int):
    """Serve crisp vector beauty product artwork for each product."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT brand, name, subcategory, accent_color, shade_or_size FROM products WHERE id = ?",
            (product_id,),
        ).fetchone()
    finally:
        conn.close()

    if not row:
        svg = render_product_svg(
            brand="SmartCart AI",
            name="Beauty Item",
            subcategory="Serum",
            accent_color="#B84A62",
        )
    else:
        svg = render_product_svg(
            brand=row["brand"],
            name=row["name"],
            subcategory=row["subcategory"],
            accent_color=row["accent_color"],
            shade_or_size=row["shade_or_size"],
        )

    return Response(
        svg,
        mimetype="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )
