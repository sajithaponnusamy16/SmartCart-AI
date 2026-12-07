"""Bespoke SVG product artwork generator for SmartCart AI Beauty & Cosmetics."""

from __future__ import annotations

from html import escape


def _shade_hex(hex_color: str, factor: float) -> str:
    """Lighten or darken a hex color by multiplying RGB channels."""
    raw = hex_color.lstrip("#")
    if len(raw) != 6:
        raw = "B84A62"
    r = max(0, min(255, int(int(raw[0:2], 16) * factor)))
    g = max(0, min(255, int(int(raw[2:4], 16) * factor)))
    b = max(0, min(255, int(int(raw[4:6], 16) * factor)))
    return f"#{r:02x}{g:02x}{b:02x}"


def _shape_svg(subcategory: str, accent: str, light: str, dark: str) -> str:
    """Return vector illustration shapes tailored to the product subcategory."""
    sub = subcategory.lower()

    if any(k in sub for k in ("lipstick", "lip gloss", "lip oil", "lip liner", "balm")):
        return f"""
        <g transform="translate(110, 48)">
          <rect x="44" y="138" width="52" height="96" rx="8" fill="#1F171A"/>
          <rect x="48" y="122" width="44" height="22" rx="4" fill="#D4AF7A"/>
          <rect x="52" y="72" width="36" height="54" rx="4" fill="#E8D2A6"/>
          <path d="M55 72 L55 34 Q70 8 85 34 L85 72 Z" fill="{accent}"/>
          <path d="M57 36 Q70 16 83 36 Q70 46 57 36 Z" fill="{light}" opacity="0.7"/>
          <rect x="44" y="176" width="52" height="10" fill="#D4AF7A" opacity="0.85"/>
        </g>
        """

    if any(k in sub for k in ("serum", "oil", "essence", "ampoule")):
        return f"""
        <g transform="translate(105, 42)">
          <rect x="64" y="14" width="22" height="26" rx="11" fill="#2A2024"/>
          <rect x="54" y="34" width="42" height="24" rx="5" fill="#D4AF7A"/>
          <rect x="50" y="54" width="50" height="12" rx="3" fill="#B8915E"/>
          <path d="M40 76 Q40 66 56 66 L94 66 Q110 66 110 76 L114 218 Q114 236 96 236 L54 236 Q36 236 36 218 Z"
                fill="url(#bottleGrad)" stroke="{dark}" stroke-width="2"/>
          <rect x="46" y="102" width="58" height="92" rx="8" fill="#FFFDFC" opacity="0.94"/>
          <rect x="46" y="102" width="58" height="12" rx="3" fill="{accent}"/>
          <line x1="56" y1="136" x2="94" y2="136" stroke="#1F171A" stroke-width="2.5"/>
          <line x1="56" y1="150" x2="88" y2="150" stroke="{accent}" stroke-width="2"/>
          <line x1="56" y1="164" x2="90" y2="164" stroke="#8C7B80" stroke-width="1.5"/>
        </g>
        """

    if any(k in sub for k in ("parfum", "perfume", "fragrance", "mist", "cologne")):
        return f"""
        <g transform="translate(96, 44)">
          <rect x="62" y="12" width="44" height="36" rx="8" fill="#D4AF7A"/>
          <rect x="72" y="48" width="24" height="16" rx="2" fill="#B8915E"/>
          <rect x="28" y="64" width="112" height="164" rx="22" fill="url(#bottleGrad)" stroke="{dark}" stroke-width="2.5"/>
          <rect x="38" y="76" width="92" height="140" rx="14" fill="{light}" opacity="0.45"/>
          <rect x="48" y="108" width="72" height="72" rx="10" fill="#FFFDFC" opacity="0.95"/>
          <circle cx="84" cy="128" r="8" fill="{accent}"/>
          <line x1="58" y1="148" x2="110" y2="148" stroke="#1F171A" stroke-width="2"/>
          <line x1="64" y1="160" x2="104" y2="160" stroke="#8C7B80" stroke-width="1.5"/>
        </g>
        """

    if any(k in sub for k in ("blush", "highlighter", "bronzer", "powder", "eyeshadow", "palette")):
        return f"""
        <g transform="translate(86, 56)">
          <rect x="18" y="18" width="152" height="106" rx="18" fill="#1F171A"/>
          <rect x="28" y="28" width="132" height="86" rx="12" fill="#F3EAE6"/>
          <circle cx="94" cy="71" r="32" fill="{light}" opacity="0.7"/>
          <rect x="18" y="124" width="152" height="96" rx="20" fill="#2B2125" stroke="#D4AF7A" stroke-width="2"/>
          <circle cx="62" cy="172" r="24" fill="{accent}"/>
          <circle cx="126" cy="172" r="24" fill="{light}"/>
          <circle cx="62" cy="172" r="14" fill="{dark}" opacity="0.35"/>
        </g>
        """

    if any(k in sub for k in ("cream", "moisturizer", "mask", "butter", "scrub")):
        return f"""
        <g transform="translate(88, 74)">
          <rect x="34" y="42" width="116" height="32" rx="10" fill="#1F171A"/>
          <rect x="38" y="34" width="108" height="12" rx="6" fill="#D4AF7A"/>
          <path d="M28 74 L156 74 L148 164 Q146 184 126 184 L58 184 Q38 184 36 164 Z"
                fill="url(#bottleGrad)" stroke="{dark}" stroke-width="2"/>
          <rect x="44" y="96" width="96" height="62" rx="10" fill="#FFFDFC" opacity="0.95"/>
          <rect x="44" y="96" width="96" height="10" rx="3" fill="{accent}"/>
          <line x1="58" y1="124" x2="126" y2="124" stroke="#1F171A" stroke-width="2.5"/>
          <line x1="66" y1="138" x2="118" y2="138" stroke="#8C7B80" stroke-width="1.5"/>
        </g>
        """

    if any(k in sub for k in ("mascara", "brow", "eyeliner")):
        return f"""
        <g transform="translate(105, 42)">
          <rect x="34" y="44" width="28" height="186" rx="12" fill="{accent}"/>
          <rect x="34" y="44" width="28" height="46" rx="8" fill="#1F171A"/>
          <rect x="92" y="132" width="26" height="98" rx="10" fill="#D4AF7A"/>
          <rect x="102" y="64" width="5" height="72" fill="#1F171A"/>
          <ellipse cx="104.5" cy="48" rx="9" ry="20" fill="#1F171A"/>
        </g>
        """

    # Default luxury pump / tube (Foundation, Cleanser, Sunscreen, Primer, Setting Spray, Concealer)
    return f"""
    <g transform="translate(100, 38)">
      <path d="M62 20 L102 20 L102 32 L82 32 L82 44 L70 44 L70 32 L62 32 Z" fill="#1F171A"/>
      <rect x="54" y="44" width="44" height="22" rx="4" fill="#D4AF7A"/>
      <rect x="40" y="66" width="72" height="174" rx="16" fill="url(#bottleGrad)" stroke="{dark}" stroke-width="2"/>
      <rect x="48" y="96" width="56" height="106" rx="8" fill="#FFFDFC" opacity="0.94"/>
      <rect x="48" y="96" width="56" height="12" rx="3" fill="{accent}"/>
      <line x1="56" y1="132" x2="96" y2="132" stroke="#1F171A" stroke-width="2.5"/>
      <line x1="56" y1="148" x2="90" y2="148" stroke="{accent}" stroke-width="2"/>
      <line x1="56" y1="164" x2="92" y2="164" stroke="#8C7B80" stroke-width="1.5"/>
    </g>
    """


