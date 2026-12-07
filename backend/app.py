"""Flask application entry point for SmartCart AI Beauty & Cosmetics."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, send_from_directory

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.database import get_connection, init_db  # noqa: E402
from backend.routes.admin import admin_bp  # noqa: E402
from backend.routes.ai import ai_bp  # noqa: E402
from backend.routes.auth import auth_bp  # noqa: E402
from backend.routes.cart import cart_bp  # noqa: E402
from backend.routes.orders import orders_bp  # noqa: E402
from backend.routes.products import products_bp  # noqa: E402
from backend.routes.wishlist import wishlist_bp  # noqa: E402


def create_app() -> Flask:
    """Create and configure the SmartCart AI Flask application."""
    # Load environment variables securely from .env if present
    load_dotenv(BASE_DIR / ".env")

    app = Flask(
        __name__,
        static_folder=str(FRONTEND_DIR),
        static_url_path="",
    )
    app.config["JSON_SORT_KEYS"] = False

    init_db()

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(wishlist_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ai_bp)

    @app.after_request
    def add_cors_and_security_headers(response):
        response.headers.setdefault("Access-Control-Allow-Origin", "*")
        response.headers.setdefault(
            "Access-Control-Allow-Headers", "Content-Type, Authorization, X-Session-Id"
        )
        response.headers.setdefault(
            "Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS"
        )
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        return response

    @app.get("/api/health")
    def health():
        conn = get_connection()
        try:
            row = conn.execute(
                "SELECT COUNT(*) AS total_products, COUNT(DISTINCT brand) AS total_brands FROM products"
            ).fetchone()
        finally:
            conn.close()
        return jsonify(
            {
                "status": "ok",
                "service": "SmartCart AI Beauty & Cosmetics",
                "total_products": int(row["total_products"]),
                "total_brands": int(row["total_brands"]),
                "ai_external_enabled": bool(
                    os.getenv("GEMINI_API_KEY", "").strip()
                    or os.getenv("OPENAI_API_KEY", "").strip()
                ),
            }
        )

    @app.get("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.errorhandler(404)
    def handle_404(err):
        return jsonify({"error": "Resource not found."}), 404

    return app


app = create_app()

if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "true").lower() in ("1", "true", "yes")
    app.run(host=host, port=port, debug=debug)
