"""AI Beauty Assistant service grounded in the live SQLite product catalog.

Supports optional secure server-side Gemini or OpenAI API enhancement when
GEMINI_API_KEY or OPENAI_API_KEY is configured in `.env`, while providing a
complete deterministic database-grounded beauty advisor engine out of the box.
"""

from __future__ import annotations

import os
import re
from typing import Any

import requests

from backend.database import get_connection, row_to_dict

KNOWN_BRANDS = [
    "Fenty Beauty",
    "Charlotte Tilbury",
    "Rare Beauty",
    "MAC Cosmetics",
    "The Ordinary",
    "Glossier",
    "La Roche-Posay",
    "NARS",
    "Dior Beauty",
    "CeraVe",
    "Sol de Janeiro",
    "Laneige",
]

SKIN_KEYWORDS = {
    "oily": ["oily", "shine", "sebum", "matte", "pore"],
    "dry": ["dry", "flaky", "dehydrated", "moisture", "hydrat", "barrier", "winter"],
    "sensitive": ["sensitive", "redness", "calming", "sooth", "gentle", "fragrance-free", "eczema"],
    "acne-prone": ["acne", "blemish", "breakout", "pimple", "salicylic", "congestion", "blackhead"],
    "combination": ["combination", "combo", "t-zone"],
    "mature": ["anti-aging", "wrinkle", "fine line", "retinol", "firm", "peptide", "collagen"],
}

CATEGORY_HINTS = {
    "Skincare": ["skincare", "skin care", "routine", "serum", "cleanser", "moisturizer", "cream", "sunscreen", "spf", "toner", "eye cream", "exfoliant", "acne", "hydration", "retinol", "niacinamide", "vitamin c"],
    "Makeup": ["makeup", "foundation", "concealer", "blush", "lipstick", "lip gloss", "lip oil", "mascara", "eyeshadow", "highlighter", "bronzer", "powder", "primer", "setting spray", "brow"],
    "Fragrance": ["fragrance", "perfume", "parfum", "scent", "mist", "smell", "cologne"],
    "Hair & Body": ["body", "hair", "lip balm", "lip mask", "scrub", "shampoo", "lotion", "butter"],
}

SUBCATEGORY_HINTS = [
    "serum", "cleanser", "moisturizer", "sunscreen", "toner", "eye cream", "exfoliant",
    "foundation", "concealer", "blush", "lipstick", "lip gloss", "mascara", "eyeshadow",
    "highlighter", "bronzer", "powder", "primer", "setting spray", "brow",
    "eau de parfum", "body mist", "body cream", "hair oil", "lip mask", "lip balm",
]


def _extract_constraints(message: str) -> dict[str, Any]:
    """Parse user message for budget, brands, categories, skin types, and keywords."""
    text = message.lower()

    # Budget parsing: "under $50", "below 30", "max $80"
    budget = None
    budget_match = re.search(r"(?:under|below|less than|max|budget(?:\s+of)?)\s*\$?\s*(\d+(?:\.\d+)?)", text)
    if budget_match:
        budget = float(budget_match.group(1))

    matched_brands = [b for b in KNOWN_BRANDS if b.lower() in text or b.lower().split()[0] in text]
    # Avoid false positive for "the" from "The Ordinary"
    if "the ordinary" in text or "ordinary" in text:
        if "The Ordinary" not in matched_brands:
            matched_brands.append("The Ordinary")
    elif "The Ordinary" in matched_brands and "ordinary" not in text:
        matched_brands.remove("The Ordinary")

    matched_skins = [
        skin for skin, kws in SKIN_KEYWORDS.items() if any(kw in text for kw in kws)
    ]

    matched_categories = [
        cat for cat, kws in CATEGORY_HINTS.items() if any(kw in text for kw in kws)
    ]

    matched_subcats = [sub for sub in SUBCATEGORY_HINTS if sub in text]

    on_sale_only = any(w in text for w in ("sale", "discount", "deal", "promo", "offer", "save"))
    bestseller_only = any(w in text for w in ("best", "bestseller", "top", "popular", "favorite", "holy grail"))

    stop_words = {
        "the", "and", "for", "with", "under", "below", "best", "good", "what", "which",
        "recommend", "suggest", "show", "find", "need", "want", "looking", "help",
        "skin", "product", "products", "routine", "build", "create", "please", "can",
        "you", "about", "compare", "some", "my", "this", "that", "from", "are", "have",
    }
    raw_tokens = re.findall(r"[a-z0-9]+", text)
    keywords = [t for t in raw_tokens if len(t) >= 3 and t not in stop_words and not t.isdigit()]

    return {
        "budget": budget,
        "brands": matched_brands,
        "skins": matched_skins,
        "categories": matched_categories,
        "subcategories": matched_subcats,
        "on_sale_only": on_sale_only,
        "bestseller_only": bestseller_only,
        "keywords": keywords[:8],
    }


