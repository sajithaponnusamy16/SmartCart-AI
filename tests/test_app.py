"""End-to-end API tests for SmartCart AI Beauty & Cosmetics."""

from __future__ import annotations

import os
import tempfile

import pytest


@pytest.fixture()
def client(tmp_path):
    db_file = tmp_path / "test_smartcart.db"
    os.environ["DATABASE_PATH"] = str(db_file)
    os.environ["SECRET_KEY"] = "test-secret-key"

    from backend.app import create_app

    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_catalog_has_240_plus_products_and_12_brands(client):
    res = client.get("/api/products/meta")
    assert res.status_code == 200
    data = res.get_json()
    assert data["total_products"] == 264
    assert len(data["brands"]) == 12
    for brand_info in data["brands"]:
        assert brand_info["count"] >= 20


def test_product_search_filter_sort_and_svg(client):
    res = client.get("/api/products?brand=Fenty+Beauty&category=Makeup&sort=price_asc&per_page=10")
    assert res.status_code == 200
    body = res.get_json()
    assert len(body["products"]) > 0
    prices = [p["price"] for p in body["products"]]
    assert prices == sorted(prices)
    assert all(p["brand"] == "Fenty Beauty" and p["category"] == "Makeup" for p in body["products"])

    first_id = body["products"][0]["id"]
    img_res = client.get(f"/api/products/{first_id}/image.svg")
    assert img_res.status_code == 200
    assert b"<svg" in img_res.data


def test_auth_cart_wishlist_checkout_and_reviews(client):
    # Guest session cart & wishlist
    headers = {"X-Session-Id": "pytest-guest-1"}
    add_res = client.post("/api/cart", json={"product_id": 1, "quantity": 2}, headers=headers)
    assert add_res.status_code == 200
    assert add_res.get_json()["count"] == 2

    wish_res = client.post("/api/wishlist/toggle", json={"product_id": 2}, headers=headers)
    assert wish_res.status_code == 200
    assert wish_res.get_json()["wishlisted"] is True

    # Register new user -> merges guest cart & wishlist
    reg_res = client.post(
        "/api/auth/register",
        json={
            "name": "Elena Rostova",
            "email": "elena@example.com",
            "password": "Password123",
            "skin_profile": "Dry",
        },
        headers=headers,
    )
    assert reg_res.status_code == 201
    token = reg_res.get_json()["token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    cart_res = client.get("/api/cart", headers=auth_headers)
    assert cart_res.status_code == 200
    assert cart_res.get_json()["count"] == 2

    # Post review
    rev_res = client.post(
        "/api/products/1/reviews",
        json={"rating": 5, "title": "Amazing finish", "comment": "Smooth and long-lasting."},
        headers=auth_headers,
    )
    assert rev_res.status_code == 201

    # Validate promo and checkout
    promo_res = client.post("/api/orders/validate-promo", json={"code": "GLOW15"})
    assert promo_res.status_code == 200
    assert promo_res.get_json()["percent"] == 15

    order_res = client.post(
        "/api/orders",
        json={
            "customer_name": "Elena Rostova",
            "customer_email": "elena@example.com",
            "shipping_address": "100 Fifth Ave",
            "city": "New York",
            "postal_code": "10011",
            "promo_code": "GLOW15",
        },
        headers=auth_headers,
    )
    assert order_res.status_code == 201
    order = order_res.get_json()["order"]
    assert order["discount_amount"] > 0

    # Cart cleared after checkout
    after_cart = client.get("/api/cart", headers=auth_headers).get_json()
    assert after_cart["count"] == 0


def test_admin_dashboard_and_crud(client):
    # Non-admin blocked
    assert client.get("/api/admin/dashboard").status_code == 401

    login = client.post(
        "/api/auth/login",
        json={"email": "admin@smartcart.ai", "password": "Admin@2026"},
    )
    assert login.status_code == 200
    token = login.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    dash = client.get("/api/admin/dashboard", headers=headers)
    assert dash.status_code == 200
    assert dash.get_json()["kpis"]["total_products"] == 264

    created = client.post(
        "/api/admin/products",
        json={
            "name": "Test Radiance Serum",
            "brand": "Laneige",
            "category": "Skincare",
            "subcategory": "Serum",
            "original_price": 50.0,
            "discount_percent": 10,
            "stock": 15,
        },
        headers=headers,
    )
    assert created.status_code == 201
    pid = created.get_json()["product"]["id"]

    updated = client.put(
        f"/api/admin/products/{pid}",
        json={"stock": 40, "discount_percent": 20},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.get_json()["product"]["price"] == 40.0

    deleted = client.delete(f"/api/admin/products/{pid}", headers=headers)
    assert deleted.status_code == 200


def test_ai_beauty_assistant_and_frontend_html(client):
    ai_res = client.post(
        "/api/ai/chat",
        json={"message": "Build a hydrating routine for dry skin under $90"},
        headers={"X-Session-Id": "ai-test-session"},
    )
    assert ai_res.status_code == 200
    data = ai_res.get_json()
    assert len(data["recommended_products"]) >= 1
    assert data["reply"]

    html_res = client.get("/")
    assert html_res.status_code == 200
    assert b"SmartCart" in html_res.data
