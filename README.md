# SmartCart AI — Beauty & Cosmetics E-Commerce Platform

A full-stack Beauty & Cosmetics e-commerce application powered by **Flask**, **SQLite**, **vanilla HTML/CSS/JS**, and a **database-grounded AI Beauty Concierge**.

## Key Features

- **264 Curated Beauty Products Across 12 Iconic Brands** (22 formulations per brand):
  - Fenty Beauty, Charlotte Tilbury, Rare Beauty, MAC Cosmetics, The Ordinary, Glossier, La Roche-Posay, NARS, Dior Beauty, CeraVe, Sol de Janeiro, and Laneige.
- **Full Search, Filtering & Sorting**:
  - Instant search across names, brands, ingredients, and concerns; multi-brand selection, category/skin-type/price/rating/deals filters, sorting, and pagination.
- **Bespoke Vector Product Artwork**:
  - Reliable local SVG product illustrations generated per category/shade/brand palette via `/api/products/<id>/image.svg`.
- **Shopping Bag, Wishlist & Checkout**:
  - Persistent SQLite cart and wishlist (with automatic guest-to-account merge on login), free-shipping progress bar, promo codes (`GLOW15`, `WELCOME10`, `LUXE20`), and transactional checkout with stock deduction.
- **User Accounts & Reviews**:
  - Sign up, sign in, skin profile tracking, verified customer reviews, and order history.
- **Executive Admin Dashboard**:
  - Live revenue/order/inventory KPIs, category & brand analytics charts, full product CRUD, order status management, and low-stock alerts.
- **AI Beauty Concierge (`Veloura AI`)**:
  - Connected directly to the live SQLite product catalog. Securely uses `GEMINI_API_KEY` or `OPENAI_API_KEY` from `.env` on the server if configured, with an intelligent built-in database advisory engine when offline.

## Project Structure

```text
SmartCart_AI/
├── .env.example
├── README.md
├── requirements.txt
├── backend/
│   ├── __init__.py
│   ├── app.py
│   ├── auth_utils.py
│   ├── database.py
│   ├── seed_data.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── ai.py
│   │   ├── auth.py
│   │   ├── cart.py
│   │   ├── orders.py
│   │   ├── products.py
│   │   └── wishlist.py
│   └── services/
│       ├── __init__.py
│       ├── ai_service.py
│       └── image_service.py
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
└── tests/
    └── test_app.py
```

## Quick Start

1. **Create and activate a virtual environment** (recommended):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
3. **Configure environment (optional for external LLM keys)**:
   ```powershell
   Copy-Item .env.example .env
   ```
4. **Run the application**:
   ```powershell
   python -m backend.app
   ```
5. Open your browser at: **http://127.0.0.1:5000**

## Demo Accounts

- **Customer:** `sophia@smartcart.ai` / `Beauty@2026`
- **Admin:** `admin@smartcart.ai` / `Admin@2026`

## Running Automated Tests

```powershell
pytest -v
```