def query_relevant_products(message: str, product_id: int | None = None, limit: int = 5) -> list[dict[str, Any]]:
    """Query SQLite catalog and score real products matching the user's beauty query."""
    constraints = _extract_constraints(message)
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM products WHERE stock > 0").fetchall()
        all_products = [row_to_dict(r) for r in rows if r is not None]
    finally:
        conn.close()

    focused_product = None
    if product_id is not None:
        focused_product = next((p for p in all_products if p["id"] == product_id), None)

    scored: list[tuple[float, dict[str, Any]]] = []
    for prod in all_products:
        score = 0.0
        haystack = " ".join(
            [
                prod["name"],
                prod["brand"],
                prod["category"],
                prod["subcategory"],
                prod["description"],
                prod["ingredients"],
                prod["skin_type"],
                prod["concerns"],
            ]
        ).lower()

        if focused_product and prod["id"] == focused_product["id"]:
            score += 25.0

        if constraints["brands"]:
            if prod["brand"] in constraints["brands"]:
                score += 12.0
            else:
                score -= 2.0

        if constraints["categories"]:
            if prod["category"] in constraints["categories"]:
                score += 6.0

        for sub in constraints["subcategories"]:
            if sub in prod["subcategory"].lower() or sub in prod["name"].lower():
                score += 10.0

        for skin in constraints["skins"]:
            if skin in prod["skin_type"].lower() or skin in prod["concerns"].lower() or skin in prod["description"].lower():
                score += 7.0

        for kw in constraints["keywords"]:
            if kw in prod["name"].lower():
                score += 5.0
            elif kw in prod["ingredients"].lower() or kw in prod["concerns"].lower():
                score += 4.0
            elif kw in haystack:
                score += 2.0

        if constraints["on_sale_only"] and prod["discount_percent"] > 0:
            score += 6.0

        if constraints["bestseller_only"] and prod["is_bestseller"]:
            score += 3.0

        if constraints["budget"] is not None:
            if prod["price"] <= constraints["budget"]:
                score += 4.0
            else:
                score -= 8.0

        # Quality tie-breaker from real rating & popularity
        score += float(prod["rating"]) * 0.6 + (0.5 if prod["is_featured"] else 0.0)
        scored.append((score, prod))

    scored.sort(key=lambda item: item[0], reverse=True)

    # If user asked for a routine with a total budget, greedily pick complementary subcategories within budget
    selected: list[dict[str, Any]] = []
    if "routine" in message.lower() and constraints["budget"] is not None:
        running_total = 0.0
        seen_subcats: set[str] = set()
        for sc, prod in scored:
            if sc <= 2.5:
                continue
            if prod["subcategory"] in seen_subcats:
                continue
            if running_total + prod["price"] <= constraints["budget"]:
                selected.append(prod)
                seen_subcats.add(prod["subcategory"])
                running_total += prod["price"]
                if len(selected) >= limit:
                    break

    if not selected:
        selected = [prod for _, prod in scored[:limit]]

    return selected