def render_product_svg(
    *,
    brand: str,
    name: str,
    subcategory: str,
    accent_color: str = "#B84A62",
    shade_or_size: str = "",
) -> str:
    """Render a crisp, luxury-styled SVG illustration for a beauty product."""
    accent = accent_color if accent_color.startswith("#") and len(accent_color) == 7 else "#B84A62"
    light = _shade_hex(accent, 1.32)
    soft_bg = "#FBF5F3"
    dark = _shade_hex(accent, 0.72)

    safe_brand = escape(brand.upper()[:24])
    short_name = name if len(name) <= 30 else f"{name[:28]}…"
    safe_name = escape(short_name)
    safe_sub = escape(f"{subcategory} • {shade_or_size}" if shade_or_size else subcategory)

    shapes = _shape_svg(subcategory, accent, light, dark)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 440" width="360" height="440" role="img" aria-label="{escape(brand)} {escape(name)}">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{soft_bg}"/>
      <stop offset="55%" stop-color="#F6ECE8"/>
      <stop offset="100%" stop-color="{light}" stop-opacity="0.22"/>
    </linearGradient>
    <linearGradient id="bottleGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{light}"/>
      <stop offset="55%" stop-color="{accent}"/>
      <stop offset="100%" stop-color="{dark}"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="42%" r="48%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <rect width="360" height="440" rx="24" fill="url(#bgGrad)"/>
  <circle cx="180" cy="176" r="132" fill="url(#glow)"/>
  <ellipse cx="180" cy="296" rx="84" ry="14" fill="{dark}" opacity="0.14"/>

  {shapes}

  <g font-family="Georgia, 'Times New Roman', serif" text-anchor="middle">
    <text x="180" y="346" font-size="11" font-weight="700" letter-spacing="2.4" fill="{dark}">{safe_brand}</text>
    <text x="180" y="372" font-size="15" font-weight="600" fill="#1F171A">{safe_name}</text>
    <text x="180" y="394" font-family="system-ui, -apple-system, sans-serif" font-size="11" fill="#6E5D63">{safe_sub}</text>
  </g>
</svg>
"""