def _call_gemini_if_configured(
    user_message: str, products: list[dict[str, Any]], user_skin_profile: str
) -> str | None:
    """Securely invoke Gemini REST API from backend if GEMINI_API_KEY is configured."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip() or "gemini-2.0-flash"
    catalog_context = "\n".join(
        f"- [ID {p['id']}] {p['brand']} — {p['name']} ({p['category']}/{p['subcategory']}, "
        f"${p['price']:.2f}, {p['discount_percent']}% off, rating {p['rating']}/5, "
        f"skin: {p['skin_type']}, key ingredients: {p['ingredients']}, targets: {p['concerns']})"
        for p in products
    )

    system_instruction = (
        "You are Veloura, the SmartCart AI Beauty & Cosmetics Concierge. "
        "Give warm, concise, expert beauty & skincare advice grounded STRICTLY in the catalog products provided below. "
        "Never invent products, prices, or ingredients not listed below. "
        "Highlight key ingredients, how to layer or apply them, and mention exact prices."
    )
    prompt = (
        f"{system_instruction}\n\n"
        f"Customer Skin Profile: {user_skin_profile}\n"
        f"Real Database Products Found:\n{catalog_context}\n\n"
        f"Customer Question: {user_message}"
    )

    try:
        resp = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            params={"key": api_key},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.6, "maxOutputTokens": 450},
            },
            timeout=12,
        )
        if resp.ok:
            data = resp.json()
            candidates = data.get("candidates") or []
            if candidates:
                parts = candidates[0].get("content", {}).get("parts") or []
                text = "".join(part.get("text", "") for part in parts).strip()
                if text:
                    return text
    except Exception:
        return None
    return None


def _call_openai_if_configured(
    user_message: str, products: list[dict[str, Any]], user_skin_profile: str
) -> str | None:
    """Securely invoke OpenAI Chat Completions API if OPENAI_API_KEY is configured."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    catalog_context = "\n".join(
        f"- [ID {p['id']}] {p['brand']} — {p['name']} (${p['price']:.2f}, {p['rating']}/5, "
        f"skin: {p['skin_type']}, ingredients: {p['ingredients']}, concerns: {p['concerns']})"
        for p in products
    )

    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "temperature": 0.6,
                "max_tokens": 420,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are Veloura, SmartCart AI's Beauty Concierge. "
                            "Recommend ONLY from the provided real database products, citing exact names, prices, and ingredients."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Customer Skin Profile: {user_skin_profile}\n"
                            f"Matching Catalog Products:\n{catalog_context}\n\n"
                            f"Question: {user_message}"
                        ),
                    },
                ],
            },
            timeout=12,
        )
        if resp.ok:
            data = resp.json()
            choices = data.get("choices") or []
            if choices:
                text = (choices[0].get("message", {}).get("content") or "").strip()
                if text:
                    return text
    except Exception:
        return None
    return None


def _build_local_beauty_response(
    user_message: str, products: list[dict[str, Any]], constraints: dict[str, Any]
) -> str:
    """Compose an insightful, database-grounded beauty consultation without external APIs."""
    if not products:
        return (
            "I searched our 264-item beauty catalog but couldn't find an exact in-stock match for those filters. "
            "Try broadening your price ceiling or asking about a category like serums, cleansers, blushes, or fragrances."
        )

    total_cost = sum(float(p["price"]) for p in products)
    intro_bits = []
    if constraints["skins"]:
        intro_bits.append(f"**{', '.join(s.title() for s in constraints['skins'])}** skin")
    if constraints["brands"]:
        intro_bits.append(f"**{', '.join(constraints['brands'])}**")
    if constraints["budget"] is not None:
        intro_bits.append(f"a **${constraints['budget']:.0f}** budget")

    context_phrase = f" tailored for {' & '.join(intro_bits)}" if intro_bits else ""
    lines = [
        f"Here are my top picks from our live beauty catalog{context_phrase}:"
    ]

    for idx, p in enumerate(products, start=1):
        sale_note = f" ({p['discount_percent']}% off)" if p["discount_percent"] > 0 else ""
        lines.append(
            f"{idx}. **{p['brand']} — {p['name']}** (`${p['price']:.2f}`{sale_note}, ★ {p['rating']})\n"
            f"   *Why it fits:* Targets **{p['concerns']}** with **{p['ingredients']}**."
        )

    if "routine" in user_message.lower():
        lines.append(
            f"\n**Application Order:** Cleanse gently first, apply water-based serums while skin is slightly damp, "
            f"seal with moisturizer, and finish with SPF in the morning. Combined set total: **${total_cost:.2f}**."
        )
    else:
        lines.append(
            "\nTap any product card below to inspect full ingredients, read reviews, or add directly to your bag."
        )

    return "\n".join(lines)


def generate_beauty_advice(
    user_message: str,
    product_id: int | None = None,
    user_skin_profile: str = "Combination",
) -> dict[str, Any]:
    """Generate a grounded AI Beauty Assistant reply backed by real SQLite products."""
    cleaned_msg = (user_message or "").strip()[:800]
    if not cleaned_msg:
        raise ValueError("Please enter a beauty question or skin concern.")

    constraints = _extract_constraints(cleaned_msg)
    products = query_relevant_products(cleaned_msg, product_id=product_id, limit=4)

    provider = "SmartCart Catalog Engine"
    reply = _call_gemini_if_configured(cleaned_msg, products, user_skin_profile)
    if reply:
        provider = "Gemini AI + Live Catalog"
    else:
        reply = _call_openai_if_configured(cleaned_msg, products, user_skin_profile)
        if reply:
            provider = "OpenAI + Live Catalog"
        else:
            reply = _build_local_beauty_response(cleaned_msg, products, constraints)

    return {
        "reply": reply,
        "provider": provider,
        "recommended_products": products,
    }
