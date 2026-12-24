# -*- coding: utf-8 -*-
"""Generates every product page, every category page, and the category-grid
block of index.html from one data source (PRODUCTS, below).

Architecture (2026-11-12 multi-category rework):
  - CATEGORIES: the top-level product types shown as tiles on index.html
    (Jackets, Pants, Base Layers, Mid Layers, Backpacks & Bags). A category
    with zero products in it renders as a disabled "Coming soon" tile.
  - AXIS_SETS: the 5 fit-chart axis labels used for each category's radar
    chart. Jackets keep the original Resort/Powder/Off-piste/Touring/Cold
    axes; other categories get axes suited to that product type. These are
    first-draft proposals — easy to rename later in one place.
  - PRODUCTS: one dict per product. Each has `category` (must match a
    CATEGORIES slug), `gender` ("mens" or "womens"), and `activity_tags`
    (e.g. ["Ski"]) in addition to all the copy/spec/size/color/image fields
    used before. Adding a new product is just appending one dict here.

What gets (re)generated every run:
  - products/<slug>.html for every product in PRODUCTS
  - assets/img/radar-<slug>.svg for every product (axes from its category)
  - category/<slug>.html for every category in CATEGORIES (a Men's/Women's
    tab view of that category's products — pure CSS tabs, no JS — plus a
    quick-compare table when the category defines one)
  - the block between <!-- CATEGORY_GRID:START/END --> markers in
    index.html (the category tile grid). The rest of index.html — intro,
    tax-free notice, payment methods, footer — is still hand-maintained.

Run with: python3 tools/build_products.py
"""
import math
import os
import re

BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT_DIR = os.path.join(BASE_DIR, "products")
CATEGORY_DIR = os.path.join(BASE_DIR, "category")
IMG_DIR = os.path.join(BASE_DIR, "assets", "img")
INDEX_PATH = os.path.join(BASE_DIR, "index.html")

# ---------------------------------------------------------------
# Categories (top-level product types) and their fit-chart axes.
# A category with no products yet still appears on index.html as a
# disabled "Coming soon" tile, so the intended final site shape is visible
# right away — add products to PRODUCTS below and it activates on its own.
# ---------------------------------------------------------------
CATEGORIES = [
    {
        "slug": "ski",
        "label": "Ski",
        "blurb": "Haglöfs' strongest category — ski jackets and pants for resort, backcountry and touring, all in one place.",
    },
    {
        "slug": "jackets",
        "label": "Jackets",
        "blurb": "Shell & insulated jackets for resort, backcountry and touring.",
    },
    {
        "slug": "pants",
        "label": "Pants",
        "blurb": "Ski and outdoor pants.",
    },
    {
        "slug": "base-layers",
        "label": "Base Layers",
        "blurb": "Next-to-skin thermal layers.",
    },
    {
        "slug": "mid-layers",
        "label": "Mid Layers",
        "blurb": "Fleece and insulated layers for extra warmth.",
    },
    {
        "slug": "backpacks",
        "label": "Backpacks & Bags",
        "blurb": "Day packs and touring packs.",
    },
]
CATEGORY_BY_SLUG = {c["slug"]: c for c in CATEGORIES}

# First-draft axis proposals for categories that don't have products yet —
# easy to rename in one place once real items are being added.
AXIS_SETS = {
    "jackets": ["Resort", "Powder", "Off-piste", "Touring", "Cold"],
    "pants": ["Resort", "Powder", "Off-piste", "Touring", "Cold"],
    "base-layers": ["Warmth", "Breathability", "Moisture-wicking", "Stretch", "Odor control"],
    "mid-layers": ["Warmth", "Breathability", "Packability", "Durability", "Versatility"],
    "backpacks": ["Capacity", "Load comfort", "Durability", "Weight", "Organization"],
}

# Non-ski jackets filed under a Jackets sub-room (e.g. "Insulation") use their
# own axes instead of the Resort/Powder/Off-piste/Touring/Cold set above,
# which is ski-specific and doesn't fit an everyday down/synthetic jacket.
# Keyed by (category, subcategory); only applied when the product is NOT
# Ski-tagged, so existing ski-insulated products (e.g. Latnja GTX Insulated,
# subcategory="insulated" but activity_tags=["Ski"]) keep the ski axes.
NONSKI_AXIS_OVERRIDES = {
    ("jackets", "insulated"): ["Warmth", "Packability", "Breathability", "Wind resistance", "Versatility"],
    ("jackets", "vest-layer"): ["Warmth", "Packability", "Breathability", "Wind resistance", "Versatility"],
    ("jackets", "parka"): ["Warmth", "Packability", "Breathability", "Wind resistance", "Versatility"],
    ("jackets", "shell"): ["Waterproofing", "Breathability", "Packability", "Wind resistance", "Mobility"],
}

# Quick-compare table column headers per category. Only categories listed
# here get a compare table on their category page; a category with no
# entry here (or with no products) simply skips that section.
COMPARE_HEADERS = {
    "jackets": ["Jacket", "Shell / Insulation", "Waterproof", "Breathability (RET)", "Weight (L)", "Best for"],
    "pants": ["Pant / Bib", "Shell / Insulation", "Waterproof", "Breathability (RET)", "Weight (L)", "Best for"],
}

# ---------------------------------------------------------------
# Fit-chart radar SVG generator. Axes are passed in per call so the same
# drawing code works for every category's axis set.
# ---------------------------------------------------------------
RADAR_ACCENT = "#b0251f"
RADAR_MUTED = "#6b6b6b"
RADAR_LINE = "#e4e1dc"
RADAR_SIZE = 280
RADAR_CX = RADAR_CY = RADAR_SIZE / 2
RADAR_R = 58
RADAR_LABEL_R = RADAR_R + 32

def _radar_point(i, value, num_axes, max_value=5):
    angle = -math.pi / 2 + i * (2 * math.pi / num_axes)
    r = (value / max_value) * RADAR_R
    return RADAR_CX + r * math.cos(angle), RADAR_CY + r * math.sin(angle)

def _radar_label_point(i, num_axes):
    angle = -math.pi / 2 + i * (2 * math.pi / num_axes)
    return RADAR_CX + RADAR_LABEL_R * math.cos(angle), RADAR_CY + RADAR_LABEL_R * math.sin(angle)

def radar_svg(slug, values, axes):
    n = len(axes)
    rings = []
    for ring_v in [1, 2, 3, 4, 5]:
        pts = [_radar_point(i, ring_v, n) for i in range(n)]
        pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        rings.append(f'<polygon points="{pts_str}" fill="none" stroke="{RADAR_LINE}" stroke-width="1"/>')
    spokes = []
    for i in range(n):
        x, y = _radar_point(i, 5, n)
        spokes.append(f'<line x1="{RADAR_CX}" y1="{RADAR_CY}" x2="{x:.1f}" y2="{y:.1f}" stroke="{RADAR_LINE}" stroke-width="1"/>')
    data_pts = [_radar_point(i, v, n) for i, v in enumerate(values)]
    data_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in data_pts)
    dots = []
    for (x, y) in data_pts:
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{RADAR_ACCENT}"/>')
    labels = []
    for i, name in enumerate(axes):
        x, y = _radar_label_point(i, n)
        anchor = "middle"
        if x < RADAR_CX - 12: anchor = "end"
        elif x > RADAR_CX + 12: anchor = "start"
        dy = 0
        if y < RADAR_CY - 12: dy = -2
        elif y > RADAR_CY + 12: dy = 9
        labels.append(f'<text x="{x:.1f}" y="{y+dy:.1f}" text-anchor="{anchor}" font-size="10.5" fill="{RADAR_MUTED}" font-family="Helvetica Neue, Arial, sans-serif">{name}</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {RADAR_SIZE} {RADAR_SIZE}" role="img" aria-label="{slug} fit chart">
  {''.join(rings)}
  {''.join(spokes)}
  <polygon points="{data_str}" fill="{RADAR_ACCENT}" fill-opacity="0.10" stroke="{RADAR_ACCENT}" stroke-width="2.2"/>
  {''.join(dots)}
  {''.join(labels)}
</svg>'''

def write_radar_svg(slug, values, axes):
    out_path = os.path.join(IMG_DIR, f"radar-{slug}.svg")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(radar_svg(slug, values, axes))

PLACEHOLDER_ICON = '''<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2"><path d="M4 20V9l8-5 8 5v11M4 20h16M9 20v-6h6v6"/></svg>'''

# ---------------------------------------------------------------
# Language switcher — a small persistent EN / 繁 / 简 control in the header
# of every page, on every locale. QR codes keep pointing at the existing
# English URLs; this lets a visitor opt into a Chinese version from any
# page, and switch back, without ever needing new/reprinted QR tags.
#
# `rel_path` is the page's path relative to the site root WITHOUT any
# locale prefix (e.g. "index.html", "category/ski.html",
# "products/airak-gtx.html") — the same value for all three locales,
# since the zh-tw/ and zh-cn/ trees mirror the English tree exactly, one
# directory level deeper.
# ---------------------------------------------------------------
LOCALES = [("en", "EN", ""), ("zh-tw", "繁", "zh-tw/"), ("zh-cn", "简", "zh-cn/")]

def lang_switch_html(current_locale, rel_path):
    depth = rel_path.count("/") + (1 if current_locale != "en" else 0)
    up = "../" * depth
    parts = []
    for code, label, prefix in LOCALES:
        href = up + prefix + rel_path
        cls = ' class="lang-current"' if code == current_locale else ""
        parts.append(f'<a{cls} href="{href}">{label}</a>')
    return '<div class="lang-switch">' + ''.join(parts) + '</div>'

def fill_badge_html(badge):
    return f'<div class="fill-badge">{badge}</div>' if badge else ''

def gallery_html(labels, badge=None):
    slides = []
    badge_html = fill_badge_html(badge)
    for label in labels:
        slides.append(f'''      <div class="slide">{badge_html}<div class="slide-inner">{PLACEHOLDER_ICON}<div class="ph-label">Photo placeholder<br>{label}</div></div></div>''')
    return '\n'.join(slides)

def gallery_images_html(images, badge=None):
    """images: list of dicts with keys src, alt, caption."""
    slides = []
    badge_html = fill_badge_html(badge)
    for img in images:
        slides.append(
            '      <div class="slide slide-photo">'
            f'{badge_html}'
            f'<img src="{img["src"]}" alt="{img["alt"]}">'
            f'<div class="slide-caption">{img["caption"]}</div>'
            '</div>'
        )
    return '\n'.join(slides)

def kf_html(items):
    out = []
    for label, value in items:
        out.append(f'''      <div class="kf"><div class="kf-label">{label}</div><div class="kf-value">{value}</div></div>''')
    return '\n'.join(out)

def feature_list_html(items):
    return '\n'.join(f'      <li>{i}</li>' for i in items)

def specs_table_html(rows):
    out = []
    for label, value in rows:
        out.append(f'      <tr><th>{label}</th><td>{value}</td></tr>')
    return '\n'.join(out)

def size_table_html(headers, rows):
    head = ''.join(f'<th>{h}</th>' for h in headers)
    body = []
    for row in rows:
        cells = ''.join(f'<td>{c}</td>' for c in row)
        body.append(f'          <tr>{cells}</tr>')
    return head, '\n'.join(body)

def chips_html(items):
    return '\n'.join(f'      <span class="chip">{i}</span>' for i in items)

def activity_pills_html(tags):
    if not tags:
        return ''
    return '<div class="activity-tags">' + ''.join(f'<span class="activity-pill">{t}</span>' for t in tags) + '</div>'

# Approximate swatch colors for named colorways (for the small color dot next
# to each chip — not exact pantone matches, just enough to tell them apart
# at a glance without scrolling back up to the photos).
COLOR_HEX = {
    "true black": "#1a1a1a",
    "black": "#1a1a1a",
    "purple night": "#3a2c4d",
    "evening": "#2b3a55",
    "chlorophyll green": "#4c7a3f",
    "seaweed green": "#33502f",
    "dew green": "#8aa98a",
    "teak brown": "#6b4a35",
    "woodland": "#4a4a33",
    "chalk beige": "#cdc3b0",
    "tarn blue": "#466a86",
    "turn blue": "#466a86",
    "northern blue": "#1f3a63",
    "maroon trail": "#6e2f3a",
    "yellow rise": "#d9a441",
    "stone brick": "#9c6b56",
}

def _swatch_color(token):
    return COLOR_HEX.get(token.strip().lower(), "#bbbbbb")

def color_chip_html(name):
    parts = [p.strip() for p in name.split("/")]
    if len(parts) == 2:
        c1, c2 = _swatch_color(parts[0]), _swatch_color(parts[1])
        swatch = f'<span class="chip-swatch" style="background: linear-gradient(135deg, {c1} 50%, {c2} 50%);"></span>'
    else:
        swatch = f'<span class="chip-swatch" style="background: {_swatch_color(parts[0])};"></span>'
    return f'      <span class="chip chip-color">{swatch}{name}</span>'

def color_chips_html(items):
    return '\n'.join(color_chip_html(i) for i in items)

def related_html(items, current_slug):
    out = []
    for p in items:
        if p["slug"] == current_slug:
            continue
        out.append(f'''    <a href="{p['slug']}.html"><span class="rel-name">{p['card_name']}</span><span class="rel-spec">{p['mini_specs'][-1] if p['mini_specs'] else ''}</span></a>''')
    return '\n'.join(out)

# ---------------------------------------------------------------
# Product data. One dict per product — this is the single source of truth
# for its product page, its fit-chart SVG, its card on its category page,
# and its row in that category's quick-compare table (if any).
# ---------------------------------------------------------------
PRODUCTS = [
    dict(
        slug="vassi-gtx-pro-ii",
        category="jackets", subcategory="shell", gender="mens",
        activity_tags=["Ski"],
        name_en="Vassi GTX Pro II Jacket Men",
        name_jp="ヴァッシ ゴアテックス プロ II ジャケット〔メンズ〕",
        model_number="608577",
        price="¥126,500",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Vassi GTX Pro II freeride ski jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET 13.5"),
            ("Weight (L)", "665g"),
            ("Hood", "Helmet-compatible"),
        ],
        about=("The top-of-line jacket in Haglöfs' Vassi freeride series, built for skiers who split their time between "
               "resort laps and backcountry lines. A 3-layer GORE-TEX Pro shell — Haglöfs' most protective, most "
               "breathable waterproof fabric — handles deep snow, high wind and long days without overheating."),
        features=[
            "Helmet-compatible hood, adjustable from two points",
            "Chin guard with laser-cut ventilation flap and soft fleece lining",
            "Angled 2-way pit-zip ventilation that stays clear of a backpack's hip belt",
            "2 hand pockets with gusseted zips, large enough for gloved hands",
            "2 zippered chest pockets",
            "Goggle wipe built into a chest pocket",
            "Ski-pass pocket on the left sleeve",
            "Open mesh inner pocket for small items",
            "Stretch snow skirt with rubber grip, keeps powder out",
            "Articulated elbows for a freer range of motion",
            "Wide velcro cuff adjusters",
            "Drawcord hem",
            "RECCO® reflector for avalanche rescue search",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer GORE-TEX Pro, 100% recycled polyamide, 70 denier (denier = fabric thickness; higher = tougher, more durable)"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "13.5 — lower RET = more breathable"),
            ("Weight", "665g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "121.5", "110.0", "112.0", "83.0", "84.0"],
            ["M", "127.5", "116.0", "118.0", "84.0", "85.5"],
            ["L", "133.5", "122.0", "124.0", "85.0", "87.5"],
            ["XL", "139.5", "128.0", "130.0", "86.0", "89.0"],
        ],
        size_note="All measurements in cm, garment laid flat. Multiply by 0.39 for an approximate inch value.",
        colors=["Purple Night / Evening", "True Black / Chlorophyll Green"],
        sizes=["S", "M", "L", "XL"],
        best_for="Freeride & backcountry skiing — deep snow, long days, technical terrain",
        images=[
            {"src": "../assets/img/vassi-gtx-pro-ii-purple-night-evening-front.webp",
             "alt": "Vassi GTX Pro II Jacket, Purple Night / Evening colorway, front",
             "caption": "Purple Night / Evening — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-purple-night-evening-back.webp",
             "alt": "Vassi GTX Pro II Jacket, Purple Night / Evening colorway, back",
             "caption": "Purple Night / Evening — Back"},
            {"src": "../assets/img/vassi-gtx-pro-ii-true-black-chlorophyll-green-front.webp",
             "alt": "Vassi GTX Pro II Jacket, True Black / Chlorophyll Green colorway, front",
             "caption": "True Black / Chlorophyll Green — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-true-black-chlorophyll-green-back.webp",
             "alt": "Vassi GTX Pro II Jacket, True Black / Chlorophyll Green colorway, back",
             "caption": "True Black / Chlorophyll Green — Back"},
        ],
        card_tag="Freeride Shell",
        card_name="Vassi GTX Pro II Jacket",
        mini_specs=["GORE-TEX Pro", "28,000mm", "665g"],
        thumb_src="assets/img/vassi-gtx-pro-ii-purple-night-evening-front.webp",
        thumb_alt="Vassi GTX Pro II Jacket",
        radar_scores=[3, 5, 5, 4, 2],
        radar_alt="Vassi GTX Pro II fit chart: strongest for powder and off-piste",
        compare=dict(shell_insulation="GORE-TEX Pro 3L / Shell only", waterproof="28,000mm",
                     breathability="13.5", weight="665g", best_for_short="Freeride & backcountry"),
    ),
    dict(
        slug="vassi-gtx-ii",
        category="jackets", subcategory="shell", gender="mens",
        activity_tags=["Ski"],
        name_en="Vassi GTX II Jacket Men",
        name_jp="ヴァッシ ゴアテックス II ジャケット〔メンズ〕",
        model_number="608574",
        price="¥93,500",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Vassi GTX II freeride ski jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET 20"),
            ("Weight (L)", "720g"),
            ("Hood", "Helmet-compatible"),
        ],
        about=("The everyday version of Haglöfs' Vassi freeride series. A 3-layer GORE-TEX shell gives the same "
               "waterproof, windproof protection as the Pro II at a more accessible price, in a slightly heavier, "
               "more durable 75-denier fabric — a strong all-round choice for resort and backcountry skiing alike."),
        features=[
            "Large helmet-compatible hood, adjustable from two points",
            "Chin guard with laser-cut ventilation flap and soft fleece lining",
            "Angled 2-way pit-zip ventilation that stays clear of a backpack",
            "2 hand pockets with gusseted zips",
            "1 zippered chest pocket",
            "Goggle wipe",
            "Ski-pass pocket on the left upper sleeve",
            "Open mesh inner pocket",
            "Stretch powder skirt with rubber grip",
            "Articulated elbows",
            "Wide velcro cuff adjusters",
            "Drawcord hem",
            "RECCO® reflector — a built-in chip that helps rescuers locate you if buried in an avalanche",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer GORE-TEX, 100% recycled polyester, 75 denier (denier = fabric thickness; higher = tougher, more durable)"),
            ("Membrane", "GORE-TEX ePE laminate (a 2-layer waterproof membrane)"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "20 — lower RET = more breathable; 20 is a solid everyday resort/freeride level"),
            ("Weight", "720g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "118.0", "109.5", "111.5", "80.5", "83.5"],
            ["M", "124.0", "115.5", "117.5", "81.5", "85.0"],
            ["L", "130.0", "121.5", "123.5", "82.5", "87.0"],
            ["XL", "136.0", "127.5", "129.5", "83.5", "88.5"],
        ],
        size_note="All measurements in cm, garment laid flat. Multiply by 0.39 for an approximate inch value.",
        colors=["Purple Night", "Teak Brown / Woodland", "Dew Green", "Tarn Blue"],
        sizes=["S", "M", "L", "XL"],
        best_for="Everyday resort & freeride skiing — great all-round value",
        images=[
            {"src": "../assets/img/vassi-gtx-ii-dew-green-front.webp",
             "alt": "Vassi GTX II Jacket, Dew Green colorway, front",
             "caption": "Dew Green — Front"},
            {"src": "../assets/img/vassi-gtx-ii-dew-green-back.webp",
             "alt": "Vassi GTX II Jacket, Dew Green colorway, back",
             "caption": "Dew Green — Back"},
            {"src": "../assets/img/vassi-gtx-ii-purple-night-front.webp",
             "alt": "Vassi GTX II Jacket, Purple Night colorway, front",
             "caption": "Purple Night — Front"},
            {"src": "../assets/img/vassi-gtx-ii-purple-night-back.webp",
             "alt": "Vassi GTX II Jacket, Purple Night colorway, back",
             "caption": "Purple Night — Back"},
            {"src": "../assets/img/vassi-gtx-ii-tarn-blue-front.webp",
             "alt": "Vassi GTX II Jacket, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/vassi-gtx-ii-tarn-blue-back.webp",
             "alt": "Vassi GTX II Jacket, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/vassi-gtx-ii-teak-brown-woodland-front.webp",
             "alt": "Vassi GTX II Jacket, Teak Brown / Woodland colorway, front",
             "caption": "Teak Brown / Woodland — Front"},
            {"src": "../assets/img/vassi-gtx-ii-teak-brown-woodland-back.webp",
             "alt": "Vassi GTX II Jacket, Teak Brown / Woodland colorway, back",
             "caption": "Teak Brown / Woodland — Back"},
        ],
        card_tag="Freeride Shell",
        card_name="Vassi GTX II Jacket",
        mini_specs=["GORE-TEX", "28,000mm", "720g"],
        thumb_src="assets/img/vassi-gtx-ii-dew-green-front.webp",
        thumb_alt="Vassi GTX II Jacket",
        radar_scores=[3, 4, 4, 3, 3],
        radar_alt="Vassi GTX II fit chart: balanced, strongest for powder and off-piste",
        compare=dict(shell_insulation="GORE-TEX 3L / Shell only", waterproof="28,000mm",
                     breathability="20", weight="720g", best_for_short="Freeride, everyday value"),
    ),
    dict(
        slug="alper-proof",
        category="jackets", subcategory="shell", gender="mens",
        activity_tags=["Ski"],
        name_en="Alper Proof Jacket Men",
        name_jp="アルパー プルーフ ジャケット〔メンズ〕",
        model_number="607936",
        price="¥59,400",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Alper Proof all-mountain ski jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "20,000mm"),
            ("Breathability", "20,000 g/m²/24h"),
            ("Weight (L)", "670g"),
            ("Hood", "Helmet-compatible"),
        ],
        about=("New for Autumn/Winter, the Alper Proof is Haglöfs' value-focused all-mountain jacket — built with the "
               "brand's in-house PROOF™ Pro waterproof fabric so it covers the everyday ski-resort essentials "
               "(helmet-compatible hood, ventilation, powder skirt) without the price tag of a GORE-TEX shell."),
        features=[
            "Adjustable, helmet-compatible hood",
            "Zippered pit-zip ventilation",
            "2 zippered hand pockets, plus one large chest pocket",
            "Ski-pass pocket on the left upper sleeve",
            "Stretch snow skirt with rubber grip",
            "Adjustable drawcord hem",
            "2-way center-front Aquaguard® zip",
            "Wide velcro cuff adjusters",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer PROOF™ Pro, 100% recycled polyester, 75 denier (denier = fabric thickness; higher = tougher, more durable)"),
            ("Waterproofness", "20,000mm"),
            ("Breathability", "20,000 g/m²/24h (higher number = more breathable; a solid everyday resort level)"),
            ("Weight", "670g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "118.0", "109.0", "111.0", "80.5", "84.5"],
            ["M", "124.0", "115.0", "117.0", "81.5", "86.0"],
            ["L", "130.0", "121.0", "123.0", "82.5", "88.0"],
            ["XL", "136.0", "127.0", "129.0", "83.5", "89.5"],
        ],
        size_note="All measurements in cm, garment laid flat. Multiply by 0.39 for an approximate inch value.",
        colors=["Northern Blue / Tarn Blue", "Seaweed Green / Chlorophyll Green", "Teak Brown", "True Black"],
        sizes=["S", "M", "L", "XL"],
        best_for="All-mountain resort skiing — best value shell in this lineup",
        images=[
            {"src": "../assets/img/alper-proof-northern-blue-tarn-blue-front.webp",
             "alt": "Alper Proof Jacket, Northern Blue / Tarn Blue colorway, front",
             "caption": "Northern Blue / Tarn Blue — Front"},
            {"src": "../assets/img/alper-proof-northern-blue-tarn-blue-back.webp",
             "alt": "Alper Proof Jacket, Northern Blue / Tarn Blue colorway, back",
             "caption": "Northern Blue / Tarn Blue — Back"},
            {"src": "../assets/img/alper-proof-seaweed-green-chlorophyll-green-front.webp",
             "alt": "Alper Proof Jacket, Seaweed Green / Chlorophyll Green colorway, front",
             "caption": "Seaweed Green / Chlorophyll Green — Front"},
            {"src": "../assets/img/alper-proof-seaweed-green-chlorophyll-green-back.webp",
             "alt": "Alper Proof Jacket, Seaweed Green / Chlorophyll Green colorway, back",
             "caption": "Seaweed Green / Chlorophyll Green — Back"},
            {"src": "../assets/img/alper-proof-teak-brown-front.webp",
             "alt": "Alper Proof Jacket, Teak Brown colorway, front",
             "caption": "Teak Brown — Front"},
            {"src": "../assets/img/alper-proof-teak-brown-back.webp",
             "alt": "Alper Proof Jacket, Teak Brown colorway, back",
             "caption": "Teak Brown — Back"},
            {"src": "../assets/img/alper-proof-true-black-front.webp",
             "alt": "Alper Proof Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/alper-proof-true-black-back.webp",
             "alt": "Alper Proof Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="All-Mountain Shell",
        card_name="Alper Proof Jacket",
        mini_specs=["PROOF™ Pro", "20,000mm", "670g"],
        thumb_src="assets/img/alper-proof-northern-blue-tarn-blue-front.webp",
        thumb_alt="Alper Proof Jacket",
        radar_scores=[3, 3, 3, 3, 3],
        radar_alt="Alper Proof fit chart: evenly balanced all-around",
        compare=dict(shell_insulation="PROOF™ Pro 3L / Shell only", waterproof="20,000mm",
                     breathability="— (breathability 20,000g/m²/24h)", weight="670g", best_for_short="All-mountain, best value"),
    ),
    dict(
        slug="latnja-gtx-insulated",
        category="jackets", subcategory="insulated", gender="mens",
        activity_tags=["Ski"],
        name_en="Latnja GTX Insulated Jacket Men",
        name_jp="ラティニャ ゴアテックス インシュレイテッド ジャケット〔メンズ〕",
        model_number="607469",
        price="¥69,300",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Latnja GTX Insulated ski jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET > 13"),
            ("Weight (L)", "860g"),
            ("Hood", "Helmet-compatible, 2-way adjustable"),
        ],
        about=("Inspired by the Vassi freeride series, the Latnja adds built-in insulation for genuinely cold days — "
               "resort skiing, lift-served touring, or anywhere you'd rather not layer a separate midlayer underneath. "
               "A waterproof GORE-TEX ePE 2-layer shell is paired with a lightweight Mimic SILVER fill, mapped across "
               "three zones so warmth is added where you need it most without overheating on the move."),
        features=[
            "2-way adjustable, helmet-compatible hood",
            "Snow skirt with rubber grip to seal out powder",
            "Stand collar with a removable brushed chin guard, plus zippered ventilation",
            "Diagonally placed 2-way zip ventilation",
            "2 zippered hand pockets, 1 large chest pocket, 1 ski-pass sleeve pocket",
            "Stretch wrist gaiters under adjustable velcro cuffs",
            "Adjustable drawcord hem",
            "RECCO® reflector — a built-in chip that helps rescuers locate you if buried in an avalanche",
        ],
        specs_rows=[
            ("Shell fabric", "75 denier, 100% recycled polyester / GORE-TEX® 2L ePE (denier = fabric thickness; ePE = a 2-layer waterproof membrane)"),
            ("Lining", "100% recycled polyester"),
            ("Insulation", "100% recycled polyester / Mimic SILVER, body-mapped across 3 zones"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "RET > 13 — lower RET = more breathable; this is a warm, cold-weather level"),
            ("Weight", "860g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "118.0", "109.0", "48.5", "81.0", "84.0"],
            ["M", "124.0", "115.0", "50.5", "82.0", "85.5"],
            ["L", "130.0", "121.0", "52.5", "83.0", "87.5"],
            ["XL", "136.0", "127.0", "54.5", "84.0", "89.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["Chlorophyll Green", "Chalk Beige", "Tarn Blue", "True Black"],
        sizes=["S", "M", "L", "XL"],
        best_for="Cold resort days & lift-served touring — when you don't want to layer a midlayer",
        images=[
            {"src": "../assets/img/latnja-gtx-insulated-chalk-beige-front.webp",
             "alt": "Latnja GTX Insulated Jacket, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-chalk-beige-back.webp",
             "alt": "Latnja GTX Insulated Jacket, Chalk Beige colorway, back",
             "caption": "Chalk Beige — Back"},
            {"src": "../assets/img/latnja-gtx-insulated-chlorophyll-green-front.webp",
             "alt": "Latnja GTX Insulated Jacket, Chlorophyll Green colorway, front",
             "caption": "Chlorophyll Green — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-chlorophyll-green-back.webp",
             "alt": "Latnja GTX Insulated Jacket, Chlorophyll Green colorway, back",
             "caption": "Chlorophyll Green — Back"},
            {"src": "../assets/img/latnja-gtx-insulated-true-black-front.webp",
             "alt": "Latnja GTX Insulated Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-true-black-back.webp",
             "alt": "Latnja GTX Insulated Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/latnja-gtx-insulated-turn-blue-front.webp",
             "alt": "Latnja GTX Insulated Jacket, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-turn-blue-back.webp",
             "alt": "Latnja GTX Insulated Jacket, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
        ],
        card_tag="Insulated",
        card_name="Latnja GTX Insulated Jacket",
        mini_specs=["GORE-TEX 2L", "28,000mm", "860g"],
        thumb_src="assets/img/latnja-gtx-insulated-chalk-beige-front.webp",
        thumb_alt="Latnja GTX Insulated Jacket",
        radar_scores=[5, 2, 1, 2, 5],
        radar_alt="Latnja GTX Insulated fit chart: strongest for resort skiing and cold weather",
        compare=dict(shell_insulation="GORE-TEX ePE 2L / Insulated (3-zone mapped fill)", waterproof="28,000mm",
                     breathability="> 13", weight="860g", best_for_short="Cold-weather resort & touring"),
    ),
    dict(
        slug="nallo-touring-gtx",
        category="jackets", subcategory="shell", gender="mens",
        activity_tags=["Ski", "Touring"],
        name_en="Nallo Touring GTX Jacket Men",
        name_jp="ナロ ツーリング ゴアテックス ジャケット〔メンズ〕",
        model_number="608333",
        price="¥97,900",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Nallo Touring GTX ski touring jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, touring"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET 13"),
            ("Weight (L)", "407g — lightest in series"),
            ("Hood", "Helmet-compatible"),
        ],
        about=("Built for ski touring rather than the lift line, the Nallo Touring GTX is the lightest jacket in this "
               "lineup at just 407g. An angled front zip keeps a midlayer pocket reachable even with a pack on, and it's "
               "the first snow jacket from Haglöfs to include Twiceme® safety technology, which shares medical and "
               "location information in an emergency via NFC."),
        features=[
            "Reflective brand logo for visibility",
            "Adjustable, helmet-compatible hood with laminated brim",
            "Angled front ventilation",
            "Large zippered chest pocket with an internal mesh pocket for a ski pass",
            "2-way center-front zip",
            "Internal pocket sized for climbing skins",
            "Articulated sleeves for freedom of movement",
            "Adjustable cuffs and hem",
            "Twiceme® technology — NFC tag shares medical/location info with first responders",
        ],
        specs_rows=[
            ("Face fabric", "100% recycled polyamide, 30 denier, 3-layer GORE-TEX ripstop (denier = fabric thickness; higher = tougher, more durable)"),
            ("Lining", "100% polyamide"),
            ("Pocket mesh", "95% polyamide, 5% polyurethane"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "13 — lower RET = more breathable; this is a highly breathable, touring-friendly level"),
            ("Weight", "407g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Hem width", "Waist", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "118.0", "112.0", "112.0", "77.5", "83.5"],
            ["M", "124.0", "118.0", "118.0", "78.5", "85.0"],
            ["L", "130.0", "124.0", "124.0", "79.5", "86.5"],
            ["XL", "136.0", "130.0", "130.0", "80.5", "88.5"],
        ],
        size_note="All measurements in cm, garment laid flat. Multiply by 0.39 for an approximate inch value.",
        colors=["Chlorophyll Green", "Chalk Beige"],
        sizes=["S", "M", "L", "XL"],
        best_for="Ski touring & uphill travel — lightest option in this lineup",
        images=[
            {"src": "../assets/img/nallo-touring-gtx-chalk-beige-front.webp",
             "alt": "Nallo Touring GTX Jacket, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/nallo-touring-gtx-chalk-beige-back.webp",
             "alt": "Nallo Touring GTX Jacket, Chalk Beige colorway, back",
             "caption": "Chalk Beige — Back"},
            {"src": "../assets/img/nallo-touring-gtx-chlorophyll-green-front.webp",
             "alt": "Nallo Touring GTX Jacket, Chlorophyll Green colorway, front",
             "caption": "Chlorophyll Green — Front"},
            {"src": "../assets/img/nallo-touring-gtx-chlorophyll-green-back.webp",
             "alt": "Nallo Touring GTX Jacket, Chlorophyll Green colorway, back",
             "caption": "Chlorophyll Green — Back"},
        ],
        card_tag="Ski Touring Shell",
        card_name="Nallo Touring GTX Jacket",
        mini_specs=["GORE-TEX", "28,000mm", "407g"],
        thumb_src="assets/img/nallo-touring-gtx-chalk-beige-front.webp",
        thumb_alt="Nallo Touring GTX Jacket",
        radar_scores=[3, 3, 4, 5, 1],
        radar_alt="Nallo Touring GTX fit chart: strongest for touring, also strong off-piste",
        compare=dict(shell_insulation="GORE-TEX 3L ripstop / Shell only", waterproof="28,000mm",
                     breathability="13", weight="407g", best_for_short="Ski touring, lightest option"),
    ),

    # -----------------------------------------------------------
    # Ski pants (men's) — added 2026-11-13. DRAFT: sourced from UPLND
    # reference pages, not yet confirmed against the physical in-store
    # tags. See README.md item 23 before treating any of this 5 as final.
    # -----------------------------------------------------------
    dict(
        slug="vassi-gtx-pro-ii-bib",
        category="pants", subcategory="shell", gender="mens",
        activity_tags=["Ski"],
        name_en="Vassi GTX Pro II Bib Men",
        name_jp="ヴァッシ ゴアテックス プロ II ビブ〔メンズ〕",
        model_number="608576",
        price="¥99,000",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Vassi GTX Pro II freeride ski bib — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET 13.5"),
            ("Weight (L)", "680g"),
            ("Style", "Bib"),
        ],
        about=("The bib version of Haglöfs' top-of-line Vassi freeride series, for skiers who want maximum snow "
               "protection and no gap at the waist. The same 3-layer GORE-TEX Pro shell as the Pro II jacket, with "
               "stretch cross-back suspenders and stretch side panels so it moves with you on technical terrain."),
        features=[
            "Bib design with stretch cross-back suspenders",
            "Stretch upper side panels",
            "2 zippered chest pockets",
            "2 zippered thigh pockets",
            "2-way zippered thigh vents",
            "Long zippered leg vents with adjustable, rubber-grip gaiters",
            "Articulated (3D-cut) knees",
            "Edge guards",
            "RECCO® reflector for avalanche rescue search",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer GORE-TEX Pro, 100% recycled polyamide, 70 denier (denier = fabric thickness; higher = tougher, more durable)"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "13.5 — lower RET = more breathable"),
            ("Weight", "680g (men's size L)"),
        ],
        size_headers=["Size", "Waist", "Hip", "Thigh width", "Hem width", "Inseam"],
        size_rows=[
            ["S", "96.0", "108.0", "74.5", "53.5", "78.5"],
            ["M", "102.0", "114.0", "77.5", "55.0", "79.5"],
            ["L", "108.0", "120.0", "80.5", "56.0", "80.5"],
            ["XL", "114.0", "126.0", "83.5", "57.0", "81.0"],
        ],
        size_note="All measurements in cm, garment laid flat. Multiply by 0.39 for an approximate inch value.",
        colors=["Purple Night", "True Black", "Chlorophyll Green"],
        sizes=["S", "M", "L", "XL"],
        best_for="Freeride & backcountry skiing — maximum protection, bib design",
        images=[
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-purple-night-front.webp",
             "alt": "Vassi GTX Pro II Bib, Purple Night colorway, front",
             "caption": "Purple Night — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-purple-night-back.webp",
             "alt": "Vassi GTX Pro II Bib, Purple Night colorway, back",
             "caption": "Purple Night — Back"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-true-black-front.webp",
             "alt": "Vassi GTX Pro II Bib, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-true-black-back.webp",
             "alt": "Vassi GTX Pro II Bib, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-chlorophyll-green-front.webp",
             "alt": "Vassi GTX Pro II Bib, Chlorophyll Green colorway, front",
             "caption": "Chlorophyll Green — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-chlorophyll-green-back.webp",
             "alt": "Vassi GTX Pro II Bib, Chlorophyll Green colorway, back",
             "caption": "Chlorophyll Green — Back"},
        ],
        card_tag="Freeride Bib",
        card_name="Vassi GTX Pro II Bib",
        mini_specs=["GORE-TEX Pro", "28,000mm", "680g"],
        thumb_src="assets/img/vassi-gtx-pro-ii-bib-purple-night-front.webp",
        thumb_alt="Vassi GTX Pro II Bib",
        radar_scores=[3, 5, 5, 4, 2],
        radar_alt="Vassi GTX Pro II Bib fit chart: strongest for powder and off-piste",
        compare=dict(shell_insulation="GORE-TEX Pro 3L / Shell only", waterproof="28,000mm",
                     breathability="13.5", weight="680g", best_for_short="Freeride & backcountry"),
    ),
    dict(
        slug="vassi-gtx-ii-pant",
        category="pants", subcategory="shell", gender="mens",
        activity_tags=["Ski"],
        name_en="Vassi GTX II Pant Men",
        name_jp="ヴァッシ ゴアテックス II パンツ〔メンズ〕",
        model_number="608575",
        price="¥82,500",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Vassi GTX II freeride ski pant — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET 20"),
            ("Weight (L)", "610g"),
            ("Style", "Pant"),
        ],
        about=("The pant counterpart to Haglöfs' everyday Vassi GTX II jacket. A 3-layer GORE-TEX shell gives "
               "waterproof, windproof protection in a durable 75-denier fabric — a strong all-round choice for "
               "resort and backcountry skiing alike."),
        features=[
            "Velcro-adjustable waist with belt loops",
            "2-way zippered thigh ventilation",
            "Zippered thigh pocket",
            "Articulated (shaped) knees",
            "Adjustable, rubber-grip gaiters",
            "Edge guards",
            "RECCO® reflector for avalanche rescue search",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer GORE-TEX, 100% recycled polyester, 75 denier (denier = fabric thickness; higher = tougher, more durable)"),
            ("Membrane", "GORE-TEX ePE laminate (a 2-layer waterproof membrane)"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "20 — lower RET = more breathable; 20 is a solid everyday resort/freeride level"),
            ("Weight", "610g (men's size L)"),
        ],
        size_headers=["Size", "Waist", "Hip", "Thigh width", "Hem width", "Inseam"],
        size_rows=[
            ["S", "86.5", "100.0", "67.0", "53.5", "82.0"],
            ["M", "92.5", "106.0", "70.0", "55.0", "83.0"],
            ["L", "98.5", "112.0", "73.0", "56.0", "84.0"],
            ["XL", "104.5", "118.0", "76.0", "57.0", "84.5"],
        ],
        size_note="All measurements in cm, garment laid flat. Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Tarn Blue", "Chalk Beige"],
        sizes=["S", "M", "L", "XL"],
        best_for="Everyday resort & freeride skiing — great all-round value",
        card_tag="Freeride Shell",
        card_name="Vassi GTX II Pant",
        mini_specs=["GORE-TEX", "28,000mm", "610g"],
        images=[
            {"src": "../assets/img/vassi-gtx-ii-pant-true-black-front.webp", "alt": "Vassi GTX II Pant, True Black colorway, front", "caption": "True Black — Front"},
            {"src": "../assets/img/vassi-gtx-ii-pant-true-black-back.webp", "alt": "Vassi GTX II Pant, True Black colorway, back", "caption": "True Black — Back"},
            {"src": "../assets/img/vassi-gtx-ii-pant-tarn-blue-front.webp", "alt": "Vassi GTX II Pant, Tarn Blue colorway, front", "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/vassi-gtx-ii-pant-tarn-blue-back.webp", "alt": "Vassi GTX II Pant, Tarn Blue colorway, back", "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/vassi-gtx-ii-pant-chalk-beige-front.webp", "alt": "Vassi GTX II Pant, Chalk Beige colorway, front", "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/vassi-gtx-ii-pant-chalk-beige-back.webp", "alt": "Vassi GTX II Pant, Chalk Beige colorway, back", "caption": "Chalk Beige — Back"},
        ],
        thumb_src="assets/img/vassi-gtx-ii-pant-true-black-front.webp",
        thumb_alt="Vassi GTX II Pant",
        radar_scores=[3, 4, 4, 3, 3],
        radar_alt="Vassi GTX II Pant fit chart: balanced, strongest for powder and off-piste",
        compare=dict(shell_insulation="GORE-TEX 3L / Shell only", waterproof="28,000mm",
                     breathability="20", weight="610g", best_for_short="Freeride, everyday value"),
    ),
    dict(
        slug="alper-proof-pant",
        category="pants", subcategory="shell", gender="mens",
        activity_tags=["Ski"],
        name_en="Alper Proof Pant Men",
        name_jp="アルパー プルーフ パンツ〔メンズ〕",
        model_number="607939",
        price="¥50,600",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Alper Proof all-mountain ski pant — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "20,000mm"),
            ("Breathability", "20,000 g/m²/24h"),
            ("Weight (L)", "510g"),
            ("Style", "Pant"),
        ],
        about=("The pant counterpart to Haglöfs' value-focused Alper Proof jacket, built with the brand's in-house "
               "PROOF™ Pro waterproof fabric. Covers the everyday ski-resort essentials — ventilation, a snow "
               "gaiter, Kevlar-reinforced edge guards — without the price tag of a GORE-TEX shell."),
        features=[
            "Zippered thigh ventilation",
            "Snow gaiter with stretch webbing and rubber grip",
            "Velcro waist adjustment with belt loops",
            "3D-formed (articulated) knees for mobility",
            "Kevlar-reinforced edge guards",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer PROOF™ Pro, 100% recycled polyester"),
            ("Waterproofness", "20,000mm"),
            ("Breathability", "20,000 g/m²/24h (higher number = more breathable; a solid everyday resort level)"),
            ("Weight", "510g (men's size L)"),
        ],
        size_headers=["Size", "Waist", "Hip", "Thigh width", "Leg opening", "Inseam"],
        size_rows=[
            ["S", "87.0", "102.0", "68.5", "53.5", "82.5"],
            ["M", "93.0", "108.0", "71.5", "55.0", "83.5"],
            ["L", "99.0", "114.0", "74.5", "56.0", "84.5"],
            ["XL", "105.0", "120.0", "77.5", "57.0", "85.0"],
        ],
        size_note="All measurements in cm, garment laid flat. Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Tarn Blue", "Seaweed Green"],
        sizes=["S", "M", "L", "XL"],
        best_for="All-mountain resort skiing — best value shell in this lineup",
        card_tag="All-Mountain Shell",
        card_name="Alper Proof Pant",
        mini_specs=["PROOF™ Pro", "20,000mm", "510g"],
        images=[
            {"src": "../assets/img/alper-proof-pant-true-black-front.webp", "alt": "Alper Proof Pant, True Black colorway, front", "caption": "True Black — Front"},
            {"src": "../assets/img/alper-proof-pant-true-black-back.webp", "alt": "Alper Proof Pant, True Black colorway, back", "caption": "True Black — Back"},
            {"src": "../assets/img/alper-proof-pant-tarn-blue-front.webp", "alt": "Alper Proof Pant, Tarn Blue colorway, front", "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/alper-proof-pant-tarn-blue-back.webp", "alt": "Alper Proof Pant, Tarn Blue colorway, back", "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/alper-proof-pant-seaweed-green-front.webp", "alt": "Alper Proof Pant, Seaweed Green colorway, front", "caption": "Seaweed Green — Front"},
            {"src": "../assets/img/alper-proof-pant-seaweed-green-back.webp", "alt": "Alper Proof Pant, Seaweed Green colorway, back", "caption": "Seaweed Green — Back"},
        ],
        thumb_src="assets/img/alper-proof-pant-true-black-front.webp",
        thumb_alt="Alper Proof Pant",
        radar_scores=[3, 3, 3, 3, 3],
        radar_alt="Alper Proof Pant fit chart: evenly balanced all-around",
        compare=dict(shell_insulation="PROOF™ Pro 3L / Shell only", waterproof="20,000mm",
                     breathability="— (breathability 20,000g/m²/24h)", weight="510g", best_for_short="All-mountain, best value"),
    ),
    dict(
        slug="latnja-gtx-insulated-pant",
        category="pants", subcategory="insulated", gender="mens",
        activity_tags=["Ski"],
        name_en="Latnja GTX Insulated Pant Men",
        name_jp="ラティニャ ゴアテックス インシュレイテッド パンツ〔メンズ〕",
        model_number="607470",
        price="¥59,400",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Latnja GTX Insulated ski pant — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET 13"),
            ("Weight (L)", "632g"),
            ("Style", "Pant"),
        ],
        about=("The pant counterpart to Haglöfs' insulated Latnja jacket, for genuinely cold resort days. A "
               "waterproof GORE-TEX 2-layer shell is paired with a lightweight Mimic SILVER fill, body-mapped so "
               "warmth is added where you need it most."),
        features=[
            "Adjustable waistband",
            "Spacious pockets",
            "Zippered ventilation",
            "Built-in snow gaiter",
            "Body-mapped insulation zones for targeted warmth",
        ],
        specs_rows=[
            ("Shell fabric", "75 denier, 100% recycled polyester / GORE-TEX® 2L ePE (denier = fabric thickness; ePE = a 2-layer waterproof membrane)"),
            ("Insulation", "100% recycled polyester / Mimic SILVER, body-mapped for targeted warmth"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "13 — lower RET = more breathable; this is a warm, cold-weather level"),
            ("Weight", "632g (men's size L)"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["True Black", "Tarn Blue", "Chalk Beige", "Chlorophyll Green"],
        sizes=["S", "M", "L", "XL"],
        best_for="Cold resort days — built-in insulation, no midlayer needed",
        card_tag="Insulated",
        card_name="Latnja GTX Insulated Pant",
        mini_specs=["GORE-TEX 2L", "28,000mm", "632g"],
        images=[
            {"src": "../assets/img/latnja-gtx-insulated-pant-true-black-front.webp", "alt": "Latnja GTX Insulated Pant, True Black colorway, front", "caption": "True Black — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-true-black-back.webp", "alt": "Latnja GTX Insulated Pant, True Black colorway, back", "caption": "True Black — Back"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-tarn-blue-front.webp", "alt": "Latnja GTX Insulated Pant, Tarn Blue colorway, front", "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-tarn-blue-back.webp", "alt": "Latnja GTX Insulated Pant, Tarn Blue colorway, back", "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-chalk-beige-front.webp", "alt": "Latnja GTX Insulated Pant, Chalk Beige colorway, front", "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-chalk-beige-back.webp", "alt": "Latnja GTX Insulated Pant, Chalk Beige colorway, back", "caption": "Chalk Beige — Back"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-chlorophyll-green-front.webp", "alt": "Latnja GTX Insulated Pant, Chlorophyll Green colorway, front", "caption": "Chlorophyll Green — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-chlorophyll-green-back.webp", "alt": "Latnja GTX Insulated Pant, Chlorophyll Green colorway, back", "caption": "Chlorophyll Green — Back"},
        ],
        thumb_src="assets/img/latnja-gtx-insulated-pant-true-black-front.webp",
        thumb_alt="Latnja GTX Insulated Pant",
        radar_scores=[5, 2, 1, 2, 5],
        radar_alt="Latnja GTX Insulated Pant fit chart: strongest for resort skiing and cold weather",
        compare=dict(shell_insulation="GORE-TEX 2L / Insulated (body-mapped fill)", waterproof="28,000mm",
                     breathability="13", weight="632g", best_for_short="Cold-weather resort"),
    ),
    dict(
        slug="nallo-touring-gtx-pant",
        category="pants", subcategory="shell", gender="mens",
        activity_tags=["Ski", "Touring"],
        name_en="Nallo Touring GTX Pant Men",
        name_jp="ナロ ツーリング ゴアテックス パンツ〔メンズ〕",
        model_number="608335",
        price="¥82,500",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Nallo Touring GTX ski touring pant — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, touring"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET 13"),
            ("Weight (L)", "394g — lightest in series"),
            ("Style", "Pant"),
        ],
        about=("The pant counterpart to Haglöfs' Nallo Touring GTX jacket, built for ski touring rather than the "
               "lift line. A light 30-denier GORE-TEX ripstop shell keeps weight down, with a snow gaiter "
               "compatible with walk-mode ski boots and Twiceme® safety technology built in."),
        features=[
            "Side adjustable waist with velcro tabs and belt loops",
            "Side ventilation zips",
            "2 zippered thigh pockets",
            "Articulated, pre-shaped knees for mobility",
            "Snow gaiter compatible with walk-mode ski boots",
            "Edge guards",
            "Reflective brand logo for visibility",
            "Twiceme® technology — NFC tag shares medical/location info with first responders",
        ],
        specs_rows=[
            ("Shell fabric", "100% recycled polyamide, 30 denier, 3-layer GORE-TEX ripstop (denier = fabric thickness; higher = tougher, more durable)"),
            ("Lining", "100% polyamide"),
            ("Pocket mesh", "95% polyamide, 5% polyurethane"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "13 — lower RET = more breathable; this is a highly breathable, touring-friendly level"),
            ("Weight", "394g (men's size L)"),
        ],
        size_headers=["Size", "Waist", "Hip", "Inseam", "Thigh width", "Hem width"],
        size_rows=[
            ["S", "87.5", "103.0", "84.0", "69.0", "53.5"],
            ["M", "93.5", "109.0", "85.0", "72.0", "55.0"],
            ["L", "99.5", "115.0", "86.0", "75.0", "56.0"],
            ["XL", "105.5", "121.0", "86.5", "78.0", "57.0"],
        ],
        size_note="All measurements in cm, garment laid flat. Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Chalk Beige"],
        sizes=["S", "M", "L", "XL"],
        best_for="Ski touring & uphill travel — lightest option in this lineup",
        card_tag="Ski Touring Shell",
        card_name="Nallo Touring GTX Pant",
        mini_specs=["GORE-TEX", "28,000mm", "394g"],
        images=[
            {"src": "../assets/img/nallo-touring-gtx-pant-true-black-front.webp", "alt": "Nallo Touring GTX Pant, True Black colorway, front", "caption": "True Black — Front"},
            {"src": "../assets/img/nallo-touring-gtx-pant-true-black-back.webp", "alt": "Nallo Touring GTX Pant, True Black colorway, back", "caption": "True Black — Back"},
            {"src": "../assets/img/nallo-touring-gtx-pant-chalk-beige-front.webp", "alt": "Nallo Touring GTX Pant, Chalk Beige colorway, front", "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/nallo-touring-gtx-pant-chalk-beige-back.webp", "alt": "Nallo Touring GTX Pant, Chalk Beige colorway, back", "caption": "Chalk Beige — Back"},
        ],
        thumb_src="assets/img/nallo-touring-gtx-pant-true-black-front.webp",
        thumb_alt="Nallo Touring GTX Pant",
        radar_scores=[3, 3, 4, 5, 1],
        radar_alt="Nallo Touring GTX Pant fit chart: strongest for touring, also strong off-piste",
        compare=dict(shell_insulation="GORE-TEX 3L ripstop / Shell only", waterproof="28,000mm",
                     breathability="13", weight="394g", best_for_short="Ski touring, lightest option"),
    ),
    # Women's jackets + pants — added 2026-11-13, corrected 2026-11-13 (round 2).
    # Model numbers + colors for the 4 "Vassi family" items are now confirmed against
    # Haglöfs' own current product pages (haglofs.com) and matched to the in-store
    # photo filename prefixes. NOTE: the physical in-store photos for these 4 Vassi
    # items were lost on our side to a technical issue and are not yet re-attached —
    # see README item 27. Prices are still DKK/EUR-sourced estimates, not confirmed JPY.
    dict(
        slug="vassi-gtx-pro-ii-women",
        category="jackets", subcategory="shell", gender="womens",
        activity_tags=["Ski"],
        name_en="Vassi GTX Pro II Jacket Women",
        name_jp="ヴァッシ ゴアテックス プロ II ジャケット〔レディース〕",
        model_number="608582",
        price="¥126,500",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Vassi GTX Pro II women's freeride ski jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET 13.5"),
            ("Weight (M)", "580g"),
            ("Hood", "Helmet-compatible"),
        ],
        about=("The women's version of Haglöfs' top-of-line Vassi freeride jacket, for skiers who split their time "
               "between resort laps and backcountry lines. A 3-layer GORE-TEX Pro shell — Haglöfs' most protective, "
               "most breathable waterproof fabric — handles deep snow, high wind and long days without overheating."),
        features=[
            "3-way adjustable, helmet-compatible hood with chin guard",
            "2-way slanted zippered pit-zip ventilation",
            "2 zippered front pockets, 2 chest pockets (one with a goggle wipe)",
            "Ski-pass pocket on the sleeve",
            "2 open mesh inner pockets",
            "Integrated stretch snow skirt with rubber grip",
            "Articulated sleeves with velcro-adjustable cuffs",
            "Cord-adjustable hem",
            "2-way center-front zipper",
            "RECCO® reflector for avalanche rescue search",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer GORE-TEX Pro, 100% recycled polyamide, 70 denier, PFAS-free DWR (denier = fabric thickness; higher = tougher, more durable)"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "13.5 — lower RET = more breathable"),
            ("Weight", "580g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "103.0", "96.5", "108.0", "75.0", "75.0"],
            ["S", "109.0", "102.5", "114.0", "76.0", "76.5"],
            ["M", "115.0", "108.5", "120.0", "77.0", "78.0"],
            ["L", "121.0", "114.5", "126.0", "78.0", "79.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black / Chlorophyll Green", "Maroon Trail / Misty Mauve"],
        sizes=["XS", "S", "M", "L"],
        best_for="Freeride & backcountry skiing — deep snow, long days, technical terrain",
        images=[
            {"src": "../assets/img/vassi-gtx-pro-ii-women-true-black-chlorophyll-green-front.webp",
             "alt": "Vassi GTX Pro II Jacket Women, True Black / Chlorophyll Green colorway, front",
             "caption": "True Black / Chlorophyll Green — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-women-true-black-chlorophyll-green-back.webp",
             "alt": "Vassi GTX Pro II Jacket Women, True Black / Chlorophyll Green colorway, back",
             "caption": "True Black / Chlorophyll Green — Back"},
            {"src": "../assets/img/vassi-gtx-pro-ii-women-maroon-trail-misty-mauve-front.webp",
             "alt": "Vassi GTX Pro II Jacket Women, Maroon Trail / Misty Mauve colorway, front",
             "caption": "Maroon Trail / Misty Mauve — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-women-maroon-trail-misty-mauve-back.webp",
             "alt": "Vassi GTX Pro II Jacket Women, Maroon Trail / Misty Mauve colorway, back",
             "caption": "Maroon Trail / Misty Mauve — Back"},
        ],
        thumb_src="assets/img/vassi-gtx-pro-ii-women-true-black-chlorophyll-green-front.webp",
        thumb_alt="Vassi GTX Pro II Jacket Women",
        card_tag="Freeride Shell",
        card_name="Vassi GTX Pro II Jacket Women",
        mini_specs=["GORE-TEX Pro", "28,000mm", "580g"],
        radar_scores=[3, 5, 5, 4, 2],
        radar_alt="Vassi GTX Pro II Jacket Women fit chart: strongest for powder and off-piste",
        compare=dict(shell_insulation="GORE-TEX Pro 3L / Shell only", waterproof="28,000mm",
                     breathability="13.5", weight="580g", best_for_short="Freeride & backcountry"),
    ),
    dict(
        slug="vassi-gtx-pro-ii-bib-women",
        category="pants", subcategory="shell", gender="womens",
        activity_tags=["Ski"],
        name_en="Vassi GTX Pro II Bib Women",
        name_jp="ヴァッシ ゴアテックス プロ II ビブ〔レディース〕",
        model_number="608581",
        price="¥99,000",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Vassi GTX Pro II women's freeride ski bib — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "RET 13.5"),
            ("Weight", "620g"),
            ("Style", "Bib"),
        ],
        about=("The women's version of Haglöfs' top-of-line Vassi freeride bib. A 3-layer GORE-TEX Pro shell with "
               "Kevlar reinforcement in key areas handles deep snow and long days, with a relaxed fit from the knees "
               "down and elastic crossed suspenders."),
        features=[
            "Hard-wearing reinforcements in key areas",
            "Split chest pockets",
            "Stretchy side panels",
            "2 zippered bellow pockets, one with a transceiver loop",
            "2-way zippered thigh ventilation with drop seat",
            "Adjustable snow gaiters with elastic webbing, snap and rubber grip",
            "Elastic crossed suspenders",
            "RECCO® reflector for avalanche rescue search",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer GORE-TEX Pro, 100% recycled polyamide, 70 denier, PFAS-free DWR, with Kevlar reinforcement in key areas"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "13.5 — lower RET = more breathable"),
            ("Weight", "620g (women's size M)"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["True Black", "Dew Green", "Misty Mauve"],
        sizes=["XS", "S", "M", "L"],
        best_for="Freeride skiing & snowboarding — technical bib for deep snow and long days",
        images=[
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-women-true-black-front.webp",
             "alt": "Vassi GTX Pro II Bib Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-women-true-black-back.webp",
             "alt": "Vassi GTX Pro II Bib Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-women-dew-green-front.webp",
             "alt": "Vassi GTX Pro II Bib Women, Dew Green colorway, front",
             "caption": "Dew Green — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-women-dew-green-back.webp",
             "alt": "Vassi GTX Pro II Bib Women, Dew Green colorway, back",
             "caption": "Dew Green — Back"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-women-misty-mauve-front.webp",
             "alt": "Vassi GTX Pro II Bib Women, Misty Mauve colorway, front",
             "caption": "Misty Mauve — Front"},
            {"src": "../assets/img/vassi-gtx-pro-ii-bib-women-misty-mauve-back.webp",
             "alt": "Vassi GTX Pro II Bib Women, Misty Mauve colorway, back",
             "caption": "Misty Mauve — Back"},
        ],
        thumb_src="assets/img/vassi-gtx-pro-ii-bib-women-true-black-front.webp",
        thumb_alt="Vassi GTX Pro II Bib Women",
        card_tag="Freeride Bib",
        card_name="Vassi GTX Pro II Bib Women",
        mini_specs=["GORE-TEX Pro", "28,000mm", "620g"],
        radar_scores=[3, 5, 5, 4, 2],
        radar_alt="Vassi GTX Pro II Bib Women fit chart: strongest for powder and off-piste",
        compare=dict(shell_insulation="GORE-TEX Pro 3L / Shell only", waterproof="28,000mm",
                     breathability="13.5", weight="620g", best_for_short="Freeride & backcountry"),
    ),
    dict(
        slug="vassi-gtx-ii-women",
        category="jackets", subcategory="shell", gender="womens",
        activity_tags=["Ski"],
        name_en="Vassi GTX II Jacket Women",
        name_jp="ヴァッシ ゴアテックス II ジャケット〔レディース〕",
        model_number="608578",
        price="¥93,500",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Vassi GTX II women's freeride ski jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm (brand rating for this shell; not restated on this product's own page)"),
            ("Breathability", "Not stated on this product's page"),
            ("Weight (M)", "590g"),
            ("Hood", "Helmet-compatible"),
        ],
        about=("The women's, everyday version of Haglöfs' Vassi freeride series. A 3-layer GORE-TEX ePE shell gives "
               "waterproof, windproof, breathable protection with an integrated powder skirt — a strong all-round "
               "choice for resort and backcountry skiing alike."),
        features=[
            "Large helmet-compatible hood",
            "Integrated powder skirt",
            "Large zippered ventilation",
            "Waterproof, windproof and breathable construction",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer GORE-TEX ePE laminate, PFAS-free DWR (denier not stated on this product's page)"),
            ("Waterproofness", "Not restated on this product's page — likely the same 28,000mm rating as the men's Vassi GTX II Jacket; worth confirming"),
            ("Breathability", "Not stated on this product's page"),
            ("Weight", "590g (women's size M)"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["Tarn Blue", "Dew Green", "Misty Mauve"],
        sizes=["XS", "S", "M", "L"],
        best_for="Everyday resort & freeride skiing — great all-round value",
        images=[
            {"src": "../assets/img/vassi-gtx-ii-women-tarn-blue-front.webp",
             "alt": "Vassi GTX II Jacket Women, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/vassi-gtx-ii-women-tarn-blue-back.webp",
             "alt": "Vassi GTX II Jacket Women, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/vassi-gtx-ii-women-dew-green-front.webp",
             "alt": "Vassi GTX II Jacket Women, Dew Green colorway, front",
             "caption": "Dew Green — Front"},
            {"src": "../assets/img/vassi-gtx-ii-women-dew-green-back.webp",
             "alt": "Vassi GTX II Jacket Women, Dew Green colorway, back",
             "caption": "Dew Green — Back"},
            {"src": "../assets/img/vassi-gtx-ii-women-misty-mauve-front.webp",
             "alt": "Vassi GTX II Jacket Women, Misty Mauve colorway, front",
             "caption": "Misty Mauve — Front"},
            {"src": "../assets/img/vassi-gtx-ii-women-misty-mauve-back.webp",
             "alt": "Vassi GTX II Jacket Women, Misty Mauve colorway, back",
             "caption": "Misty Mauve — Back"},
        ],
        thumb_src="assets/img/vassi-gtx-ii-women-tarn-blue-front.webp",
        thumb_alt="Vassi GTX II Jacket Women",
        card_tag="Freeride Shell",
        card_name="Vassi GTX II Jacket Women",
        mini_specs=["GORE-TEX", "590g"],
        radar_scores=[3, 4, 4, 3, 3],
        radar_alt="Vassi GTX II Jacket Women fit chart: balanced, strongest for powder and off-piste",
        compare=dict(shell_insulation="GORE-TEX 3L / Shell only", waterproof="28,000mm (assumed)",
                     breathability="— (not stated)", weight="590g", best_for_short="Freeride, everyday value"),
    ),
    dict(
        slug="vassi-gtx-ii-pant-women",
        category="pants", subcategory="shell", gender="womens",
        activity_tags=["Ski"],
        name_en="Vassi GTX II Pant Women",
        name_jp="ヴァッシ ゴアテックス II パンツ〔レディース〕",
        model_number="608580",
        price="¥82,500",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Vassi GTX II women's freeride ski pant — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm (assumed, same shell as the men's version)"),
            ("Breathability", "Not stated on this product's page"),
            ("Weight", "580g"),
            ("Style", "Pant"),
        ],
        about=("The women's, everyday version of Haglöfs' Vassi freeride pant. A 3-layer GORE-TEX ePE shell gives "
               "waterproof, windproof protection with long zippered ventilation and adjustable gaiters — a strong "
               "all-round choice for resort and backcountry skiing alike."),
        features=[
            "Long zippered thigh ventilation",
            "Adjustable snow gaiters",
            "Designed for freeride skiing and snowboarding, including a day in the backcountry",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer GORE-TEX ePE laminate, PFAS-free DWR (denier not stated on this product's page)"),
            ("Waterproofness", "Not restated on this product's page — likely the same 28,000mm rating as the men's Vassi GTX II Pant; worth confirming"),
            ("Breathability", "Not stated on this product's page"),
            ("Weight", "580g (women's size M)"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["True Black", "Tarn Blue", "Chalk Beige"],
        sizes=["XS", "S", "M", "L"],
        best_for="Everyday resort & freeride skiing — great all-round value",
        images=[
            {"src": "../assets/img/vassi-gtx-ii-pant-women-true-black-front.webp",
             "alt": "Vassi GTX II Pant Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/vassi-gtx-ii-pant-women-true-black-back.webp",
             "alt": "Vassi GTX II Pant Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/vassi-gtx-ii-pant-women-tarn-blue-front.webp",
             "alt": "Vassi GTX II Pant Women, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/vassi-gtx-ii-pant-women-tarn-blue-back.webp",
             "alt": "Vassi GTX II Pant Women, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/vassi-gtx-ii-pant-women-chalk-beige-front.webp",
             "alt": "Vassi GTX II Pant Women, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/vassi-gtx-ii-pant-women-chalk-beige-back.webp",
             "alt": "Vassi GTX II Pant Women, Chalk Beige colorway, back",
             "caption": "Chalk Beige — Back"},
        ],
        thumb_src="assets/img/vassi-gtx-ii-pant-women-true-black-front.webp",
        thumb_alt="Vassi GTX II Pant Women",
        card_tag="Freeride Shell",
        card_name="Vassi GTX II Pant Women",
        mini_specs=["GORE-TEX", "580g"],
        radar_scores=[3, 4, 4, 3, 3],
        radar_alt="Vassi GTX II Pant Women fit chart: balanced, strongest for powder and off-piste",
        compare=dict(shell_insulation="GORE-TEX 3L / Shell only", waterproof="28,000mm (assumed)",
                     breathability="— (not stated)", weight="580g", best_for_short="Freeride, everyday value"),
    ),
    dict(
        slug="alper-proof-women",
        category="jackets", subcategory="shell", gender="womens",
        activity_tags=["Ski"],
        name_en="Alper Proof Jacket Women",
        name_jp="アルパー プルーフ ジャケット〔レディース〕",
        model_number="607937",
        price="¥59,400",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Alper Proof women's all-mountain ski jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "20,000mm (assumed, same PROOF™ Pro shell as the men's version)"),
            ("Breathability", "20,000 g/m²/24h (assumed)"),
            ("Weight (M)", "620g"),
            ("Hood", "Helmet-compatible"),
        ],
        about=("The women's version of Haglöfs' value-focused all-mountain jacket, built with the brand's in-house "
               "PROOF™ Pro waterproof fabric. Covers the everyday ski-resort essentials — helmet-compatible hood, "
               "ventilation, snow skirt — without the price tag of a GORE-TEX shell."),
        features=[
            "Snow skirt",
            "Helmet-compatible hood",
            "Ski-pass pocket on the sleeve",
            "Underarm vents",
            "Articulated sleeves",
            "Adjustable cuffs",
            "2-way front zipper",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer PROOF™ Pro, described as soft and breathable (denier not stated on this product's page)"),
            ("Waterproofness / Breathability", "Listed on the product page only as a combined \"20k/20k\" rating — likely 20,000mm / 20,000 g/m²/24h, matching the men's Alper Proof Jacket; worth confirming"),
            ("Weight", "620g (women's size M)"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["True Black", "Teak Brown", "Dew Green / Chlorophyll Green", "Maroon Trail / Misty Mauve"],
        sizes=["XS", "S", "M", "L"],
        best_for="All-mountain resort skiing — best value shell in this lineup",
        images=[
            {"src": "../assets/img/alper-proof-women-true-black-front.webp",
             "alt": "Alper Proof Jacket Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/alper-proof-women-teak-brown-front.webp",
             "alt": "Alper Proof Jacket Women, Teak Brown colorway, front",
             "caption": "Teak Brown — Front"},
            {"src": "../assets/img/alper-proof-women-dew-green-chlorophyll-green-front.webp",
             "alt": "Alper Proof Jacket Women, Dew Green / Chlorophyll Green colorway, front",
             "caption": "Dew Green / Chlorophyll Green — Front"},
            {"src": "../assets/img/alper-proof-women-maroon-trail-misty-mauve-front.webp",
             "alt": "Alper Proof Jacket Women, Maroon Trail / Misty Mauve colorway, front",
             "caption": "Maroon Trail / Misty Mauve — Front"},
        ],
        thumb_src="assets/img/alper-proof-women-true-black-front.webp",
        thumb_alt="Alper Proof Jacket Women",
        card_tag="All-Mountain Shell",
        card_name="Alper Proof Jacket Women",
        mini_specs=["PROOF™ Pro", "20,000mm", "620g"],
        radar_scores=[3, 3, 3, 3, 3],
        radar_alt="Alper Proof Jacket Women fit chart: evenly balanced all-around",
        compare=dict(shell_insulation="PROOF™ Pro 3L / Shell only", waterproof="20,000mm (assumed)",
                     breathability="— (assumed 20,000g/m²/24h)", weight="620g", best_for_short="All-mountain, best value"),
    ),
    dict(
        slug="alper-proof-pant-women",
        category="pants", subcategory="shell", gender="womens",
        activity_tags=["Ski"],
        name_en="Alper Proof Pant Women",
        name_jp="アルパー プルーフ パンツ〔レディース〕",
        model_number="607938",
        price="¥50,600",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Alper Proof women's all-mountain ski pant — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "20,000mm (assumed, same PROOF™ Pro shell as the men's version)"),
            ("Breathability", "20,000 g/m²/24h (assumed)"),
            ("Weight", "500g"),
            ("Style", "Pant"),
        ],
        about=("The women's version of Haglöfs' value-focused all-mountain pant, built with the brand's in-house "
               "PROOF™ Pro waterproof fabric. Covers the everyday ski-resort essentials — ventilation, a snow "
               "gaiter, articulated knees — without the price tag of a GORE-TEX shell."),
        features=[
            "Built-in snow gaiters",
            "Zippered thigh ventilation",
            "Pre-shaped, articulated knees for mobility",
        ],
        specs_rows=[
            ("Shell fabric", "3-layer PROOF™ Pro, described as soft and breathable (denier not stated on this product's page)"),
            ("Waterproofness / Breathability", "Listed on the product page only as a combined \"20k/20k\" rating — likely 20,000mm / 20,000 g/m²/24h, matching the men's Alper Proof Pant; worth confirming"),
            ("Weight", "500g (women's size M)"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["True Black", "Tarn Blue", "Chlorophyll Green", "Maroon Trail"],
        sizes=["XS", "S", "M", "L"],
        best_for="All-mountain resort skiing — best value shell in this lineup",
        images=[
            {"src": "../assets/img/alper-proof-pant-women-true-black-front.webp",
             "alt": "Alper Proof Pant Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/alper-proof-pant-women-tarn-blue-front.webp",
             "alt": "Alper Proof Pant Women, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/alper-proof-pant-women-chlorophyll-green-front.webp",
             "alt": "Alper Proof Pant Women, Chlorophyll Green colorway, front",
             "caption": "Chlorophyll Green — Front"},
            {"src": "../assets/img/alper-proof-pant-women-maroon-trail-front.webp",
             "alt": "Alper Proof Pant Women, Maroon Trail colorway, front",
             "caption": "Maroon Trail — Front"},
        ],
        thumb_src="assets/img/alper-proof-pant-women-true-black-front.webp",
        thumb_alt="Alper Proof Pant Women",
        card_tag="All-Mountain Shell",
        card_name="Alper Proof Pant Women",
        mini_specs=["PROOF™ Pro", "20,000mm", "500g"],
        radar_scores=[3, 3, 3, 3, 3],
        radar_alt="Alper Proof Pant Women fit chart: evenly balanced all-around",
        compare=dict(shell_insulation="PROOF™ Pro 3L / Shell only", waterproof="20,000mm (assumed)",
                     breathability="— (assumed 20,000g/m²/24h)", weight="500g", best_for_short="All-mountain, best value"),
    ),
    dict(
        slug="latnja-gtx-insulated-women",
        category="jackets", subcategory="insulated", gender="womens",
        activity_tags=["Ski"],
        name_en="Latnja GTX Insulated Jacket Women",
        name_jp="ラティニャ ゴアテックス インシュレイテッド ジャケット〔レディース〕",
        model_number="607471",
        price="¥69,300",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Latnja GTX Insulated women's ski jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm"),
            ("Breathability", "Not stated on this product's page"),
            ("Weight (M)", "690g"),
            ("Hood", "Helmet-compatible"),
        ],
        about=("The women's version of Haglöfs' insulated Latnja jacket, for genuinely cold resort days. A "
               "waterproof GORE-TEX 2-layer shell is paired with a lightweight, body-mapped Mimic SILVER fill so "
               "warmth is added where you need it most without overheating on the move."),
        features=[
            "Helmet-compatible hood",
            "Slanted underarm ventilation",
            "Built-in snow skirt",
            "Perforated collar zones",
            "Articulated sleeves",
        ],
        specs_rows=[
            ("Shell fabric", "2-layer GORE-TEX ePE (denier not stated on this product's page)"),
            ("Insulation", "Lightweight, body-mapped fill (Mimic SILVER)"),
            ("Waterproofness", "28,000mm"),
            ("Breathability (RET)", "Not stated on this product's page"),
            ("Weight", "690g (women's size M)"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["True Black", "Tarn Blue", "Chalk Beige", "Chlorophyll Green"],
        sizes=["XS", "S", "M", "L"],
        best_for="Cold resort days — built-in insulation, no midlayer needed",
        images=[
            {"src": "../assets/img/latnja-gtx-insulated-women-true-black-front.webp",
             "alt": "Latnja GTX Insulated Jacket Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-women-tarn-blue-front.webp",
             "alt": "Latnja GTX Insulated Jacket Women, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-women-chalk-beige-front.webp",
             "alt": "Latnja GTX Insulated Jacket Women, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-women-chlorophyll-green-front.webp",
             "alt": "Latnja GTX Insulated Jacket Women, Chlorophyll Green colorway, front",
             "caption": "Chlorophyll Green — Front"},
        ],
        thumb_src="assets/img/latnja-gtx-insulated-women-true-black-front.webp",
        thumb_alt="Latnja GTX Insulated Jacket Women",
        card_tag="Insulated",
        card_name="Latnja GTX Insulated Jacket Women",
        mini_specs=["GORE-TEX 2L", "28,000mm", "690g"],
        radar_scores=[5, 2, 1, 2, 5],
        radar_alt="Latnja GTX Insulated Jacket Women fit chart: strongest for resort skiing and cold weather",
        compare=dict(shell_insulation="GORE-TEX 2L / Insulated (body-mapped fill)", waterproof="28,000mm",
                     breathability="— (not stated)", weight="690g", best_for_short="Cold-weather resort"),
    ),
    dict(
        slug="latnja-gtx-insulated-pant-women",
        category="pants", subcategory="insulated", gender="womens",
        activity_tags=["Ski"],
        name_en="Latnja GTX Insulated Pant Women",
        name_jp="ラティニャ ゴアテックス インシュレイテッド パンツ〔レディース〕",
        model_number="607472",
        price="¥59,400",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Latnja GTX Insulated women's ski pant — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, on mountain"],
        kf_items=[
            ("Waterproof", "28,000mm (assumed, same shell as the jacket)"),
            ("Breathability", "Not stated on this product's page"),
            ("Weight", "610g"),
            ("Style", "Pant"),
        ],
        about=("The women's version of Haglöfs' insulated Latnja pant, for genuinely cold resort days. A waterproof "
               "GORE-TEX 2-layer shell is paired with a lightweight, body-mapped insulation so warmth is added "
               "where you need it most without overheating."),
        features=[
            "High, adjustable waistband",
            "Roomy pockets",
            "Zippered ventilation",
            "Built-in snow gaiters",
            "Strategic reinforcements for extra durability",
        ],
        specs_rows=[
            ("Shell fabric", "2-layer GORE-TEX ePE, durably waterproof (denier not stated on this product's page)"),
            ("Insulation", "Lightweight, body-mapped fill (type not named on this product's page)"),
            ("Waterproofness", "Not restated on this product's page — likely the same 28,000mm rating as the jacket; worth confirming"),
            ("Breathability (RET)", "Not stated on this product's page"),
            ("Weight", "610g (women's size M)"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["True Black", "Tarn Blue", "Chalk Beige", "Chlorophyll Green"],
        sizes=["XS", "S", "M", "L"],
        best_for="Cold resort days — built-in insulation, no midlayer needed",
        images=[
            {"src": "../assets/img/latnja-gtx-insulated-pant-women-true-black-front.webp",
             "alt": "Latnja GTX Insulated Pant Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-women-tarn-blue-front.webp",
             "alt": "Latnja GTX Insulated Pant Women, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-women-chalk-beige-front.webp",
             "alt": "Latnja GTX Insulated Pant Women, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/latnja-gtx-insulated-pant-women-chlorophyll-green-front.webp",
             "alt": "Latnja GTX Insulated Pant Women, Chlorophyll Green colorway, front",
             "caption": "Chlorophyll Green — Front"},
        ],
        thumb_src="assets/img/latnja-gtx-insulated-pant-women-true-black-front.webp",
        thumb_alt="Latnja GTX Insulated Pant Women",
        card_tag="Insulated",
        card_name="Latnja GTX Insulated Pant Women",
        mini_specs=["GORE-TEX 2L", "610g"],
        radar_scores=[5, 2, 1, 2, 5],
        radar_alt="Latnja GTX Insulated Pant Women fit chart: strongest for resort skiing and cold weather",
        compare=dict(shell_insulation="GORE-TEX 2L / Insulated (body-mapped fill)", waterproof="28,000mm (assumed)",
                     breathability="— (not stated)", weight="610g", best_for_short="Cold-weather resort"),
    ),
    # New women's products added 2026-11-13 (round 2) — not in the original 8-item
    # women's list; mirrors the men's Nallo Touring GTX shell/spec data with
    # "(assumed)" flags where the women's-specific figure wasn't independently
    # confirmed. See README item 27.
    dict(
        slug="nallo-touring-gtx-women",
        category="jackets", subcategory="shell", gender="womens",
        activity_tags=["Ski", "Touring"],
        name_en="Nallo Touring GTX Jacket Women",
        name_jp="ナロ ツーリング ゴアテックス ジャケット〔レディース〕",
        model_number="608334",
        price="¥97,900",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Nallo Touring GTX women's ski touring jacket — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back / hood detail", "Worn, touring"],
        kf_items=[
            ("Waterproof", "28,000mm (assumed, same shell as the men's version)"),
            ("Breathability", "RET 13 (assumed)"),
            ("Weight", "407g (assumed, mirrors men's L)"),
            ("Hood", "Helmet-compatible"),
        ],
        about=("The women's version of Haglöfs' lightweight Nallo Touring GTX, built for ski touring rather than the "
               "lift line. The same 3-layer GORE-TEX ripstop shell as the men's jacket, with an angled front zip that "
               "keeps a midlayer pocket reachable even with a pack on, and Twiceme® safety technology, which shares "
               "medical and location information in an emergency via NFC."),
        features=[
            "Reflective brand logo for visibility",
            "Adjustable, helmet-compatible hood with laminated brim",
            "Angled front ventilation",
            "Large zippered chest pocket with an internal mesh pocket for a ski pass",
            "2-way center-front zip",
            "Internal pocket sized for climbing skins",
            "Articulated sleeves for freedom of movement",
            "Adjustable cuffs and hem",
            "Twiceme® technology — NFC tag shares medical/location info with first responders",
        ],
        specs_rows=[
            ("Shell fabric", "100% recycled polyamide, 30 denier, 3-layer GORE-TEX ripstop (assumed, mirrors men's version; denier = fabric thickness)"),
            ("Waterproofness", "28,000mm (assumed, mirrors men's version)"),
            ("Breathability (RET)", "13 (assumed, mirrors men's version) — lower RET = more breathable"),
            ("Weight", "407g (assumed, mirrors men's size L) — a women's-specific figure wasn't available from our reference source"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["Chalk Beige", "Misty Mauve"],
        sizes=["XS", "S", "M", "L"],
        best_for="Ski touring & uphill travel — lightest option in this lineup",
        images=[
            {"src": "../assets/img/nallo-touring-gtx-women-chalk-beige-front.webp",
             "alt": "Nallo Touring GTX Jacket Women, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/nallo-touring-gtx-women-misty-mauve-front.webp",
             "alt": "Nallo Touring GTX Jacket Women, Misty Mauve colorway, front",
             "caption": "Misty Mauve — Front"},
        ],
        thumb_src="assets/img/nallo-touring-gtx-women-chalk-beige-front.webp",
        thumb_alt="Nallo Touring GTX Jacket Women",
        card_tag="Ski Touring Shell",
        card_name="Nallo Touring GTX Jacket Women",
        mini_specs=["GORE-TEX", "28,000mm", "407g"],
        radar_scores=[3, 3, 4, 5, 1],
        radar_alt="Nallo Touring GTX Jacket Women fit chart: strongest for touring, also strong off-piste",
        compare=dict(shell_insulation="GORE-TEX 3L ripstop / Shell only", waterproof="28,000mm (assumed)",
                     breathability="13 (assumed)", weight="407g (assumed)", best_for_short="Ski touring, lightest option"),
    ),
    dict(
        slug="nallo-touring-gtx-pant-women",
        category="pants", subcategory="shell", gender="womens",
        activity_tags=["Ski", "Touring"],
        name_en="Nallo Touring GTX Pant Women",
        name_jp="ナロ ツーリング ゴアテックス パンツ〔レディース〕",
        model_number="608336",
        price="¥82,500",
        price_note=" (tax included) — final total confirmed at checkout",
        meta_desc="Haglöfs Nallo Touring GTX women's ski touring pant — specs, features and size chart for international customers.",
        gallery_labels=["Front", "Back", "Worn, touring"],
        kf_items=[
            ("Waterproof", "28,000mm (assumed, same shell as the men's version)"),
            ("Breathability", "RET 13 (assumed)"),
            ("Weight", "394g (assumed, mirrors men's L)"),
            ("Style", "Pant"),
        ],
        about=("The women's version of Haglöfs' lightweight Nallo Touring GTX pant, built for ski touring rather than "
               "the lift line. A light 30-denier GORE-TEX ripstop shell keeps weight down, with a snow gaiter "
               "compatible with walk-mode ski boots and Twiceme® safety technology built in."),
        features=[
            "Side adjustable waist with velcro tabs and belt loops",
            "Side ventilation zips",
            "2 zippered thigh pockets",
            "Articulated, pre-shaped knees for mobility",
            "Snow gaiter compatible with walk-mode ski boots",
            "Edge guards",
            "Reflective brand logo for visibility",
            "Twiceme® technology — NFC tag shares medical/location info with first responders",
        ],
        specs_rows=[
            ("Shell fabric", "100% recycled polyamide, 30 denier, 3-layer GORE-TEX ripstop (assumed, mirrors men's version; denier = fabric thickness)"),
            ("Waterproofness", "28,000mm (assumed, mirrors men's version)"),
            ("Breathability (RET)", "13 (assumed, mirrors men's version) — lower RET = more breathable"),
            ("Weight", "394g (assumed, mirrors men's size L) — a women's-specific figure wasn't available from our reference source"),
        ],
        size_headers=None,
        size_rows=None,
        size_note="A full cm size chart for this item wasn't available from our reference source — ask staff in store for exact measurements.",
        colors=["True Black", "Chalk Beige"],
        sizes=["XS", "S", "M", "L"],
        best_for="Ski touring & uphill travel — lightest option in this lineup",
        images=[
            {"src": "../assets/img/nallo-touring-gtx-pant-women-true-black-front.webp",
             "alt": "Nallo Touring GTX Pant Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/nallo-touring-gtx-pant-women-chalk-beige-front.webp",
             "alt": "Nallo Touring GTX Pant Women, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
        ],
        thumb_src="assets/img/nallo-touring-gtx-pant-women-true-black-front.webp",
        thumb_alt="Nallo Touring GTX Pant Women",
        card_tag="Ski Touring Shell",
        card_name="Nallo Touring GTX Pant Women",
        mini_specs=["GORE-TEX", "28,000mm", "394g"],
        radar_scores=[3, 3, 4, 5, 1],
        radar_alt="Nallo Touring GTX Pant Women fit chart: strongest for touring, also strong off-piste",
        compare=dict(shell_insulation="GORE-TEX 3L ripstop / Shell only", waterproof="28,000mm (assumed)",
                     breathability="13 (assumed)", weight="394g (assumed)", best_for_short="Ski touring, lightest option"),
    ),

    dict(
        slug="spitz-down-hood",
        category="jackets", subcategory="insulated", gender="mens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs H DOWN Platinum"),
            ("Fill power", "800 fill power (90/10 down/feather)"),
            ("Water resistance", "Haglöfs' top hydrophobic treatment, developed with Nikwax — rated to withstand roughly 10,000 minutes (about a week) of continuous wet exposure in industry shake testing, roughly double the H DOWN Gold used elsewhere in this room"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
        ],
        name_en="Spitz Down Hood Men",
        model_number="607459",
        price="¥58,300",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Spitz Down Hood — top-tier 800 fill-power H DOWN Platinum hooded jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Fill", "800 fill-power H DOWN Platinum, hydrophobic"),
            ("Weight", "654g (men's size L)"),
            ("Pockets", "Zippered hand pockets"),
            ("Hood", "Yes, adjustable, helmet-compatible"),
        ],
        about=("Haglöfs' warmest packable hood, built around 800 fill-power H DOWN Platinum — the brand's top "
               "insulation grade, treated with its most durable hydrophobic finish for conditions where ROC "
               "Flash's H DOWN Gold wouldn't be enough. A helmet-compatible hood and a windproof recycled-"
               "polyester shell make this a jacket for genuinely cold, exposed days — belaying, high-altitude "
               "trekking, or simply the coldest mornings of the season."),
        features=[
            "800 fill-power H DOWN Platinum, Haglöfs' warmest and most water-resistant down grade",
            "Adjustable, helmet-compatible hood",
            "100% recycled polyester 30D shell, PFC-free DWR finish",
            "Regular, straight fit with room to layer underneath",
            "Elastic cuffs seal in warmth",
            "Zippered hand pockets",
            "bluesign-approved fabric",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyester, 30D, PFC-free DWR"),
            ("Insulation", "800 fill-power H DOWN Platinum (hydrophobic)"),
            ("Water repellency", "DWR only — not a waterproof jacket; the down treatment delays wetting out far longer than untreated down"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "654g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "116.0", "104.0", "78.0", "86.5"],
            ["M", "122.0", "110.0", "79.0", "88.0"],
            ["L", "128.0", "116.0", "80.0", "89.5"],
            ["XL", "134.0", "122.0", "81.0", "91.0"],
            ["XXL", "140.0", "128.0", "82.0", "92.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["Northern Blue", "Tarn Blue", "True Black", "Dew Green"],
        sizes=["S", "M", "L", "XL"],
        best_for="Haglöfs' warmest packable hood — belaying, high-altitude trekking, or the coldest days of the season",
        images=[
            {"src": "../assets/img/spitz-down-hood-northern-blue-front.webp",
             "alt": "Spitz Down Hood, Northern Blue colorway, front",
             "caption": "Northern Blue — Front"},
            {"src": "../assets/img/spitz-down-hood-northern-blue-back.webp",
             "alt": "Spitz Down Hood, Northern Blue colorway, back",
             "caption": "Northern Blue — Back"},
            {"src": "../assets/img/spitz-down-hood-tarn-blue-front.webp",
             "alt": "Spitz Down Hood, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/spitz-down-hood-tarn-blue-back.webp",
             "alt": "Spitz Down Hood, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/spitz-down-hood-true-black-front.webp",
             "alt": "Spitz Down Hood, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/spitz-down-hood-true-black-back.webp",
             "alt": "Spitz Down Hood, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/spitz-down-hood-dew-green-front.webp",
             "alt": "Spitz Down Hood, Dew Green colorway, front",
             "caption": "Dew Green — Front"},
            {"src": "../assets/img/spitz-down-hood-dew-green-back.webp",
             "alt": "Spitz Down Hood, Dew Green colorway, back",
             "caption": "Dew Green — Back"},
        ],
        card_tag="Down",
        card_name="Spitz Down Hood",
        mini_specs=["800 FP down (Platinum)", "Hooded", "Most packable 800 FP"],
        thumb_src="assets/img/spitz-down-hood-northern-blue-front.webp",
        thumb_alt="Spitz Down Hood",
        radar_scores=[5, 4, 2, 4, 4],
        radar_alt="Spitz Down Hood fit chart: strongest for warmth, lowest for breathability",
        compare=dict(shell_insulation="Recycled polyester / Down (800 FP, H DOWN Platinum)", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="654g (men's size L)", best_for_short="Warmest option — extreme cold, high altitude"),
    ),
    # -----------------------------------------------------------
    # Non-ski "Insulation" jackets (added 2026-11-28) — the first products
    # filed under Jackets > Insulation rather than Ski. No "Ski" in
    # activity_tags, so they're automatically excluded from the Ski
    # category and picked up by the generic Jackets category (exclude_ski)
    # and its new Insulation sub-room. Specs drafted from Haglöfs' Japanese
    # retailer (uplnd.com) listings — no in-store photos yet, so these use
    # placeholder gallery slots like the very first draft of every other
    # product did; colors/specs should be checked against actual in-store
    # stock before relying on them.
    # -----------------------------------------------------------
    dict(
        slug="roc-flash-down",
        category="jackets", subcategory="insulated", gender="mens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs H DOWN Gold"),
            ("Fill power", "700 fill power (CUIN)"),
            ("Water resistance", "Hydrophobic-treated — rated to withstand roughly 5,000 minutes of continuous wet exposure in industry shake testing"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
        ],
        name_en="ROC Flash Down Jacket Men",
        model_number="607462",
        price="¥41,800",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs ROC Flash Down Jacket — packable 700 fill-power down jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Worn, packed down into own pocket"],
        kf_items=[
            ("Fill", "700 fill-power H DOWN Gold, hydrophobic"),
            ("Weight (L)", "407g"),
            ("Pockets", "2 zippered hand pockets"),
            ("Hood", "No (hooded version sold separately)"),
        ],
        about=("A lightweight, packable down jacket built for mountaineering and trekking, equally at home as a "
               "stand-alone layer around town or packed into a backpack as insurance against a cold summit or a long "
               "lift line. 700 fill-power hydrophobic down is paired with a windproof PERTEX QUANTUM shell, with a "
               "synthetic Mimic SILVER panel at the shoulders so backpack straps don't crush the down where it's "
               "compressed most."),
        features=[
            "700 fill-power H DOWN Gold, hydrophobic down (resists wetting out)",
            "PERTEX QUANTUM 30D recycled-polyamide shell, PFC-free DWR finish",
            "Mimic SILVER synthetic insulation at the shoulders, where pack straps compress the down",
            "Offset baffle construction — reduces cold spots and keeps down from shifting",
            "2 zippered hand pockets",
            "2-way front zip",
            "Longer cut covering the waist",
            "No hood (see ROC Flash Down Hood for a hooded version)",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, PERTEX QUANTUM 30D, PFC-free DWR"),
            ("Lining", "100% recycled polyamide, 20D"),
            ("Insulation", "700 fill-power H DOWN Gold (hydrophobic) + Mimic SILVER synthetic at shoulders"),
            ("Water repellency", "DWR only — not a waterproof jacket; down stays lofted through light rain/snow"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "407g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "114.0", "107.0", "76.0", "86.0"],
            ["M", "120.0", "113.0", "77.0", "87.5"],
            ["L", "126.0", "119.0", "78.0", "89.0"],
            ["XL", "132.0", "125.0", "79.0", "90.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). XXL also available; chart not published. Multiply by 0.39 for an approximate inch value.",
        colors=["Northern Blue", "Tarn Blue", "True Black"],
        sizes=["S", "M", "L", "XL"],
        best_for="Packable warmth for mountaineering & trekking — wear alone or packed as cold-weather insurance",
        images=[
            {"src": "../assets/img/roc-flash-down-northern-blue-front.webp",
             "alt": "ROC Flash Down Jacket, Northern Blue colorway, front",
             "caption": "Northern Blue — Front"},
            {"src": "../assets/img/roc-flash-down-northern-blue-back.webp",
             "alt": "ROC Flash Down Jacket, Northern Blue colorway, back",
             "caption": "Northern Blue — Back"},
            {"src": "../assets/img/roc-flash-down-tarn-blue-front.webp",
             "alt": "ROC Flash Down Jacket, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/roc-flash-down-tarn-blue-back.webp",
             "alt": "ROC Flash Down Jacket, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/roc-flash-down-true-black-front.webp",
             "alt": "ROC Flash Down Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/roc-flash-down-true-black-back.webp",
             "alt": "ROC Flash Down Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="Down",
        card_name="ROC Flash Down Jacket",
        mini_specs=["700 FP down", "407g", "No hood"],
        thumb_src="assets/img/roc-flash-down-northern-blue-front.webp",
        thumb_alt="ROC Flash Down Jacket",
        radar_scores=[4, 5, 2, 4, 5],
        radar_alt="ROC Flash Down Jacket fit chart: strongest for packability and versatility, lowest for breathability",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (700 FP) + Mimic SILVER", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="407g", best_for_short="Packable down, mountaineering & trekking"),
    ),
    dict(
        slug="spitz-down-hood-women",
        category="jackets", subcategory="insulated", gender="womens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs H DOWN Platinum"),
            ("Fill power", "800 fill power (90/10 down/feather)"),
            ("Water resistance", "Haglöfs' top hydrophobic treatment, developed with Nikwax — rated to withstand roughly 10,000 minutes (about a week) of continuous wet exposure in industry shake testing, roughly double the H DOWN Gold used elsewhere in this room"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
        ],
        name_en="Spitz Down Hood Women",
        model_number="607467",
        price="¥58,300",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Spitz Down Hood Women — top-tier 800 fill-power H DOWN Platinum hooded jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Fill", "800 fill-power H DOWN Platinum, hydrophobic"),
            ("Weight", "554g (women's size M)"),
            ("Pockets", "Zippered hand pockets"),
            ("Hood", "Yes, adjustable, helmet-compatible"),
        ],
        about=("The women's version of Haglöfs' warmest packable hood, built around 800 fill-power H DOWN Platinum — "
               "the brand's top insulation grade, treated with its most durable hydrophobic finish for conditions "
               "where ROC Flash's H DOWN Gold wouldn't be enough. A helmet-compatible hood and a windproof "
               "recycled-polyester shell make this a jacket for genuinely cold, exposed days — belaying, "
               "high-altitude trekking, or simply the coldest mornings of the season."),
        features=[
            "800 fill-power H DOWN Platinum, Haglöfs' warmest and most water-resistant down grade",
            "Adjustable, helmet-compatible hood",
            "100% recycled polyester 30D shell, PFC-free DWR finish",
            "Regular, straight fit with room to layer underneath",
            "Elastic cuffs seal in warmth",
            "Zippered hand pockets",
            "bluesign-approved fabric",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyester, 30D, PFC-free DWR"),
            ("Insulation", "800 fill-power H DOWN Platinum (hydrophobic)"),
            ("Water repellency", "DWR only — not a waterproof jacket; the down treatment delays wetting out far longer than untreated down"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "554g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "99.0", "92.0", "35.5", "67.0", "75.0"],
            ["S", "105.0", "98.0", "37.5", "68.0", "77.0"],
            ["M", "110.0", "104.0", "39.5", "69.0", "78.5"],
            ["L", "117.0", "110.0", "41.5", "70.0", "80.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Tarn Blue", "Misty Mauve", "Stone Brick"],
        sizes=["XS", "S", "M", "L"],
        best_for="Haglöfs' warmest packable hood — belaying, high-altitude trekking, or the coldest days of the season",
        images=[
            {"src": "../assets/img/spitz-down-hood-women-true-black-front.webp",
             "alt": "Spitz Down Hood Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/spitz-down-hood-women-true-black-back.webp",
             "alt": "Spitz Down Hood Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/spitz-down-hood-women-tarn-blue-front.webp",
             "alt": "Spitz Down Hood Women, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/spitz-down-hood-women-tarn-blue-back.webp",
             "alt": "Spitz Down Hood Women, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/spitz-down-hood-women-misty-mauve-front.webp",
             "alt": "Spitz Down Hood Women, Misty Mauve colorway, front",
             "caption": "Misty Mauve — Front"},
            {"src": "../assets/img/spitz-down-hood-women-misty-mauve-back.webp",
             "alt": "Spitz Down Hood Women, Misty Mauve colorway, back",
             "caption": "Misty Mauve — Back"},
            {"src": "../assets/img/spitz-down-hood-women-stone-brick-front.webp",
             "alt": "Spitz Down Hood Women, Stone Brick colorway, front",
             "caption": "Stone Brick — Front"},
            {"src": "../assets/img/spitz-down-hood-women-stone-brick-back.webp",
             "alt": "Spitz Down Hood Women, Stone Brick colorway, back",
             "caption": "Stone Brick — Back"},
        ],
        card_tag="Down",
        card_name="Spitz Down Hood Women",
        mini_specs=["800 FP down (Platinum)", "Hooded", "Most packable 800 FP"],
        thumb_src="assets/img/spitz-down-hood-women-true-black-front.webp",
        thumb_alt="Spitz Down Hood Women",
        radar_scores=[5, 4, 2, 4, 4],
        radar_alt="Spitz Down Hood Women fit chart: strongest for warmth, lowest for breathability",
        compare=dict(shell_insulation="Recycled polyester / Down (800 FP, H DOWN Platinum)", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="554g (women's size M)", best_for_short="Warmest option — extreme cold, high altitude"),
    ),
    dict(
        slug="roc-flash-down-women",
        category="jackets", subcategory="insulated", gender="womens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs H DOWN Gold"),
            ("Fill power", "700 fill power (CUIN)"),
            ("Water resistance", "Hydrophobic-treated — rated to withstand roughly 5,000 minutes of continuous wet exposure in industry shake testing"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
        ],
        name_en="ROC Flash Down Jacket Women",
        model_number="607465",
        price="¥41,800",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs ROC Flash Down Jacket Women — packable 700 fill-power down jacket with hood, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Worn, hood up"],
        kf_items=[
            ("Fill", "700 fill-power H DOWN Gold, hydrophobic"),
            ("Weight (M)", "341g"),
            ("Pockets", "2 zippered hand pockets"),
            ("Hood", "Yes, helmet-compatible"),
        ],
        about=("The women's ROC Flash Down Jacket, built for mountaineering and trekking and equally useful as an "
               "everyday cold-weather layer. 700 fill-power hydrophobic down is paired with a windproof PERTEX "
               "QUANTUM shell; unlike the men's version this one has a helmet-compatible hood built in, with a "
               "synthetic Mimic SILVER panel at the shoulders so backpack straps don't crush the down underneath."),
        features=[
            "700 fill-power H DOWN Gold, hydrophobic down (resists wetting out)",
            "Helmet-compatible hood",
            "PERTEX QUANTUM 30D recycled-polyamide shell, PFC-free DWR finish",
            "Mimic SILVER synthetic insulation at the shoulders, where pack straps compress the down",
            "Offset baffle construction — reduces cold spots and keeps down from shifting",
            "2 zippered hand pockets",
            "2-way front zip",
            "Longer cut covering the waist",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, PERTEX QUANTUM 30D, PFC-free DWR"),
            ("Lining", "100% recycled polyamide, 20D"),
            ("Insulation", "700 fill-power H DOWN Gold (hydrophobic) + Mimic SILVER synthetic at shoulders"),
            ("Water repellency", "DWR only — not a waterproof jacket; water repellency rated at roughly 3.5 days of light exposure"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "341g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "94.5", "91.5", "34.5", "70.5", "76.0"],
            ["S", "100.5", "97.5", "36.5", "71.5", "77.5"],
            ["M", "106.5", "103.5", "38.5", "72.5", "79.0"],
            ["L", "112.5", "109.5", "40.5", "73.5", "80.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black"],
        sizes=["XS", "S", "M", "L"],
        best_for="Packable warmth with a built-in hood — mountaineering, trekking & everyday cold",
        images=[
            {"src": "../assets/img/roc-flash-down-women-true-black-front.webp",
             "alt": "ROC Flash Down Jacket Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/roc-flash-down-women-true-black-back.webp",
             "alt": "ROC Flash Down Jacket Women, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="Down",
        card_name="ROC Flash Down Jacket Women",
        mini_specs=["700 FP down", "341g", "Hooded"],
        thumb_src="assets/img/roc-flash-down-women-true-black-front.webp",
        thumb_alt="ROC Flash Down Jacket Women",
        radar_scores=[4, 5, 2, 4, 5],
        radar_alt="ROC Flash Down Jacket Women fit chart: strongest for packability and versatility, lowest for breathability",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (700 FP) + Mimic SILVER", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="341g", best_for_short="Packable down with hood, mountaineering & trekking"),
    ),
    # -----------------------------------------------------------
    # Jackets > Insulation / Vests & Layers / Parkas — 10 products added
    # 2026-11-29 from 11 real in-store photos (all True Black colorway;
    # style numbers identified and cross-confirmed via haglofs.com and
    # retailer listings — see README item 34 for the full research notes
    # and what's still unconfirmed, e.g. a few prices/weights not found
    # online, flagged inline below rather than invented).
    # -----------------------------------------------------------
    dict(
        slug="roc-flash-down-hood",
        category="jackets", subcategory="insulated", gender="mens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs H DOWN Gold"),
            ("Fill power", "700 fill power (85/15 down/feather)"),
            ("Water resistance", "Hydrophobic-treated — rated to withstand roughly 5,000 minutes of continuous wet exposure in industry shake testing"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
        ],
        name_en="ROC Flash Down Hood Men",
        model_number="607463",
        price="¥46,200",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs ROC Flash Down Hood — hooded version of the 700 fill-power ROC Flash Down Jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Fill", "700 fill-power H DOWN Gold, hydrophobic"),
            ("Weight", "446g (men's size L)"),
            ("Pockets", "2 zippered hand pockets"),
            ("Hood", "Yes, adjustable, helmet-compatible"),
        ],
        about=("The hooded version of the ROC Flash Down Jacket — same 700 fill-power hydrophobic down, the same "
               "windproof PERTEX QUANTUM shell and Mimic SILVER shoulder panels, with an adjustable, "
               "helmet-compatible hood added for days when the non-hooded version isn't quite enough. Built for "
               "mountaineering and trekking, and equally useful as a packable, cold-weather layer around town."),
        features=[
            "700 fill-power H DOWN Gold, hydrophobic down (resists wetting out)",
            "Adjustable, helmet-compatible hood",
            "PERTEX QUANTUM 30D recycled-polyamide shell, PFC-free DWR finish",
            "Mimic SILVER synthetic insulation at the shoulders, where pack straps compress the down",
            "Offset baffle construction — reduces cold spots and keeps down from shifting",
            "2 zippered hand pockets",
            "2-way front zip",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, PERTEX QUANTUM 30D, PFC-free DWR"),
            ("Lining", "100% recycled polyamide, 20D"),
            ("Insulation", "700 fill-power H DOWN Gold (hydrophobic) + Mimic SILVER synthetic at shoulders"),
            ("Water repellency", "DWR only — not a waterproof jacket; down stays lofted through light rain/snow"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "446g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "114.0", "107.0", "75.5", "85.5"],
            ["M", "120.0", "113.0", "76.5", "87.0"],
            ["L", "126.0", "119.0", "77.5", "88.5"],
            ["XL", "132.0", "125.0", "78.5", "90.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Grey", "Northern Blue"],
        sizes=["S", "M", "L", "XL"],
        best_for="Packable warmth with a hood for mountaineering, trekking & everyday cold",
        images=[
            {"src": "../assets/img/roc-flash-down-hood-true-black-front.webp",
             "alt": "ROC Flash Down Hood, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/roc-flash-down-hood-true-black-back.webp",
             "alt": "ROC Flash Down Hood, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/roc-flash-down-hood-grey-front.webp",
             "alt": "ROC Flash Down Hood, Grey colorway, front",
             "caption": "Grey — Front"},
            {"src": "../assets/img/roc-flash-down-hood-grey-back.webp",
             "alt": "ROC Flash Down Hood, Grey colorway, back",
             "caption": "Grey — Back"},
            {"src": "../assets/img/roc-flash-down-hood-northern-blue-front.webp",
             "alt": "ROC Flash Down Hood, Northern Blue colorway, front",
             "caption": "Northern Blue — Front"},
            {"src": "../assets/img/roc-flash-down-hood-northern-blue-back.webp",
             "alt": "ROC Flash Down Hood, Northern Blue colorway, back",
             "caption": "Northern Blue — Back"},
        ],
        card_tag="Down",
        card_name="ROC Flash Down Hood",
        mini_specs=["700 FP down", "Hooded", "Helmet-compatible"],
        thumb_src="assets/img/roc-flash-down-hood-true-black-front.webp",
        thumb_alt="ROC Flash Down Hood",
        radar_scores=[4, 5, 2, 4, 5],
        radar_alt="ROC Flash Down Hood fit chart: strongest for packability and versatility, lowest for breathability",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (700 FP) + Mimic SILVER", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="446g (men's size L)", best_for_short="Packable hooded down, mountaineering & trekking"),
    ),
    dict(
        slug="roc-flash-down-vest",
        category="jackets", subcategory="vest-layer", gender="mens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs H DOWN Gold"),
            ("Fill power", "700 fill power (85/15 down/feather)"),
            ("Water resistance", "Hydrophobic-treated — rated to withstand roughly 5,000 minutes of continuous wet exposure in industry shake testing"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
        ],
        name_en="ROC Flash Down Vest Men",
        model_number="607461",
        price="¥31,900",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs ROC Flash Down Vest — sleeveless 700 fill-power down vest, specs and sizing for international customers.",
        gallery_labels=["Front", "Back"],
        kf_items=[
            ("Fill", "700 fill-power H DOWN Gold, hydrophobic"),
            ("Weight", "299g"),
            ("Pockets", "Zippered hand pockets"),
            ("Hood", "No (stand-up collar)"),
        ],
        about=("The sleeveless version of the ROC Flash Down Jacket — same 700 fill-power hydrophobic down and "
               "Mimic SILVER shoulder panels, without the sleeves, so it layers under a shell without adding bulk "
               "at the arms. A good core-warmth layer for cold mornings on the lift line, or as extra warmth "
               "packed into a bag for later."),
        features=[
            "700 fill-power H DOWN Gold, hydrophobic down (resists wetting out)",
            "PERTEX QUANTUM 30D recycled-polyamide shell, PFC-free DWR finish",
            "Mimic SILVER synthetic insulation at the shoulders",
            "High stand-up collar",
            "Zippered hand pockets",
            "2-way front zip",
            "Packs down small — layers easily under a shell jacket",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, PERTEX QUANTUM 30D, PFC-free DWR"),
            ("Insulation", "700 fill-power H DOWN Gold (hydrophobic) + Mimic SILVER synthetic at shoulders"),
            ("Water repellency", "DWR only — not a waterproof vest"),
            ("Breathability", "Not RET-rated (down insulation — breathability is low by design)"),
            ("Weight", "299g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist", "Hem width", "Body length"],
        size_rows=[
            ["S", "113.0", "104.5", "107.0", "74.0"],
            ["M", "119.0", "110.5", "113.0", "75.0"],
            ["L", "125.0", "116.5", "119.0", "76.0"],
            ["XL", "131.0", "122.5", "125.0", "77.0"],
            ["XXL", "137.0", "128.5", "131.0", "78.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black"],
        sizes=["S", "M", "L", "XL"],
        best_for="Core warmth without bulk — layer it under a shell, or wear alone on milder days",
        images=[
            {"src": "../assets/img/roc-flash-down-vest-true-black-front.webp",
             "alt": "ROC Flash Down Vest, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/roc-flash-down-vest-true-black-back.webp",
             "alt": "ROC Flash Down Vest, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="Down",
        card_name="ROC Flash Down Vest",
        mini_specs=["700 FP down", "299g", "No sleeves"],
        thumb_src="assets/img/roc-flash-down-vest-true-black-front.webp",
        thumb_alt="ROC Flash Down Vest",
        radar_scores=[3, 5, 3, 3, 5],
        radar_alt="ROC Flash Down Vest fit chart: strongest for packability and versatility, lowest for warmth and wind resistance relative to a full jacket",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (700 FP) + Mimic SILVER", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="299g", best_for_short="Core warmth to layer under a shell"),
    ),
    dict(
        slug="fram-mimic-jacket",
        category="jackets", subcategory="vest-layer", gender="mens",
        activity_tags=["Insulated"],
        insulation_kind="synthetic",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs Mimic Silver"),
            ("Fill weight", "60g/m² synthetic insulation"),
            ("Water resistance", "Naturally hydrophobic synthetic fibers — keeps insulating even if it gets damp"),
            ("Construction", "Snap-button front closure, not a zip — designed as a simple mid-layer worn under a shell rather than as a standalone outer jacket"),
        ],
        name_en="Fram Mimic Jacket Men",
        model_number="608481",
        price="¥39,600",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Fram Mimic Jacket — snap-button synthetic liner jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back"],
        kf_items=[
            ("Insulation", "60g/m² Mimic Silver synthetic sheet"),
            ("Weight", "260g (men's size L)"),
            ("Pockets", "2 snap-flap hand pockets + 1 interior stash pocket"),
            ("Closure", "Snap buttons, no zip"),
        ],
        about=("A simple, quilted mid-layer meant to be worn under a shell rather than alone — the Fram Mimic "
               "Jacket trades a zip for snap buttons and skips the hood entirely, keeping it low-bulk enough to "
               "wear under a hardshell or softshell on the coldest days. Mimic Silver synthetic fill keeps "
               "insulating even if a little moisture gets through the outer layer, and it packs flat in a bag "
               "when it isn't needed."),
        features=[
            "60g/m² Mimic Silver synthetic insulation",
            "Snap-button front closure (no zip) — minimal bulk under a shell",
            "Collarless, hoodless design for easy layering",
            "2 snap-flap hand pockets",
            "Interior stash pocket (sized for a phone or earbuds case)",
            "Machine washable at home",
        ],
        specs_rows=[
            ("Shell & lining", "Recycled polyester"),
            ("Insulation", "60g/m² Mimic Silver synthetic sheet"),
            ("Water repellency", "Naturally hydrophobic synthetic fill — not a waterproof jacket"),
            ("Breathability", "Not RET-rated (mid-layer, intended to be worn under a shell)"),
            ("Weight", "260g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Hem width", "Waist", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "115.0", "111.0", "112.0", "72.0", "85.0"],
            ["M", "121.0", "117.0", "118.0", "73.0", "86.5"],
            ["L", "127.0", "123.0", "124.0", "74.0", "88.5"],
            ["XL", "133.0", "129.0", "130.0", "75.0", "90.0"],
            ["XXL", "139.0", "135.0", "136.0", "76.0", "91.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Grey"],
        sizes=["S", "M", "L", "XL"],
        best_for="A low-bulk mid-layer to wear under a shell on the coldest days",
        images=[
            {"src": "../assets/img/fram-mimic-jacket-true-black-front.webp",
             "alt": "Fram Mimic Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/fram-mimic-jacket-true-black-back.webp",
             "alt": "Fram Mimic Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/fram-mimic-jacket-grey-front.webp",
             "alt": "Fram Mimic Jacket, Grey colorway, front",
             "caption": "Grey — Front"},
            {"src": "../assets/img/fram-mimic-jacket-grey-back.webp",
             "alt": "Fram Mimic Jacket, Grey colorway, back",
             "caption": "Grey — Back"},
        ],
        card_tag="Synthetic",
        card_name="Fram Mimic Jacket",
        mini_specs=["Mimic synthetic", "Liner — wear under a shell", "Snap buttons"],
        thumb_src="assets/img/fram-mimic-jacket-true-black-front.webp",
        thumb_alt="Fram Mimic Jacket",
        radar_scores=[3, 5, 3, 2, 5],
        radar_alt="Fram Mimic Jacket fit chart: strongest for packability and versatility, lowest for wind resistance — it's a liner, not an outer shell",
        compare=dict(shell_insulation="Recycled polyester / Mimic synthetic (60g/m²)", waterproof="— (not a shell; worn under one)",
                     breathability="— (not rated)", weight="260g (men's size L)", best_for_short="Mid-layer to wear under a shell"),
    ),
    dict(
        slug="mimic-alert-hood",
        category="jackets", subcategory="insulated", gender="mens",
        activity_tags=["Insulated"],
        insulation_kind="synthetic",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs Mimic Silver"),
            ("Construction", "Synthetic sheet insulation (not loose fill) — keeps its shape through washing and packing"),
            ("Water resistance", "Naturally hydrophobic synthetic fibers — keeps insulating even if it gets damp, unlike untreated down"),
            ("Care", "Machine washable at home (check the garment care label)"),
        ],
        name_en="Mimic Alert Hood Men",
        model_number="607444",
        price="¥36,300",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Mimic Alert Hood — hooded synthetic-insulated jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Weight", "451g (size S)"),
            ("Pockets", "2 hand pockets + 1 chest pocket"),
            ("Hood", "Yes, adjustable, with soft chin guard"),
        ],
        about=("A hooded, everyday synthetic-insulated jacket from Haglöfs' casual Alert line — built for city "
               "cold and commuting rather than alpine performance, with a soft brushed chin guard where the zip "
               "meets the chin and a high collar for extra warmth at the neck. Mimic Silver insulation keeps "
               "working even caught in the rain, and the whole jacket is machine washable at home."),
        features=[
            "Mimic Silver synthetic sheet insulation",
            "Adjustable hood with a soft, brushed chin guard",
            "High collar for added neck warmth",
            "2 recycled-polyester shell hand pockets + 1 chest pocket",
            "PFC-free DWR finish",
            "Machine washable at home",
        ],
        specs_rows=[
            ("Shell", "75% / 25% recycled polyester blend, 30D, PFC-free DWR"),
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Water repellency", "PFC-free DWR only — not a waterproof jacket"),
            ("Breathability", "Not RET-rated (everyday insulated jacket, not designed for high-output use)"),
            ("Weight", "451g (size S)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "113.0", "102.5", "43.5", "74.0", "83.0"],
            ["M", "119.0", "108.5", "45.5", "75.0", "84.5"],
            ["L", "125.0", "114.5", "47.5", "76.0", "86.5"],
            ["XL", "131.0", "120.5", "49.5", "77.0", "88.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Tarn Blue", "Maroon Trail"],
        sizes=["S", "M", "L", "XL"],
        best_for="Everyday cold-weather warmth around town — commuting, dog walks, casual wear",
        images=[
            {"src": "../assets/img/mimic-alert-hood-true-black-front.webp",
             "alt": "Mimic Alert Hood, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/mimic-alert-hood-true-black-back.webp",
             "alt": "Mimic Alert Hood, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/mimic-alert-hood-tarn-blue-front.webp",
             "alt": "Mimic Alert Hood, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/mimic-alert-hood-tarn-blue-back.webp",
             "alt": "Mimic Alert Hood, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/mimic-alert-hood-maroon-trail-front.webp",
             "alt": "Mimic Alert Hood, Maroon Trail colorway, front",
             "caption": "Maroon Trail — Front"},
            {"src": "../assets/img/mimic-alert-hood-maroon-trail-back.webp",
             "alt": "Mimic Alert Hood, Maroon Trail colorway, back",
             "caption": "Maroon Trail — Back"},
        ],
        card_tag="Synthetic",
        card_name="Mimic Alert Hood",
        mini_specs=["Mimic synthetic", "451g", "Hooded"],
        thumb_src="assets/img/mimic-alert-hood-true-black-front.webp",
        thumb_alt="Mimic Alert Hood",
        radar_scores=[4, 3, 3, 3, 4],
        radar_alt="Mimic Alert Hood fit chart: balanced across warmth, breathability, wind resistance and versatility; moderate packability",
        compare=dict(shell_insulation="Recycled polyester / Mimic synthetic sheet", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="451g (size S)", best_for_short="Everyday hooded warmth around town"),
    ),
    dict(
        slug="mimic-alert-jacket",
        category="jackets", subcategory="insulated", gender="mens",
        activity_tags=["Insulated"],
        insulation_kind="synthetic",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs Mimic Silver"),
            ("Construction", "Synthetic sheet insulation (not loose fill) — keeps its shape through washing and packing"),
            ("Water resistance", "Naturally hydrophobic synthetic fibers — keeps insulating even if it gets damp, unlike untreated down"),
            ("Care", "Machine washable at home (check the garment care label)"),
        ],
        name_en="Mimic Alert Jacket Men",
        model_number="607446",
        price="¥33,000",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Mimic Alert Jacket — stand-collar synthetic-insulated jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back"],
        kf_items=[
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Weight", "394g"),
            ("Pockets", "Zippered hand pockets + 1 interior chest pocket"),
            ("Hood", "No (high stand-up collar)"),
        ],
        about=("The hoodless version of the Mimic Alert Hood — same Mimic Silver synthetic insulation and high "
               "stand-up collar, without the hood, for a cleaner look that still layers easily under a shell. An "
               "easy-care, everyday jacket for city cold rather than alpine performance."),
        features=[
            "Mimic Silver synthetic sheet insulation",
            "High stand-up collar with soft chin guard",
            "Zippered hand pockets + interior chest pocket",
            "PFC-free DWR finish",
            "Machine washable at home",
        ],
        specs_rows=[
            ("Shell", "75% / 25% recycled polyester blend, 30D, PFC-free DWR"),
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Water repellency", "PFC-free DWR only — not a waterproof jacket"),
            ("Breathability", "Not RET-rated (everyday insulated jacket, not designed for high-output use)"),
            ("Weight", "394g"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "113.0", "102.5", "43.5", "73.5", "83.5"],
            ["M", "119.0", "108.5", "45.5", "74.5", "85.0"],
            ["L", "125.0", "114.5", "47.5", "75.5", "86.5"],
            ["XL", "131.0", "120.5", "49.5", "76.5", "88.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Tarn Blue", "Maroon Trail"],
        sizes=["S", "M", "L", "XL"],
        best_for="Everyday cold-weather warmth around town, with a cleaner hoodless look",
        images=[
            {"src": "../assets/img/mimic-alert-jacket-true-black-front.webp",
             "alt": "Mimic Alert Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/mimic-alert-jacket-true-black-back.webp",
             "alt": "Mimic Alert Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/mimic-alert-jacket-tarn-blue-front.webp",
             "alt": "Mimic Alert Jacket, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/mimic-alert-jacket-tarn-blue-back.webp",
             "alt": "Mimic Alert Jacket, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/mimic-alert-jacket-maroon-trail-front.webp",
             "alt": "Mimic Alert Jacket, Maroon Trail colorway, front",
             "caption": "Maroon Trail — Front"},
            {"src": "../assets/img/mimic-alert-jacket-maroon-trail-back.webp",
             "alt": "Mimic Alert Jacket, Maroon Trail colorway, back",
             "caption": "Maroon Trail — Back"},
        ],
        card_tag="Synthetic",
        card_name="Mimic Alert Jacket",
        mini_specs=["Mimic synthetic", "394g", "No hood"],
        thumb_src="assets/img/mimic-alert-jacket-true-black-front.webp",
        thumb_alt="Mimic Alert Jacket",
        radar_scores=[4, 3, 3, 3, 4],
        radar_alt="Mimic Alert Jacket fit chart: balanced across warmth, breathability, wind resistance and versatility; moderate packability",
        compare=dict(shell_insulation="Recycled polyester / Mimic synthetic sheet", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="394g", best_for_short="Everyday warmth around town, no hood"),
    ),
    dict(
        slug="mimic-alert-vest",
        category="jackets", subcategory="vest-layer", gender="mens",
        activity_tags=["Insulated"],
        insulation_kind="synthetic",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs Mimic Silver"),
            ("Construction", "Synthetic sheet insulation (not loose fill) — keeps its shape through washing and packing"),
            ("Water resistance", "Naturally hydrophobic synthetic fibers — keeps insulating even if it gets damp, unlike untreated down"),
            ("Care", "Machine washable at home (check the garment care label)"),
        ],
        name_en="Mimic Alert Vest Men",
        model_number="607445",
        price="¥26,400",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Mimic Alert Vest — stand-collar synthetic-insulated vest, specs and sizing for international customers.",
        gallery_labels=["Front", "Back"],
        kf_items=[
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Weight", "277g (size S)"),
            ("Pockets", "3 zippered pockets"),
            ("Hood", "No (stand collar with soft chin guard)"),
        ],
        about=("The sleeveless version of the Mimic Alert line — same Mimic Silver synthetic insulation and "
               "brushed chin guard at the collar, without the sleeves, for core warmth that layers easily under a "
               "shell or over a base layer on milder days. An easy-care, everyday piece rather than an "
               "alpine-performance one."),
        features=[
            "Mimic Silver synthetic sheet insulation",
            "Stand collar with soft, brushed chin guard",
            "3 zippered pockets",
            "PFC-free DWR finish",
            "Machine washable at home",
        ],
        specs_rows=[
            ("Shell", "75% / 25% recycled polyester blend, 30D, PFC-free DWR"),
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Water repellency", "PFC-free DWR only — not a waterproof vest"),
            ("Breathability", "Not RET-rated (everyday insulated vest, not designed for high-output use)"),
            ("Weight", "277g (size S)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length"],
        size_rows=[
            ["S", "108.0", "100.0", "43.0", "74.5"],
        ],
        size_note="Size S measurements are shown above, in cm, garment laid flat (external measurements). For M, L, XL, or XXL, please ask any staff member to bring out your size and try it on in store.",
        colors=["True Black"],
        sizes=["S", "M", "L", "XL"],
        best_for="Core warmth around town — layer it under a shell or wear alone on milder days",
        images=[
            {"src": "../assets/img/mimic-alert-vest-true-black-front.webp",
             "alt": "Mimic Alert Vest, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/mimic-alert-vest-true-black-back.webp",
             "alt": "Mimic Alert Vest, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="Synthetic",
        card_name="Mimic Alert Vest",
        mini_specs=["Mimic synthetic", "277g", "No sleeves"],
        thumb_src="assets/img/mimic-alert-vest-true-black-front.webp",
        thumb_alt="Mimic Alert Vest",
        radar_scores=[3, 4, 3, 2, 4],
        radar_alt="Mimic Alert Vest fit chart: best for packability, lowest for wind resistance relative to a full jacket",
        compare=dict(shell_insulation="Recycled polyester / Mimic synthetic sheet", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="277g (size S)", best_for_short="Core warmth to layer, everyday use"),
    ),
    dict(
        slug="nallo-touring-down-hood",
        category="jackets", subcategory="insulated", gender="mens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs ExpeDRY down"),
            ("Fill power", "800 fill power (90/10 down/feather)"),
            ("Water resistance", "ExpeDRY hydrophobic treatment — developed for sustained exposure on multi-day expeditions"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
            ("Certification", "bluesign-approved fabric"),
        ],
        name_en="Nallo Touring Down Hood Men",
        model_number="608341",
        price="¥99,000",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Nallo Touring Down Hood — expedition-grade 800 fill-power down jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Fill", "800 fill-power ExpeDRY down, hydrophobic"),
            ("Weight", "759g (size L)"),
            ("Pockets", "Zippered hand pockets + insulated zip flap"),
            ("Hood", "Yes, adjustable, helmet-compatible, brushed-fleece chin guard"),
        ],
        about=("Haglöfs' heaviest-duty down piece in this room — built for multi-day ski touring and alpine "
               "expeditions rather than everyday wear. 800 fill-power ExpeDRY down is paired with a tough PERTEX "
               "QUANTUM shell and a 2-way front zip with an insulated flap behind it to block drafts. This is the "
               "jacket for belaying in a storm or standing around at altitude, not for commuting."),
        features=[
            "800 fill-power ExpeDRY down, hydrophobic treatment for sustained expedition use",
            "Adjustable, helmet-compatible hood with a brushed-fleece chin guard",
            "2-way front zip with an insulated zip flap to block drafts",
            "PERTEX QUANTUM 10D/20D recycled-polyamide shell",
            "Zippered hand pockets",
            "bluesign-approved fabric; Responsible Down Standard certified",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, PERTEX QUANTUM 10D/20D"),
            ("Insulation", "800 fill-power ExpeDRY down (hydrophobic)"),
            ("Water repellency", "DWR only — not a waterproof jacket; the down treatment is built for sustained cold/dry exposure, not rain"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "759g (size L)"),
        ],
        size_headers=["Size", "Chest", "Hem width", "Waist", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "120.5", "116.0", "116.0", "84.0", "87.0"],
            ["M", "126.5", "122.0", "122.0", "85.0", "88.5"],
            ["L", "132.5", "128.0", "128.0", "86.0", "90.0"],
            ["XL", "138.5", "134.0", "134.0", "87.0", "92.0"],
            ["XXL", "144.5", "140.0", "140.0", "88.0", "93.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Chlorophyll Green"],
        sizes=["S", "M", "L", "XL"],
        best_for="Multi-day ski touring and alpine expeditions — maximum warmth, belaying in a storm",
        images=[
            {"src": "../assets/img/nallo-touring-down-hood-true-black-front.webp",
             "alt": "Nallo Touring Down Hood, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/nallo-touring-down-hood-true-black-back.webp",
             "alt": "Nallo Touring Down Hood, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/nallo-touring-down-hood-chlorophyll-green-front.webp",
             "alt": "Nallo Touring Down Hood, Chlorophyll Green colorway, front",
             "caption": "Chlorophyll Green — Front"},
            {"src": "../assets/img/nallo-touring-down-hood-chlorophyll-green-back.webp",
             "alt": "Nallo Touring Down Hood, Chlorophyll Green colorway, back",
             "caption": "Chlorophyll Green — Back"},
        ],
        card_tag="Down",
        card_name="Nallo Touring Down Hood",
        mini_specs=["800 FP down", "759g", "Expedition-grade"],
        thumb_src="assets/img/nallo-touring-down-hood-true-black-front.webp",
        thumb_alt="Nallo Touring Down Hood",
        radar_scores=[5, 3, 2, 4, 3],
        radar_alt="Nallo Touring Down Hood fit chart: strongest for warmth, lowest for breathability and packability relative to lighter pieces in this room",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (800 FP, ExpeDRY)", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="759g (size L)", best_for_short="Expedition warmth — multi-day touring, belaying"),
    ),
    dict(
        slug="rosson-down-hood",
        category="jackets", subcategory="parka", gender="mens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Natural down + Mimic Silver (hood & shoulders)"),
            ("Fill power", "600 fill power (80/20 down/feather)"),
            ("Water resistance", "DWR-treated shell; Mimic Silver panels at the hood and shoulders keep insulating even where moisture is most likely to get in"),
            ("Fit", "Oversized, relaxed fit with raglan sleeves for easy layering"),
        ],
        name_en="Rosson Down Hood Men",
        model_number="607460",
        price="¥45,100",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Rosson Down Hood — oversized, relaxed-fit down jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Fill", "600 fill-power down + Mimic Silver at hood/shoulders"),
            ("Weight", "1,100g (men's size L)"),
            ("Pockets", "Zippered hand pockets"),
            ("Hood", "Yes, oversized, raglan-sleeve fit"),
        ],
        about=("A relaxed, oversized take on the down hoodie — roomier and more casual than the performance-fit "
               "ROC Flash line, with raglan sleeves for easy layering over a sweater. 600 fill-power down is "
               "reinforced with Mimic Silver synthetic panels at the hood and shoulders, the areas most exposed "
               "to rain and snow, so it keeps insulating exactly where a standard down jacket would be most "
               "likely to wet out."),
        features=[
            "600 fill-power down insulation",
            "Mimic Silver synthetic panels at the hood and shoulders for extra wet-weather resilience",
            "Oversized, relaxed fit with raglan sleeves",
            "Adjustable hood",
            "Zippered hand pockets",
            "PFC-free DWR finish",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyester, PERTEX QUANTUM ripstop, PFC-free DWR"),
            ("Insulation", "600 fill-power down + Mimic Silver synthetic at hood/shoulders"),
            ("Water repellency", "DWR only — not a waterproof jacket"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "1,100g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "116.0", "114.0", "43.5", "75.0", "86.0"],
            ["M", "122.0", "120.0", "45.5", "76.0", "87.5"],
            ["L", "128.0", "126.0", "47.5", "77.0", "89.0"],
            ["XL", "134.0", "132.0", "49.5", "78.0", "90.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Seaweed Green", "Chalk Beige"],
        sizes=["S", "M", "L", "XL"],
        best_for="A roomier, casual down hoodie for everyday cold — layer it over a sweater",
        images=[
            {"src": "../assets/img/rosson-down-hood-true-black-front.webp",
             "alt": "Rosson Down Hood, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/rosson-down-hood-true-black-back.webp",
             "alt": "Rosson Down Hood, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/rosson-down-hood-seaweed-green-front.webp",
             "alt": "Rosson Down Hood, Seaweed Green colorway, front",
             "caption": "Seaweed Green — Front"},
            {"src": "../assets/img/rosson-down-hood-seaweed-green-back.webp",
             "alt": "Rosson Down Hood, Seaweed Green colorway, back",
             "caption": "Seaweed Green — Back"},
            {"src": "../assets/img/rosson-down-hood-chalk-beige-front.webp",
             "alt": "Rosson Down Hood, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/rosson-down-hood-chalk-beige-back.webp",
             "alt": "Rosson Down Hood, Chalk Beige colorway, back",
             "caption": "Chalk Beige — Back"},
        ],
        card_tag="Down",
        card_name="Rosson Down Hood",
        mini_specs=["600 FP down", "Oversized fit", "Mimic Silver at hood/shoulders"],
        thumb_src="assets/img/rosson-down-hood-true-black-front.webp",
        thumb_alt="Rosson Down Hood",
        radar_scores=[4, 2, 2, 3, 3],
        radar_alt="Rosson Down Hood fit chart: good warmth, lower packability due to its oversized cut",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (600 FP) + Mimic SILVER at hood/shoulders", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="1,100g (men's size L)", best_for_short="Relaxed, oversized everyday down hoodie"),
    ),
    dict(
        slug="salix-proof-mimic-parka",
        category="jackets", subcategory="parka", gender="mens",
        activity_tags=["Insulated"],
        insulation_kind="synthetic",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs Mimic Silver, zoned 100–170g/m²"),
            ("Shell", "Haglöfs PROOF 2L — fully waterproof membrane, not just DWR"),
            ("Waterproofing", "10,000mm hydrostatic head / 10,000g breathability rating"),
            ("Water resistance (insulation)", "Naturally hydrophobic synthetic fibers keep insulating even if moisture reaches the fill"),
        ],
        name_en="Salix Proof Mimic Parka Men",
        model_number="608241",
        price="¥46,200",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Salix Proof Mimic Parka — waterproof PROOF 2L shell parka with zoned synthetic insulation, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "PROOF 2L — fully waterproof, 10,000mm/10,000g"),
            ("Insulation", "Mimic Silver, zoned 100–170g/m²"),
            ("Weight", "880–954g depending on size"),
            ("Hood", "Yes, adjustable"),
        ],
        about=("The one genuinely waterproof piece in this room — unlike the down and Mimic jackets here, which "
               "rely on DWR and stay dry only in light rain or snow, the Salix Proof Mimic Parka is built on "
               "Haglöfs' own PROOF 2L membrane, rated to a true 10,000mm hydrostatic head. Zoned Mimic Silver "
               "synthetic insulation (heavier where you need it most, lighter where you need to move) keeps it "
               "warm without the bulk of a down parka, and it keeps insulating even if moisture does get through."),
        features=[
            "Haglöfs PROOF 2L fully waterproof membrane — 10,000mm hydrostatic head, 10,000g breathability",
            "Zoned Mimic Silver synthetic insulation, 100–170g/m² depending on body zone",
            "Adjustable hood",
            "Multiple zippered pockets",
            "Taped seams throughout",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyester 75D, PROOF 2L waterproof membrane"),
            ("Insulation", "Mimic Silver synthetic, zoned 100–170g/m²"),
            ("Waterproofing", "10,000mm hydrostatic head / 10,000g/m²/24h breathability — fully taped seams"),
            ("Breathability", "Rated 10,000g — moderate for a waterproof insulated parka"),
            ("Weight", "880–954g depending on size"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "115.0", "115.5", "117.0", "89.5", "82.5"],
            ["M", "121.0", "121.5", "123.0", "90.5", "84.0"],
            ["L", "127.0", "127.5", "129.0", "91.5", "85.5"],
            ["XL", "133.0", "133.5", "135.0", "92.5", "87.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Grey"],
        sizes=["S", "M", "L", "XL"],
        best_for="The only fully waterproof piece in this room — wet-weather commuting or standing around in rain/wet snow",
        images=[
            {"src": "../assets/img/salix-proof-mimic-parka-true-black-front.webp",
             "alt": "Salix Proof Mimic Parka, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/salix-proof-mimic-parka-true-black-back.webp",
             "alt": "Salix Proof Mimic Parka, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/salix-proof-mimic-parka-grey-front.webp",
             "alt": "Salix Proof Mimic Parka, Grey colorway, front",
             "caption": "Grey — Front"},
            {"src": "../assets/img/salix-proof-mimic-parka-grey-back.webp",
             "alt": "Salix Proof Mimic Parka, Grey colorway, back",
             "caption": "Grey — Back"},
        ],
        card_tag="Synthetic",
        card_name="Salix Proof Mimic Parka",
        mini_specs=["Mimic synthetic", "Fully waterproof (PROOF 2L)", "880–954g"],
        thumb_src="assets/img/salix-proof-mimic-parka-true-black-front.webp",
        thumb_alt="Salix Proof Mimic Parka",
        radar_scores=[3, 2, 3, 5, 4],
        radar_alt="Salix Proof Mimic Parka fit chart: strongest for wind/weather resistance, lowest for packability",
        compare=dict(shell_insulation="PROOF 2L shell / Mimic synthetic (zoned 100–170g/m²)", waterproof="Yes — PROOF 2L, 10,000mm",
                     breathability="10,000g (moderate)", weight="880–954g", best_for_short="Fully waterproof — wet-weather use"),
    ),
    # -----------------------------------------------------------
    # Jackets > Insulation / Vests & Layers / Parkas — Women's, 9 products
    # added 2026-11-29 from 11 real in-store photo batches (same room as
    # the men's items added just above). Colors are exactly what was
    # photographed in store, not the full online catalog, which differs
    # by market. Color names and style numbers cross-confirmed against
    # haglofs.com product pages (see README item 37 for the research
    # notes, including which codes were newly confirmed this round).
    # -----------------------------------------------------------
    dict(
        slug="roc-flash-down-hood-women",
        category="jackets", subcategory="insulated", gender="womens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs H DOWN Gold"),
            ("Fill power", "700 fill power (85/15 down/feather)"),
            ("Water resistance", "Hydrophobic-treated — rated to withstand roughly 5,000 minutes of continuous wet exposure in industry shake testing"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
        ],
        name_en="ROC Flash Down Hood Women",
        model_number="607466",
        price="¥46,200",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs ROC Flash Down Hood Women — hooded version of the 700 fill-power ROC Flash Down Jacket Women, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Fill", "700 fill-power H DOWN Gold, hydrophobic"),
            ("Weight", "385g (women's size M)"),
            ("Pockets", "2 zippered hand pockets"),
            ("Hood", "Yes, helmet-compatible"),
        ],
        about=("The hooded version of the ROC Flash Down Jacket Women — same 700 fill-power hydrophobic down, the "
               "same windproof PERTEX QUANTUM shell and Mimic SILVER shoulder panels, with a helmet-compatible hood "
               "for days when the non-hooded version isn't quite enough. Built for mountaineering and trekking, and "
               "equally useful as a packable, cold-weather layer around town."),
        features=[
            "700 fill-power H DOWN Gold, hydrophobic down (resists wetting out)",
            "Helmet-compatible hood",
            "PERTEX QUANTUM 30D recycled-polyamide shell, PFC-free DWR finish",
            "Mimic SILVER synthetic insulation at the shoulders, where pack straps compress the down",
            "Offset baffle construction — reduces cold spots and keeps down from shifting",
            "2 zippered hand pockets",
            "2-way front zip",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, PERTEX QUANTUM 30D, PFC-free DWR"),
            ("Lining", "100% recycled polyamide, 20D"),
            ("Insulation", "700 fill-power H DOWN Gold (hydrophobic) + Mimic SILVER synthetic at shoulders"),
            ("Water repellency", "DWR only — not a waterproof jacket; down stays lofted through light rain/snow"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "385g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist", "Hem width"],
        size_rows=[
            ["XS", "82.0", "66.0", "90.0"],
            ["S", "88.0", "72.0", "96.0"],
            ["M", "94.0", "78.0", "102.0"],
            ["L", "100.0", "84.0", "108.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Stone Brick", "Dusty Rose"],
        sizes=["XS", "S", "M", "L"],
        best_for="Packable warmth with a hood for mountaineering, trekking & everyday cold",
        images=[
            {"src": "../assets/img/roc-flash-down-hood-women-true-black-front.webp",
             "alt": "ROC Flash Down Hood Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/roc-flash-down-hood-women-true-black-back.webp",
             "alt": "ROC Flash Down Hood Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/roc-flash-down-hood-women-stone-brick-front.webp",
             "alt": "ROC Flash Down Hood Women, Stone Brick colorway, front",
             "caption": "Stone Brick — Front"},
            {"src": "../assets/img/roc-flash-down-hood-women-stone-brick-back.webp",
             "alt": "ROC Flash Down Hood Women, Stone Brick colorway, back",
             "caption": "Stone Brick — Back"},
            {"src": "../assets/img/roc-flash-down-hood-women-dusty-rose-front.webp",
             "alt": "ROC Flash Down Hood Women, Dusty Rose colorway, front",
             "caption": "Dusty Rose — Front"},
            {"src": "../assets/img/roc-flash-down-hood-women-dusty-rose-back.webp",
             "alt": "ROC Flash Down Hood Women, Dusty Rose colorway, back",
             "caption": "Dusty Rose — Back"},
        ],
        card_tag="Down",
        card_name="ROC Flash Down Hood Women",
        mini_specs=["700 FP down", "Hooded", "Helmet-compatible"],
        thumb_src="assets/img/roc-flash-down-hood-women-true-black-front.webp",
        thumb_alt="ROC Flash Down Hood Women",
        radar_scores=[4, 5, 2, 4, 5],
        radar_alt="ROC Flash Down Hood Women fit chart: strongest for packability and versatility, lowest for breathability",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (700 FP) + Mimic SILVER", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="385g (women's size M)", best_for_short="Packable hooded down, mountaineering & trekking"),
    ),
    dict(
        slug="roc-flash-down-vest-women",
        category="jackets", subcategory="vest-layer", gender="womens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs H DOWN Gold"),
            ("Fill power", "700 fill power (85/15 down/feather)"),
            ("Water resistance", "Hydrophobic-treated — rated to withstand roughly 5,000 minutes of continuous wet exposure in industry shake testing"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
        ],
        name_en="ROC Flash Down Vest Women",
        model_number="607464",
        price="¥31,900",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs ROC Flash Down Vest Women — sleeveless 700 fill-power down vest, specs and sizing for international customers.",
        gallery_labels=["Front", "Back"],
        kf_items=[
            ("Fill", "700 fill-power H DOWN Gold, hydrophobic"),
            ("Weight", "260g (women's size M)"),
            ("Pockets", "Zippered hand pockets"),
            ("Hood", "No (stand-up collar)"),
        ],
        about=("The sleeveless version of the ROC Flash Down Jacket Women — same 700 fill-power hydrophobic down "
               "and Mimic SILVER shoulder panels, without the sleeves, so it layers under a shell without adding "
               "bulk at the arms. A good core-warmth layer for cold mornings on the lift line, or as extra warmth "
               "packed into a bag for later."),
        features=[
            "700 fill-power H DOWN Gold, hydrophobic down (resists wetting out)",
            "PERTEX QUANTUM 30D recycled-polyamide shell, PFC-free DWR finish",
            "Mimic SILVER synthetic insulation at the shoulders",
            "High stand-up collar",
            "Zippered hand pockets",
            "2-way front zip",
            "Packs down small — layers easily under a shell jacket",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, PERTEX QUANTUM 30D, PFC-free DWR"),
            ("Insulation", "700 fill-power H DOWN Gold (hydrophobic) + Mimic SILVER synthetic at shoulders"),
            ("Water repellency", "DWR only — not a waterproof vest"),
            ("Breathability", "Not RET-rated (down insulation — breathability is low by design)"),
            ("Weight", "260g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length"],
        size_rows=[
            ["S", "100.0", "91.0", "35.5", "68.0"],
            ["M", "106.0", "97.0", "37.5", "69.0"],
            ["L", "112.0", "103.0", "39.5", "70.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["Stone Brick"],
        sizes=["XS", "S", "M", "L"],
        best_for="Core warmth without bulk — layer it under a shell, or wear alone on milder days",
        images=[
            {"src": "../assets/img/roc-flash-down-vest-women-stone-brick-front.webp",
             "alt": "ROC Flash Down Vest Women, Stone Brick colorway, front",
             "caption": "Stone Brick — Front"},
            {"src": "../assets/img/roc-flash-down-vest-women-stone-brick-back.webp",
             "alt": "ROC Flash Down Vest Women, Stone Brick colorway, back",
             "caption": "Stone Brick — Back"},
        ],
        card_tag="Down",
        card_name="ROC Flash Down Vest Women",
        mini_specs=["700 FP down", "No sleeves", "Stand collar"],
        thumb_src="assets/img/roc-flash-down-vest-women-stone-brick-front.webp",
        thumb_alt="ROC Flash Down Vest Women",
        radar_scores=[3, 5, 3, 3, 5],
        radar_alt="ROC Flash Down Vest Women fit chart: strongest for packability and versatility, lowest for warmth and wind resistance relative to a full jacket",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (700 FP) + Mimic SILVER", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="260g (women's size M)", best_for_short="Core warmth to layer under a shell"),
    ),
    dict(
        slug="fram-mimic-jacket-women",
        category="jackets", subcategory="vest-layer", gender="womens",
        activity_tags=["Insulated"],
        insulation_kind="synthetic",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs Mimic Silver"),
            ("Fill weight", "60g/m² synthetic insulation"),
            ("Water resistance", "Naturally hydrophobic synthetic fibers — keeps insulating even if it gets damp"),
            ("Construction", "Snap-button front closure, not a zip — designed as a simple mid-layer worn under a shell rather than as a standalone outer jacket"),
        ],
        name_en="Fram Mimic Jacket Women",
        model_number="608482",
        price="¥39,600",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Fram Mimic Jacket Women — snap-button synthetic liner jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back"],
        kf_items=[
            ("Insulation", "60g/m² Mimic Silver synthetic sheet"),
            ("Weight", "200g (women's size M)"),
            ("Pockets", "2 snap-flap hand pockets + 1 interior stash pocket"),
            ("Closure", "Snap buttons, no zip"),
        ],
        about=("A simple, quilted mid-layer meant to be worn under a shell rather than alone — the Fram Mimic "
               "Jacket Women trades a zip for snap buttons and skips the hood entirely, keeping it low-bulk enough "
               "to wear under a hardshell or softshell on the coldest days. Mimic Silver synthetic fill keeps "
               "insulating even if a little moisture gets through the outer layer, and it packs flat in a bag "
               "when it isn't needed."),
        features=[
            "60g/m² Mimic Silver synthetic insulation",
            "Snap-button front closure (no zip) — minimal bulk under a shell",
            "Collarless, hoodless design for easy layering",
            "2 snap-flap hand pockets",
            "Interior stash pocket (sized for a phone or earbuds case)",
            "Machine washable at home",
        ],
        specs_rows=[
            ("Shell & lining", "Recycled polyester"),
            ("Insulation", "60g/m² Mimic Silver synthetic sheet"),
            ("Water repellency", "Naturally hydrophobic synthetic fill — not a waterproof jacket"),
            ("Breathability", "Not RET-rated (mid-layer, intended to be worn under a shell)"),
            ("Weight", "200g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Hem width", "Waist", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "103.0", "106.5", "106.0", "61.0", "76.0"],
            ["S", "109.0", "112.5", "112.0", "62.0", "77.5"],
            ["M", "115.0", "118.5", "118.0", "63.0", "79.0"],
            ["L", "121.0", "124.5", "124.0", "64.0", "80.5"],
            ["XL", "127.0", "130.5", "130.0", "65.0", "82.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Stone Brick"],
        sizes=["XS", "S", "M", "L"],
        best_for="A low-bulk mid-layer to wear under a shell on the coldest days",
        images=[
            {"src": "../assets/img/fram-mimic-jacket-women-true-black-front.webp",
             "alt": "Fram Mimic Jacket Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/fram-mimic-jacket-women-true-black-back.webp",
             "alt": "Fram Mimic Jacket Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/fram-mimic-jacket-women-stone-brick-front.webp",
             "alt": "Fram Mimic Jacket Women, Stone Brick colorway, front",
             "caption": "Stone Brick — Front"},
            {"src": "../assets/img/fram-mimic-jacket-women-stone-brick-back.webp",
             "alt": "Fram Mimic Jacket Women, Stone Brick colorway, back",
             "caption": "Stone Brick — Back"},
        ],
        card_tag="Synthetic",
        card_name="Fram Mimic Jacket Women",
        mini_specs=["Mimic synthetic", "Liner — wear under a shell", "Snap buttons"],
        thumb_src="assets/img/fram-mimic-jacket-women-true-black-front.webp",
        thumb_alt="Fram Mimic Jacket Women",
        radar_scores=[3, 5, 3, 2, 5],
        radar_alt="Fram Mimic Jacket Women fit chart: strongest for packability and versatility, lowest for wind resistance — it's a liner, not an outer shell",
        compare=dict(shell_insulation="Recycled polyester / Mimic synthetic (60g/m²)", waterproof="— (not a shell; worn under one)",
                     breathability="— (not rated)", weight="200g (women's size M)", best_for_short="Mid-layer to wear under a shell"),
    ),
    dict(
        slug="mimic-alert-hood-women",
        category="jackets", subcategory="insulated", gender="womens",
        activity_tags=["Insulated"],
        insulation_kind="synthetic",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs Mimic Silver"),
            ("Construction", "Synthetic sheet insulation (not loose fill) — keeps its shape through washing and packing"),
            ("Water resistance", "Naturally hydrophobic synthetic fibers — keeps insulating even if it gets damp, unlike untreated down"),
            ("Care", "Machine washable at home (check the garment care label)"),
        ],
        name_en="Mimic Alert Hood Women",
        model_number="607447",
        price="¥36,300",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Mimic Alert Hood Women — hooded synthetic-insulated jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Weight", "390g (women's size M)"),
            ("Pockets", "2 hand pockets + 1 chest pocket"),
            ("Hood", "Yes, adjustable"),
        ],
        about=("A hooded, everyday synthetic-insulated jacket from Haglöfs' casual Alert line — built for city "
               "cold and commuting rather than alpine performance, with a high collar for extra warmth at the "
               "neck. Mimic Silver insulation keeps working even caught in the rain, and the whole jacket is "
               "machine washable at home."),
        features=[
            "Mimic Silver synthetic sheet insulation",
            "Adjustable hood",
            "High collar for added neck warmth",
            "Recycled-polyester shell hand pockets + chest pocket",
            "PFC-free DWR finish",
            "Machine washable at home",
        ],
        specs_rows=[
            ("Shell", "75% / 25% recycled polyester blend, 30D, PFC-free DWR"),
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Water repellency", "PFC-free DWR only — not a waterproof jacket"),
            ("Breathability", "Not RET-rated (everyday insulated jacket, not designed for high-output use)"),
            ("Weight", "390g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "89.5", "85.5", "34.5", "68.5", "73.0"],
            ["S", "95.5", "91.5", "36.5", "69.5", "75.0"],
            ["M", "101.5", "97.5", "38.5", "70.5", "76.5"],
            ["L", "107.5", "103.5", "40.5", "71.5", "78.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Maroon Trail"],
        sizes=["XS", "S", "M", "L"],
        best_for="Everyday cold-weather warmth around town — commuting, dog walks, casual wear",
        images=[
            {"src": "../assets/img/mimic-alert-hood-women-true-black-front.webp",
             "alt": "Mimic Alert Hood Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/mimic-alert-hood-women-true-black-back.webp",
             "alt": "Mimic Alert Hood Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/mimic-alert-hood-women-maroon-trail-front.webp",
             "alt": "Mimic Alert Hood Women, Maroon Trail colorway, front",
             "caption": "Maroon Trail — Front"},
            {"src": "../assets/img/mimic-alert-hood-women-maroon-trail-back.webp",
             "alt": "Mimic Alert Hood Women, Maroon Trail colorway, back",
             "caption": "Maroon Trail — Back"},
        ],
        card_tag="Synthetic",
        card_name="Mimic Alert Hood Women",
        mini_specs=["Mimic synthetic", "Hooded", "Everyday warmth"],
        thumb_src="assets/img/mimic-alert-hood-women-true-black-front.webp",
        thumb_alt="Mimic Alert Hood Women",
        radar_scores=[4, 3, 3, 3, 4],
        radar_alt="Mimic Alert Hood Women fit chart: balanced across warmth, breathability, wind resistance and versatility; moderate packability",
        compare=dict(shell_insulation="Recycled polyester / Mimic synthetic sheet", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="390g (women's size M)", best_for_short="Everyday hooded warmth around town"),
    ),
    dict(
        slug="mimic-alert-vest-women",
        category="jackets", subcategory="vest-layer", gender="womens",
        activity_tags=["Insulated"],
        insulation_kind="synthetic",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs Mimic Silver"),
            ("Construction", "Synthetic sheet insulation (not loose fill) — keeps its shape through washing and packing"),
            ("Water resistance", "Naturally hydrophobic synthetic fibers — keeps insulating even if it gets damp, unlike untreated down"),
            ("Care", "Machine washable at home (check the garment care label)"),
        ],
        name_en="Mimic Alert Vest Women",
        model_number="607449",
        price="¥26,400",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Mimic Alert Vest Women — stand-collar synthetic-insulated vest, specs and sizing for international customers.",
        gallery_labels=["Front", "Back"],
        kf_items=[
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Weight", "243g (women's size M)"),
            ("Pockets", "Zippered pockets"),
            ("Hood", "No (stand collar)"),
        ],
        about=("The sleeveless version of the Mimic Alert line — same Mimic Silver synthetic insulation and stand "
               "collar, without the sleeves, for core warmth that layers easily under a shell or over a base "
               "layer on milder days. An easy-care, everyday piece rather than an alpine-performance one."),
        features=[
            "Mimic Silver synthetic sheet insulation",
            "Stand collar",
            "Zippered pockets",
            "PFC-free DWR finish",
            "Machine washable at home",
        ],
        specs_rows=[
            ("Shell", "75% / 25% recycled polyester blend, 30D, PFC-free DWR"),
            ("Insulation", "Mimic Silver synthetic sheet"),
            ("Water repellency", "PFC-free DWR only — not a waterproof vest"),
            ("Breathability", "Not RET-rated (everyday insulated vest, not designed for high-output use)"),
            ("Weight", "243g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Body length"],
        size_rows=[
            ["S", "87.5", "84.5", "68.5"],
            ["M", "95.5", "90.5", "69.5"],
            ["L", "101.5", "96.5", "70.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black"],
        sizes=["XS", "S", "M", "L"],
        best_for="Core warmth around town — layer it under a shell or wear alone on milder days",
        images=[
            {"src": "../assets/img/mimic-alert-vest-women-true-black-front.webp",
             "alt": "Mimic Alert Vest Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/mimic-alert-vest-women-true-black-back.webp",
             "alt": "Mimic Alert Vest Women, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="Synthetic",
        card_name="Mimic Alert Vest Women",
        mini_specs=["Mimic synthetic", "No sleeves", "Stand collar"],
        thumb_src="assets/img/mimic-alert-vest-women-true-black-front.webp",
        thumb_alt="Mimic Alert Vest Women",
        radar_scores=[3, 4, 3, 2, 4],
        radar_alt="Mimic Alert Vest Women fit chart: best for packability, lowest for wind resistance relative to a full jacket",
        compare=dict(shell_insulation="Recycled polyester / Mimic synthetic sheet", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="243g (women's size M)", best_for_short="Core warmth to layer, everyday use"),
    ),
    dict(
        slug="nallo-touring-down-hood-women",
        category="jackets", subcategory="insulated", gender="womens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs ExpeDRY down"),
            ("Fill power", "800 fill power (90/10 down/feather)"),
            ("Water resistance", "ExpeDRY hydrophobic treatment — developed for sustained exposure on multi-day expeditions"),
            ("Sourcing", "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding"),
            ("Certification", "bluesign-approved fabric"),
        ],
        name_en="Nallo Touring Down Hood Women",
        model_number="608342",
        price="¥99,000",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Nallo Touring Down Hood Women — expedition-grade 800 fill-power down jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Fill", "800 fill-power ExpeDRY down, hydrophobic"),
            ("Weight", "633g (women's size M)"),
            ("Pockets", "Zippered hand pockets + insulated zip flap"),
            ("Hood", "Yes, adjustable, helmet-compatible"),
        ],
        about=("Haglöfs' heaviest-duty down piece in this room — built for multi-day ski touring and alpine "
               "expeditions rather than everyday wear. 800 fill-power ExpeDRY down is paired with a tough PERTEX "
               "QUANTUM shell and a 2-way front zip with an insulated flap behind it to block drafts. This is the "
               "jacket for belaying in a storm or standing around at altitude, not for commuting."),
        features=[
            "800 fill-power ExpeDRY down, hydrophobic treatment for sustained expedition use",
            "Adjustable, helmet-compatible hood",
            "2-way front zip with an insulated zip flap to block drafts",
            "PERTEX QUANTUM 10D/20D recycled-polyamide shell",
            "Zippered hand pockets",
            "bluesign-approved fabric; Responsible Down Standard certified",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, PERTEX QUANTUM 10D/20D"),
            ("Insulation", "800 fill-power ExpeDRY down (hydrophobic)"),
            ("Water repellency", "DWR only — not a waterproof jacket; the down treatment is built for sustained cold/dry exposure, not rain"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "633g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Hem width", "Waist", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "104.0", "110.0", "99.0", "74.0", "77.0"],
            ["S", "110.0", "116.0", "105.0", "75.0", "78.5"],
            ["M", "116.0", "122.0", "111.0", "76.0", "80.0"],
            ["L", "122.0", "128.0", "117.0", "77.0", "81.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Maroon Trail"],
        sizes=["XS", "S", "M", "L"],
        best_for="Multi-day ski touring and alpine expeditions — maximum warmth, belaying in a storm",
        images=[
            {"src": "../assets/img/nallo-touring-down-hood-women-true-black-front.webp",
             "alt": "Nallo Touring Down Hood Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/nallo-touring-down-hood-women-true-black-back.webp",
             "alt": "Nallo Touring Down Hood Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/nallo-touring-down-hood-women-maroon-trail-front.webp",
             "alt": "Nallo Touring Down Hood Women, Maroon Trail colorway, front",
             "caption": "Maroon Trail — Front"},
            {"src": "../assets/img/nallo-touring-down-hood-women-maroon-trail-back.webp",
             "alt": "Nallo Touring Down Hood Women, Maroon Trail colorway, back",
             "caption": "Maroon Trail — Back"},
        ],
        card_tag="Down",
        card_name="Nallo Touring Down Hood Women",
        mini_specs=["800 FP down", "Expedition-grade", "Helmet-compatible"],
        thumb_src="assets/img/nallo-touring-down-hood-women-true-black-front.webp",
        thumb_alt="Nallo Touring Down Hood Women",
        radar_scores=[5, 3, 2, 4, 3],
        radar_alt="Nallo Touring Down Hood Women fit chart: strongest for warmth, lowest for breathability and packability relative to lighter pieces in this room",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (800 FP, ExpeDRY)", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="633g (women's size M)", best_for_short="Expedition warmth — multi-day touring, belaying"),
    ),
    dict(
        slug="rosson-down-hood-women",
        category="jackets", subcategory="parka", gender="womens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Natural down + Mimic Silver (hood & shoulders)"),
            ("Fill power", "600 fill power (80/20 down/feather)"),
            ("Water resistance", "DWR-treated shell; Mimic Silver panels at the hood and shoulders keep insulating even where moisture is most likely to get in"),
            ("Fit", "Oversized, relaxed fit with raglan sleeves for easy layering"),
        ],
        name_en="Rosson Down Hood Women",
        model_number="607468",
        price="¥45,100",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Rosson Down Hood Women — oversized, relaxed-fit down jacket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Fill", "600 fill-power down + Mimic Silver at hood/shoulders"),
            ("Weight", "886g (women's size M)"),
            ("Pockets", "Zippered hand pockets"),
            ("Hood", "Yes, oversized, raglan-sleeve fit"),
        ],
        about=("A relaxed, oversized take on the down hoodie — roomier and more casual than the performance-fit "
               "ROC Flash line, with raglan sleeves for easy layering over a sweater. 600 fill-power down is "
               "reinforced with Mimic Silver synthetic panels at the hood and shoulders, the areas most exposed "
               "to rain and snow, so it keeps insulating exactly where a standard down jacket would be most "
               "likely to wet out."),
        features=[
            "600 fill-power down insulation",
            "Mimic Silver synthetic panels at the hood and shoulders for extra wet-weather resilience",
            "Oversized, relaxed fit with raglan sleeves",
            "Adjustable hood",
            "Zippered hand pockets",
            "PFC-free DWR finish",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyester, PERTEX QUANTUM ripstop, PFC-free DWR"),
            ("Insulation", "600 fill-power down + Mimic Silver synthetic at hood/shoulders"),
            ("Water repellency", "DWR only — not a waterproof jacket"),
            ("Breathability", "Not RET-rated (down jacket — breathability is low by design)"),
            ("Weight", "886g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Shoulder width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "101.0", "98.0", "34.0", "66.0", "76.0"],
            ["S", "107.0", "104.0", "36.0", "67.0", "77.5"],
            ["M", "113.0", "110.0", "38.0", "68.0", "79.0"],
            ["L", "119.0", "116.0", "40.0", "69.0", "80.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Chalk Beige", "Purple Fog"],
        sizes=["XS", "S", "M", "L"],
        best_for="A roomier, casual down hoodie for everyday cold — layer it over a sweater",
        images=[
            {"src": "../assets/img/rosson-down-hood-women-true-black-front.webp",
             "alt": "Rosson Down Hood Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/rosson-down-hood-women-true-black-back.webp",
             "alt": "Rosson Down Hood Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/rosson-down-hood-women-chalk-beige-front.webp",
             "alt": "Rosson Down Hood Women, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/rosson-down-hood-women-chalk-beige-back.webp",
             "alt": "Rosson Down Hood Women, Chalk Beige colorway, back",
             "caption": "Chalk Beige — Back"},
            {"src": "../assets/img/rosson-down-hood-women-purple-fog-front.webp",
             "alt": "Rosson Down Hood Women, Purple Fog colorway, front",
             "caption": "Purple Fog — Front"},
            {"src": "../assets/img/rosson-down-hood-women-purple-fog-back.webp",
             "alt": "Rosson Down Hood Women, Purple Fog colorway, back",
             "caption": "Purple Fog — Back"},
        ],
        card_tag="Down",
        card_name="Rosson Down Hood Women",
        mini_specs=["600 FP down", "Oversized fit", "Mimic Silver at hood/shoulders"],
        thumb_src="assets/img/rosson-down-hood-women-true-black-front.webp",
        thumb_alt="Rosson Down Hood Women",
        radar_scores=[4, 2, 2, 3, 3],
        radar_alt="Rosson Down Hood Women fit chart: good warmth, lower packability due to its oversized cut",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (600 FP) + Mimic SILVER at hood/shoulders", waterproof="— (DWR only, not waterproof)",
                     breathability="— (not rated)", weight="886g", best_for_short="Relaxed, oversized everyday down hoodie"),
    ),
    dict(
        slug="salix-proof-mimic-parka-women",
        category="jackets", subcategory="parka", gender="womens",
        activity_tags=["Insulated"],
        insulation_kind="synthetic",
        insulation_fact_rows=[
            ("Insulation grade", "Haglöfs Mimic Silver, zoned 100–170g/m²"),
            ("Shell", "Haglöfs PROOF 2L — fully waterproof membrane, not just DWR"),
            ("Waterproofing", "10,000mm hydrostatic head / 10,000g breathability rating"),
            ("Water resistance (insulation)", "Naturally hydrophobic synthetic fibers keep insulating even if moisture reaches the fill"),
        ],
        name_en="Salix Proof Mimic Parka Women",
        model_number="608242",
        price="¥46,200",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Salix Proof Mimic Parka Women — waterproof PROOF 2L shell parka with zoned synthetic insulation, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "PROOF 2L — fully waterproof, 10,000mm/10,000g"),
            ("Insulation", "Mimic Silver, zoned 100–170g/m²"),
            ("Weight", "906g (women's size M)"),
            ("Hood", "Yes, adjustable"),
        ],
        about=("The one genuinely waterproof piece in this room — unlike the down and Mimic jackets here, which "
               "rely on DWR and stay dry only in light rain or snow, the Salix Proof Mimic Parka Women is built on "
               "Haglöfs' own PROOF 2L membrane, rated to a true 10,000mm hydrostatic head. Zoned Mimic Silver "
               "synthetic insulation (heavier where you need it most, lighter where you need to move) keeps it "
               "warm without the bulk of a down parka, and it keeps insulating even if moisture does get through. "
               "Also sold under Haglöfs' newer catalog name, the Salix Proof Mimic II Parka Women — same jacket, "
               "same fit and specs."),
        features=[
            "Haglöfs PROOF 2L fully waterproof membrane — 10,000mm hydrostatic head, 10,000g breathability",
            "Zoned Mimic Silver synthetic insulation, 100–170g/m² depending on body zone",
            "Adjustable hood",
            "Multiple zippered pockets",
            "Taped seams throughout",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyester, PROOF 2L waterproof membrane"),
            ("Insulation", "Mimic Silver synthetic, zoned 100–170g/m²"),
            ("Waterproofing", "10,000mm hydrostatic head / 10,000g/m²/24h breathability — fully taped seams"),
            ("Breathability", "Rated 10,000g — moderate for a waterproof insulated parka"),
            ("Weight", "906g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "97.0", "95.0", "107.0", "93.5", "73.0"],
            ["S", "103.0", "101.0", "113.0", "94.5", "75.0"],
            ["M", "109.0", "107.0", "119.0", "95.5", "76.0"],
            ["L", "115.0", "113.0", "125.0", "96.5", "77.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Oak Brown"],
        sizes=["XS", "S", "M", "L"],
        best_for="The only fully waterproof piece in this room — wet-weather commuting or standing around in rain/wet snow",
        images=[
            {"src": "../assets/img/salix-proof-mimic-parka-women-true-black-front.webp",
             "alt": "Salix Proof Mimic Parka Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/salix-proof-mimic-parka-women-true-black-back.webp",
             "alt": "Salix Proof Mimic Parka Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/salix-proof-mimic-parka-women-oak-brown-front.webp",
             "alt": "Salix Proof Mimic Parka Women, Oak Brown colorway, front",
             "caption": "Oak Brown — Front"},
            {"src": "../assets/img/salix-proof-mimic-parka-women-oak-brown-back.webp",
             "alt": "Salix Proof Mimic Parka Women, Oak Brown colorway, back",
             "caption": "Oak Brown — Back"},
        ],
        card_tag="Synthetic",
        card_name="Salix Proof Mimic Parka Women",
        mini_specs=["Mimic synthetic", "Fully waterproof (PROOF 2L)", "Not listed — ask staff"],
        thumb_src="assets/img/salix-proof-mimic-parka-women-true-black-front.webp",
        thumb_alt="Salix Proof Mimic Parka Women",
        radar_scores=[3, 2, 3, 5, 4],
        radar_alt="Salix Proof Mimic Parka Women fit chart: strongest for wind/weather resistance, lowest for packability",
        compare=dict(shell_insulation="PROOF 2L shell / Mimic synthetic (zoned 100–170g/m²)", waterproof="Yes — PROOF 2L, 10,000mm",
                     breathability="10,000g (moderate)", weight="906g (women's size M)", best_for_short="Fully waterproof — wet-weather use"),
    ),
    # -----------------------------------------------------------
    # Rosson Down Parka Women — a genuinely separate Haglöfs product
    # (style 608124) from Rosson Down Hood Women (style 607468) above:
    # a longer, knee-length parka cut rather than a hip-length hoodie,
    # confirmed via multiple retailer listings and official haglofs.com
    # product pages. See README item 37 for the research notes.
    # -----------------------------------------------------------
    dict(
        slug="rosson-down-parka-women",
        category="jackets", subcategory="parka", gender="womens",
        activity_tags=["Down"],
        insulation_kind="down",
        insulation_fact_rows=[
            ("Insulation grade", "Natural down + Mimic Silver (hood & shoulders)"),
            ("Fill power", "600 fill power (CUIN)"),
            ("Water resistance", "DWR-treated shell; Mimic Silver panels at the hood and shoulders keep insulating even where moisture is most likely to get in — same build as the Rosson Down Hood Women, just a longer cut"),
            ("Fit", "Standard, full-coverage parka length with raglan sleeves — longer than the Rosson Down Hood Women above"),
        ],
        name_en="Rosson Down Parka Women",
        model_number="608124",
        price="¥59,400",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Rosson Down Parka Women — full-length down parka with Mimic Silver panels at the hood and shoulders, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Fill", "600 fill-power down + Mimic Silver at hood/shoulders"),
            ("Weight", "1,100g (women's size M)"),
            ("Pockets", "Zippered hand pockets"),
            ("Hood", "Yes, insulated, large coverage"),
        ],
        about=("A longer, full-coverage parka version of Haglöfs' relaxed down hoodie line — where the Rosson "
               "Down Hood Women stops at the hip, the Rosson Down Parka Women extends to a knee-length cut for "
               "extra warmth on genuinely cold days. Functionally it's the same jacket as the Rosson Down Hood "
               "Women — same 600 fill-power down, same Mimic Silver synthetic panels at the hood and shoulders, "
               "the areas most exposed to rain and snow, same PFC-free DWR-treated shell — just built on a "
               "longer body. Raglan sleeves give extra room to layer a sweater or fleece underneath."),
        features=[
            "600 fill-power down insulation",
            "Mimic Silver synthetic panels at the hood and shoulders for extra wet-weather resilience",
            "PFC-free DWR finish (DWR only — not a waterproof jacket, same as the Rosson Down Hood Women)",
            "Full-coverage, knee-length parka cut with raglan sleeves for a greater range of motion",
            "Large, insulated hood",
            "Zippered hand pockets",
            "Machine washable at 40°C on a mild cycle; do not bleach, tumble dry low, do not iron, do not dry clean",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyester, PERTEX QUANTUM ripstop, PFC-free DWR"),
            ("Insulation", "600 fill-power down (CUIN) + Mimic Silver synthetic at hood/shoulders"),
            ("Water repellency", "DWR only — not a waterproof jacket. Same build as the Rosson Down Hood Women; this is simply a longer, full-coverage version of that same jacket"),
            ("Breathability", "Not RET-rated (down parka — breathability is low by design)"),
            ("Weight", "1,100g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "101.0", "98.0", "112.0", "90.5", "76.0"],
            ["S", "107.0", "104.0", "118.0", "91.5", "77.5"],
            ["M", "113.0", "110.0", "124.0", "92.5", "79.0"],
            ["L", "119.0", "116.0", "130.0", "93.5", "80.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Chalk Beige"],
        sizes=["XS", "S", "M", "L"],
        best_for="Everyday cold-weather warmth with full-length coverage — layer a sweater underneath on the coldest days",
        images=[
            {"src": "../assets/img/rosson-down-parka-women-true-black-front.webp",
             "alt": "Rosson Down Parka Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/rosson-down-parka-women-true-black-back.webp",
             "alt": "Rosson Down Parka Women, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/rosson-down-parka-women-chalk-beige-front.webp",
             "alt": "Rosson Down Parka Women, Chalk Beige colorway, front",
             "caption": "Chalk Beige — Front"},
            {"src": "../assets/img/rosson-down-parka-women-chalk-beige-back.webp",
             "alt": "Rosson Down Parka Women, Chalk Beige colorway, back",
             "caption": "Chalk Beige — Back"},
        ],
        card_tag="Down",
        card_name="Rosson Down Parka Women",
        mini_specs=["600 FP down", "1,125g", "Full-length parka"],
        thumb_src="assets/img/rosson-down-parka-women-true-black-front.webp",
        thumb_alt="Rosson Down Parka Women",
        radar_scores=[4, 2, 2, 3, 3],
        radar_alt="Rosson Down Parka Women fit chart: good warmth, lower packability due to its full-length cut",
        compare=dict(shell_insulation="PERTEX QUANTUM / Down (600 FP) + Mimic SILVER at hood/shoulders", waterproof="— (DWR only, not waterproof — same as Rosson Down Hood Women)",
                     breathability="— (not rated)", weight="1,100g (women's size M)", best_for_short="Full-length version of the Rosson Down Hood Women"),
    ),
    # -----------------------------------------------------------
    # "Shell" jackets (added 2026-11-30) — the first products filed under
    # Jackets > Shell, a new room alongside Insulation / Vests & Layers /
    # Casual. These are waterproof/windproof hardshells rather than
    # insulated pieces, so none set insulation_kind, and they use the new
    # Waterproofing/Breathability/Packability/Wind resistance/Mobility axis
    # set (NONSKI_AXIS_OVERRIDES[("jackets","shell")]) instead of the
    # Warmth-led set the other three rooms use. Colors are deliberately
    # limited to exactly what's in stock at Haglöfs Shibuya (confirmed
    # against in-store photos), not the full online catalog range.
    # -----------------------------------------------------------
    dict(
        slug="airak-gtx",
        category="jackets", subcategory="shell", gender="mens",
        activity_tags=["Shell"],
        name_en="Airak GTX Jacket Men",
        model_number="607609",
        price="¥68,200",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Airak GTX Jacket — lightweight 3-layer GORE-TEX hardshell, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "GORE-TEX 3L, ePE laminate"),
            ("Weight", "290g (men's size L)"),
            ("Waterproof", "28,000mm"),
            ("Hood", "Yes, adjustable, helmet-compatible"),
        ],
        about=("A light, fast-and-light 3-layer GORE-TEX shell built for hiking, light alpine days and bike "
               "commuting rather than heavy-duty mountaineering — the Airak Pro's everyday sibling. The tailored "
               "cut and small pack size mean it's just as happy riding in the bottom of a day pack as insurance "
               "against a passing shower as it is being worn through one."),
        features=[
            "GORE-TEX 3L shell with ePE laminate, GORE C-KNIT backer",
            "100% recycled polyamide face fabric, 15D, PFC-free DWR",
            "bluesign-approved fabric",
            "Adjustable, helmet-compatible hood",
            "Underarm ventilation zips",
            "Velcro-adjustable cuffs, drawcord hem",
            "Zippered hand pockets",
            "2-way front zip",
            "Reflective details",
            "Packs down small",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, GORE-TEX 3L (ePE laminate), 15D, PFC-free DWR, bluesign-approved"),
            ("Lining", "GORE C-KNIT backer; pocket lining 3L ePE laminate, 100% polyamide"),
            ("Waterproofing", "28,000mm hydrostatic head"),
            ("Breathability", "RET 13"),
            ("Weight", "290g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "111.5", "107.5", "78.0", "86.0"],
            ["M", "117.5", "113.5", "79.0", "87.5"],
            ["L", "123.5", "119.5", "80.0", "89.0"],
            ["XL", "129.5", "125.5", "81.0", "90.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). XXL also available; chart not published for that size. Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Chlorophyll Green"],
        sizes=["S", "M", "L", "XL"],
        best_for="A light, packable GORE-TEX shell for hiking, light alpine days and everyday wear",
        images=[
            {"src": "../assets/img/airak-gtx-true-black-front.webp",
             "alt": "Airak GTX Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/airak-gtx-true-black-back.webp",
             "alt": "Airak GTX Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/airak-gtx-chlorophyll-green-front.webp",
             "alt": "Airak GTX Jacket, Chlorophyll Green colorway, front",
             "caption": "Chlorophyll Green — Front"},
            {"src": "../assets/img/airak-gtx-chlorophyll-green-back.webp",
             "alt": "Airak GTX Jacket, Chlorophyll Green colorway, back",
             "caption": "Chlorophyll Green — Back"},
        ],
        card_tag="GORE-TEX Shell",
        card_name="Airak GTX Jacket",
        mini_specs=["GORE-TEX 3L", "290g", "Packable"],
        thumb_src="assets/img/airak-gtx-true-black-front.webp",
        thumb_alt="Airak GTX Jacket",
        radar_scores=[5, 4, 4, 5, 4],
        radar_alt="Airak GTX Jacket fit chart: strong waterproofing and wind resistance, light and packable",
        compare=dict(shell_insulation="GORE-TEX 3L / Shell only", waterproof="28,000mm",
                     breathability="13", weight="290g (men's size L)", best_for_short="Light, packable everyday GORE-TEX shell"),
    ),
    dict(
        slug="airak-gtx-women",
        category="jackets", subcategory="shell", gender="womens",
        activity_tags=["Shell"],
        name_en="Airak GTX Jacket Women",
        model_number="607614",
        price="¥68,200",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Airak GTX Jacket Women — lightweight 3-layer GORE-TEX hardshell, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "GORE-TEX 3L, ePE laminate"),
            ("Weight", "280g (women's size M)"),
            ("Waterproof", "28,000mm"),
            ("Hood", "Yes, adjustable, helmet-compatible"),
        ],
        about=("The women's Airak GTX — a light, fast-and-light 3-layer GORE-TEX shell for hiking, light alpine "
               "days and bike commuting rather than heavy-duty mountaineering. The tailored cut and small pack "
               "size mean it's just as happy riding in the bottom of a day pack as insurance against a passing "
               "shower as it is being worn through one."),
        features=[
            "GORE-TEX 3L shell with ePE laminate, GORE C-KNIT backer",
            "100% recycled polyamide face fabric, 15D, PFC-free DWR",
            "bluesign-approved fabric",
            "Adjustable, helmet-compatible hood",
            "Underarm ventilation zips",
            "Velcro-adjustable cuffs, drawcord hem",
            "Zippered hand pockets",
            "2-way front zip",
            "Reflective details",
            "Packs down small",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyamide, GORE-TEX 3L (ePE laminate), 15D, PFC-free DWR, bluesign-approved"),
            ("Lining", "GORE C-KNIT backer; pocket lining 3L ePE laminate, 100% polyamide"),
            ("Waterproofing", "28,000mm hydrostatic head"),
            ("Breathability", "RET 13"),
            ("Weight", "280g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "99.0", "98.5", "69.5", "76.5"],
            ["S", "105.0", "104.5", "70.5", "78.5"],
            ["M", "111.0", "110.5", "71.5", "80.0"],
            ["L", "117.0", "116.5", "72.5", "81.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black"],
        sizes=["XS", "S", "M", "L"],
        best_for="A light, packable GORE-TEX shell for hiking, light alpine days and everyday wear",
        images=[
            {"src": "../assets/img/airak-gtx-women-true-black-front.webp",
             "alt": "Airak GTX Jacket Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/airak-gtx-women-true-black-back.webp",
             "alt": "Airak GTX Jacket Women, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="GORE-TEX Shell",
        card_name="Airak GTX Jacket Women",
        mini_specs=["GORE-TEX 3L", "280g", "Packable"],
        thumb_src="assets/img/airak-gtx-women-true-black-front.webp",
        thumb_alt="Airak GTX Jacket Women",
        radar_scores=[5, 4, 4, 5, 4],
        radar_alt="Airak GTX Jacket Women fit chart: strong waterproofing and wind resistance, light and packable",
        compare=dict(shell_insulation="GORE-TEX 3L / Shell only", waterproof="28,000mm",
                     breathability="13", weight="280g (women's size M)", best_for_short="Light, packable everyday GORE-TEX shell"),
    ),
    dict(
        slug="airak-2-5",
        category="jackets", subcategory="shell", gender="mens",
        activity_tags=["Shell"],
        name_en="Airak 2.5L Jacket Men",
        model_number="607610",
        price="¥36,960",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Airak 2.5L Jacket — lightweight PERTEX Shield Revolve waterproof shell, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Packed into pocket"],
        kf_items=[
            ("Shell", "PERTEX Shield Revolve, 2.5L"),
            ("Weight", "350g (men's size L)"),
            ("Waterproof", "20,000mm"),
            ("Hood", "Yes, adjustable, brimmed"),
        ],
        about=("A lightweight, fully waterproof shell built from PERTEX Shield Revolve — an all-polyester "
               "\"mono-material\" construction that's easier to recycle at end of life. Simpler and lighter than "
               "the 3-layer Airak GTX, it's an easy jacket to keep in a day pack for whatever the forecast "
               "brings, with hand pockets that double as extra ventilation and a hood with a stiffened brim."),
        features=[
            "PERTEX Shield Revolve 2.5-layer waterproof fabric, all-polyester mono-material build",
            "bluesign-approved fabric",
            "Adjustable hood with stiffened brim",
            "Large Velcro-adjustable cuffs",
            "Zippered hand pockets double as ventilation",
            "Adjustable hem and waist",
            "Full-length, water-repellent front zip",
            "Reflective details",
            "Stows into its own pocket",
        ],
        specs_rows=[
            ("Shell", "100% polyester, PERTEX Shield Revolve, 2.5-layer laminate, bluesign-approved"),
            ("Waterproofing", "20,000mm hydrostatic head"),
            ("Breathability", "Highly breathable PERTEX Shield Revolve membrane (not RET-rated by Haglöfs)"),
            ("Weight", "350g (men's size L)"),
        ],
        size_headers=[],
        size_rows=[],
        size_note="Detailed cm measurements for this style weren't available online at publish time — please ask any staff member to bring out your size and try it on in store.",
        colors=["True Black", "Tarn Blue", "Oak Brown", "Tech Red", "Chlorophyll Green", "Purple Fog"],
        sizes=["S", "M", "L", "XL"],
        best_for="A simpler, lighter waterproof shell to always have on hand — day hikes, travel, everyday rain",
        images=[
            {"src": "../assets/img/airak-2-5-true-black-front.webp",
             "alt": "Airak 2.5L Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/airak-2-5-true-black-back.webp",
             "alt": "Airak 2.5L Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/airak-2-5-tarn-blue-front.webp",
             "alt": "Airak 2.5L Jacket, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/airak-2-5-tarn-blue-back.webp",
             "alt": "Airak 2.5L Jacket, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/airak-2-5-oak-brown-front.webp",
             "alt": "Airak 2.5L Jacket, Oak Brown colorway, front",
             "caption": "Oak Brown — Front"},
            {"src": "../assets/img/airak-2-5-oak-brown-back.webp",
             "alt": "Airak 2.5L Jacket, Oak Brown colorway, back",
             "caption": "Oak Brown — Back"},
            {"src": "../assets/img/airak-2-5-red-front.webp",
             "alt": "Airak 2.5L Jacket, Tech Red colorway, front",
             "caption": "Tech Red — Front"},
            {"src": "../assets/img/airak-2-5-red-back.webp",
             "alt": "Airak 2.5L Jacket, Tech Red colorway, back",
             "caption": "Tech Red — Back"},
            {"src": "../assets/img/airak-2-5-chlorophyll-green-front.webp",
             "alt": "Airak 2.5L Jacket, Chlorophyll Green colorway, front",
             "caption": "Chlorophyll Green — Front"},
            {"src": "../assets/img/airak-2-5-chlorophyll-green-back.webp",
             "alt": "Airak 2.5L Jacket, Chlorophyll Green colorway, back",
             "caption": "Chlorophyll Green — Back"},
            {"src": "../assets/img/airak-2-5-purple-fog-front.webp",
             "alt": "Airak 2.5L Jacket, Purple Fog colorway, front",
             "caption": "Purple Fog — Front"},
            {"src": "../assets/img/airak-2-5-purple-fog-back.webp",
             "alt": "Airak 2.5L Jacket, Purple Fog colorway, back",
             "caption": "Purple Fog — Back"},
        ],
        card_tag="2.5L Shell",
        card_name="Airak 2.5L Jacket",
        mini_specs=["PERTEX Shield Revolve", "350g", "6 colors in store"],
        thumb_src="assets/img/airak-2-5-true-black-front.webp",
        thumb_alt="Airak 2.5L Jacket",
        radar_scores=[4, 4, 5, 4, 4],
        radar_alt="Airak 2.5L Jacket fit chart: very packable, solidly waterproof and breathable",
        compare=dict(shell_insulation="PERTEX Shield Revolve 2.5L / Shell only", waterproof="20,000mm",
                     breathability="— (not RET-rated)", weight="350g (men's size L)", best_for_short="Lightest, most packable everyday shell"),
    ),
    dict(
        slug="airak-2-5-women",
        category="jackets", subcategory="shell", gender="womens",
        activity_tags=["Shell"],
        name_en="Airak 2.5L Jacket Women",
        model_number="607615",
        price="¥36,960",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Airak 2.5L Jacket Women — lightweight PERTEX Shield Revolve waterproof shell, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Packed into pocket"],
        kf_items=[
            ("Shell", "PERTEX Shield Revolve, 2.5L"),
            ("Weight", "310g (women's size M)"),
            ("Waterproof", "20,000mm"),
            ("Hood", "Yes, adjustable, with peak"),
        ],
        about=("The women's Airak 2.5L — a lightweight, fully waterproof shell built from PERTEX Shield Revolve, "
               "an all-polyester \"mono-material\" construction that's easier to recycle at end of life. Simpler "
               "and lighter than the 3-layer Airak GTX, it's an easy jacket to keep in a day pack for whatever "
               "the forecast brings, with front pockets that double as extra ventilation."),
        features=[
            "PERTEX Shield Revolve 2.5-layer waterproof fabric, all-polyester mono-material build",
            "bluesign-approved fabric",
            "Adjustable hood with peak",
            "Full-length front zip with water-repellent zips",
            "2 zippered front pockets double as side ventilation",
            "Adjustable sleeve cuffs, hem and waistband",
            "Reflective details",
            "Stows into its own pocket",
        ],
        specs_rows=[
            ("Shell", "100% polyester, PERTEX Shield Revolve, 2.5-layer laminate, bluesign-approved"),
            ("Waterproofing", "20,000mm hydrostatic head"),
            ("Breathability", "Highly breathable PERTEX Shield Revolve membrane (not RET-rated by Haglöfs)"),
            ("Weight", "310g (women's size M)"),
        ],
        size_headers=[],
        size_rows=[],
        size_note="Detailed cm measurements for this style weren't available online at publish time — please ask any staff member to bring out your size and try it on in store.",
        colors=["True Black"],
        sizes=["XS", "S", "M", "L"],
        best_for="A simpler, lighter waterproof shell to always have on hand — day hikes, travel, everyday rain",
        images=[
            {"src": "../assets/img/airak-2-5-women-true-black-front.webp",
             "alt": "Airak 2.5L Jacket Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/airak-2-5-women-true-black-back.webp",
             "alt": "Airak 2.5L Jacket Women, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="2.5L Shell",
        card_name="Airak 2.5L Jacket Women",
        mini_specs=["PERTEX Shield Revolve", "310g", "Packable"],
        thumb_src="assets/img/airak-2-5-women-true-black-front.webp",
        thumb_alt="Airak 2.5L Jacket Women",
        radar_scores=[4, 4, 5, 4, 4],
        radar_alt="Airak 2.5L Jacket Women fit chart: very packable, solidly waterproof and breathable",
        compare=dict(shell_insulation="PERTEX Shield Revolve 2.5L / Shell only", waterproof="20,000mm",
                     breathability="— (not RET-rated)", weight="310g (women's size M)", best_for_short="Lightest, most packable everyday shell"),
    ),
    dict(
        slug="astral",
        category="jackets", subcategory="shell", gender="mens",
        activity_tags=["Shell"],
        name_en="Astral Jacket Men",
        model_number="607593",
        price="¥64,900",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Astral Jacket — 2-layer GORE-TEX hardshell with a ski-pass pocket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "GORE-TEX 2L, ePE laminate"),
            ("Weight", "590g (men's size L)"),
            ("Waterproof", "28,000mm"),
            ("Pockets", "Chest, hand, ski-pass pocket"),
        ],
        about=("A do-everything 2-layer GORE-TEX shell with the pocket layout of a ski jacket — a left-arm "
               "ski-pass pocket, backpack-compatible hand pockets and a zippered chest pocket — but cut and "
               "finished for everyday wear rather than the lift line. A reinforced, two-way adjustable hood and "
               "water-repellent underarm zips round it out as a genuinely all-weather piece."),
        features=[
            "GORE-TEX 2L shell with ePE laminate, mesh lining",
            "79% polyamide / 21% polyurethane face fabric, PFC-free DWR, bluesign-approved",
            "Two-way adjustable hood with reinforced brim",
            "Water-repellent underarm ventilation zips",
            "2 zippered hand pockets, backpack-compatible",
            "1 zippered chest pocket",
            "Left-arm ski-pass pocket",
            "Inside 1 zipped + 1 open pocket",
            "Velcro-adjustable cuffs, sized to fit over gloves",
        ],
        specs_rows=[
            ("Shell", "79% polyamide / 21% polyurethane, 134g/m², GORE-TEX 2L (ePE laminate), PFC-free DWR, bluesign-approved"),
            ("Lining", "100% recycled polyester mesh, 75D"),
            ("Waterproofing", "28,000mm hydrostatic head"),
            ("Breathability", "RET 20"),
            ("Weight", "590g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "118.0", "105.5", "78.0", "84.5"],
            ["M", "124.0", "111.5", "79.0", "86.0"],
            ["L", "130.0", "117.5", "80.0", "87.5"],
            ["XL", "136.0", "123.5", "81.0", "89.0"],
            ["XXL", "142.0", "129.5", "82.0", "90.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Tarn Blue", "Teak Brown"],
        sizes=["S", "M", "L", "XL"],
        best_for="An all-weather GORE-TEX shell with a ski-pass pocket, equally at home on the hill or around town",
        images=[
            {"src": "../assets/img/astral-true-black-front.webp",
             "alt": "Astral Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/astral-true-black-back.webp",
             "alt": "Astral Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/astral-tarn-blue-front.webp",
             "alt": "Astral Jacket, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/astral-tarn-blue-back.webp",
             "alt": "Astral Jacket, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
            {"src": "../assets/img/astral-brown-front.webp",
             "alt": "Astral Jacket, Teak Brown colorway, front",
             "caption": "Teak Brown — Front"},
            {"src": "../assets/img/astral-brown-back.webp",
             "alt": "Astral Jacket, Teak Brown colorway, back",
             "caption": "Teak Brown — Back"},
        ],
        card_tag="GORE-TEX Shell",
        card_name="Astral Jacket",
        mini_specs=["GORE-TEX 2L", "590g", "Ski-pass pocket"],
        thumb_src="assets/img/astral-true-black-front.webp",
        thumb_alt="Astral Jacket",
        radar_scores=[5, 3, 3, 5, 3],
        radar_alt="Astral Jacket fit chart: strongest for waterproofing and wind resistance, heavier and less packable",
        compare=dict(shell_insulation="GORE-TEX 2L / Shell only", waterproof="28,000mm",
                     breathability="20", weight="590g (men's size L)", best_for_short="All-weather shell with a ski-pass pocket"),
    ),
    dict(
        slug="astral-women",
        category="jackets", subcategory="shell", gender="womens",
        activity_tags=["Shell"],
        name_en="Astral Jacket Women",
        model_number="607563",
        price="¥64,900",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Astral Jacket Women — 2-layer GORE-TEX hardshell with a ski-pass pocket, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "GORE-TEX 2L, ePE laminate"),
            ("Weight", "500g (women's size M)"),
            ("Waterproof", "28,000mm"),
            ("Pockets", "Chest, hand, ski-pass pocket"),
        ],
        about=("The women's Astral — a do-everything 2-layer GORE-TEX shell with the pocket layout of a ski "
               "jacket (a ski-pass pocket, backpack-compatible hand pockets and a zippered chest pocket) but cut "
               "and finished for everyday wear rather than the lift line. A reinforced, two-way adjustable hood "
               "and water-repellent underarm zips round it out as a genuinely all-weather piece."),
        features=[
            "GORE-TEX 2L shell with ePE laminate, mesh lining",
            "100% polyamide face fabric, 40D, PFC-free DWR, bluesign-approved",
            "Two-way adjustable hood with reinforced peak",
            "Water-repellent underarm ventilation zips",
            "2 zippered hand pockets, designed for a backpack hip belt",
            "1 zippered chest pocket",
            "Ski-pass pocket",
            "Inside 1 zipped + 1 open pocket",
            "Velcro-adjustable cuffs",
        ],
        specs_rows=[
            ("Shell", "100% polyamide, 40D, GORE-TEX 2L (ePE laminate), PFC-free DWR, bluesign-approved"),
            ("Lining", "100% recycled polyester mesh"),
            ("Waterproofing", "28,000mm hydrostatic head"),
            ("Breathability", "Not separately rated for this size — see men's Astral for the fabric's RET figure"),
            ("Weight", "500g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "104.0", "96.0", "109.0", "69.0", "76.0"],
            ["M", "110.0", "102.0", "115.0", "70.0", "77.5"],
            ["L", "116.0", "108.0", "121.0", "71.0", "79.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). XS and XL may also be available — please ask staff. Multiply by 0.39 for an approximate inch value.",
        colors=["True Black"],
        sizes=["XS", "S", "M", "L"],
        best_for="An all-weather GORE-TEX shell with a ski-pass pocket, equally at home on the hill or around town",
        images=[
            {"src": "../assets/img/astral-women-true-black-front.webp",
             "alt": "Astral Jacket Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/astral-women-true-black-back.webp",
             "alt": "Astral Jacket Women, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="GORE-TEX Shell",
        card_name="Astral Jacket Women",
        mini_specs=["GORE-TEX 2L", "500g", "Ski-pass pocket"],
        thumb_src="assets/img/astral-women-true-black-front.webp",
        thumb_alt="Astral Jacket Women",
        radar_scores=[5, 3, 3, 5, 3],
        radar_alt="Astral Jacket Women fit chart: strongest for waterproofing and wind resistance, heavier and less packable",
        compare=dict(shell_insulation="GORE-TEX 2L / Shell only", waterproof="28,000mm",
                     breathability="— (not separately rated)", weight="500g (women's size M)", best_for_short="All-weather shell with a ski-pass pocket"),
    ),
    dict(
        slug="breeze",
        category="jackets", subcategory="shell", gender="mens",
        activity_tags=["Shell"],
        name_en="Breeze Jacket Men",
        model_number="607680",
        price="¥31,900",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Breeze Jacket — relaxed, everyday waterproof rain shell, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "PROOF 2L plain weave"),
            ("Weight", "623g (men's size L)"),
            ("Waterproof", "15,000mm"),
            ("Fit", "Standard, relaxed"),
        ],
        about=("A relaxed, everyday waterproof shell for days when the forecast is wet but you're not headed "
               "into the mountains — running errands, commuting, or just waiting at the bus stop. The PROOF 2L "
               "fabric keeps the rain out, a fleece-lined chin guard keeps the zip from chafing, and the longer "
               "hem and standard fit leave room to layer underneath."),
        features=[
            "PROOF 2L waterproof, breathable fabric",
            "100% recycled polyester, bluesign-approved, PFAS-free DWR",
            "Adjustable, full-cover hood with brim",
            "Drawcord-adjustable hood and hem",
            "Velcro-adjustable cuffs",
            "2 zippered hand pockets",
            "Fleece-lined chin guard",
            "Standard, relaxed fit with a longer hem",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyester, PROOF 2L plain weave, 75D, 150g/m², PFAS-free DWR, bluesign-approved"),
            ("Lining", "100% recycled polyester taffeta, 75D, 83g/m²"),
            ("Waterproofing", "15,000mm hydrostatic head"),
            ("Breathability", "15,000 g/m²/24h"),
            ("Weight", "623g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "115.5", "109.5", "78.0", "85.0"],
            ["M", "121.5", "115.5", "79.0", "86.5"],
            ["L", "127.5", "121.5", "80.0", "88.0"],
            ["XL", "133.5", "127.5", "81.0", "89.5"],
            ["XXL", "139.5", "133.5", "82.0", "91.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Tarn Blue"],
        sizes=["S", "M", "L", "XL"],
        best_for="A relaxed, everyday waterproof shell for wet commutes and errands, not just the mountains",
        images=[
            {"src": "../assets/img/breeze-true-black-front.webp",
             "alt": "Breeze Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/breeze-true-black-back.webp",
             "alt": "Breeze Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/breeze-tarn-blue-front.webp",
             "alt": "Breeze Jacket, Tarn Blue colorway, front",
             "caption": "Tarn Blue — Front"},
            {"src": "../assets/img/breeze-tarn-blue-back.webp",
             "alt": "Breeze Jacket, Tarn Blue colorway, back",
             "caption": "Tarn Blue — Back"},
        ],
        card_tag="PROOF Shell",
        card_name="Breeze Jacket",
        mini_specs=["PROOF 2L", "623g", "Relaxed everyday fit"],
        thumb_src="assets/img/breeze-true-black-front.webp",
        thumb_alt="Breeze Jacket",
        radar_scores=[3, 3, 2, 4, 4],
        radar_alt="Breeze Jacket fit chart: a lighter-duty, everyday waterproof shell rather than a technical one",
        compare=dict(shell_insulation="PROOF 2L / Shell only", waterproof="15,000mm",
                     breathability="15,000 g/m²/24h", weight="623g (men's size L)", best_for_short="Relaxed everyday rain shell"),
    ),
    dict(
        slug="breeze-women",
        category="jackets", subcategory="shell", gender="womens",
        activity_tags=["Shell"],
        name_en="Breeze Jacket Women",
        model_number="607681",
        price="¥31,900",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Breeze Jacket Women — relaxed, everyday waterproof rain shell, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "PROOF 2L plain weave"),
            ("Weight", "529g (women's size M)"),
            ("Waterproof", "15,000mm"),
            ("Fit", "Standard"),
        ],
        about=("The women's Breeze — a relaxed, everyday waterproof shell for days when the forecast is wet but "
               "you're not headed into the mountains. The PROOF 2L fabric keeps the rain out, a fleece-lined "
               "chin guard keeps the zip from chafing, and a drawcord hem lets you dial in the fit over whatever "
               "you're wearing underneath."),
        features=[
            "PROOF 2L waterproof, breathable fabric",
            "100% recycled polyester, bluesign-approved, PFAS-free DWR",
            "Adjustable, full-cover hood with brim",
            "2 zippered hand pockets",
            "Drawcord-adjustable hem",
            "Velcro-adjustable cuffs",
            "Fleece-lined chin guard",
            "Standard fit",
        ],
        specs_rows=[
            ("Shell", "100% recycled polyester, PROOF 2L plain weave, 75D, 150g/m², PFAS-free DWR, bluesign-approved"),
            ("Lining", "100% recycled polyester taffeta, 75D, 83g/m²"),
            ("Waterproofing", "15,000mm hydrostatic head"),
            ("Breathability", "15,000 g/m²/24h"),
            ("Weight", "529g (women's size M)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "97.0", "94.0", "68.5", "76.5"],
            ["S", "103.0", "100.0", "69.5", "78.0"],
            ["M", "109.0", "106.0", "70.5", "79.5"],
            ["L", "115.0", "112.0", "71.5", "81.0"],
            ["XL", "121.0", "118.0", "72.5", "83.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black"],
        sizes=["XS", "S", "M", "L"],
        best_for="A relaxed, everyday waterproof shell for wet commutes and errands, not just the mountains",
        images=[
            {"src": "../assets/img/breeze-women-true-black-front.webp",
             "alt": "Breeze Jacket Women, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/breeze-women-true-black-back.webp",
             "alt": "Breeze Jacket Women, True Black colorway, back",
             "caption": "True Black — Back"},
        ],
        card_tag="PROOF Shell",
        card_name="Breeze Jacket Women",
        mini_specs=["PROOF 2L", "529g", "Relaxed everyday fit"],
        thumb_src="assets/img/breeze-women-true-black-front.webp",
        thumb_alt="Breeze Jacket Women",
        radar_scores=[3, 3, 2, 4, 4],
        radar_alt="Breeze Jacket Women fit chart: a lighter-duty, everyday waterproof shell rather than a technical one",
        compare=dict(shell_insulation="PROOF 2L / Shell only", waterproof="15,000mm",
                     breathability="15,000 g/m²/24h", weight="529g (women's size M)", best_for_short="Relaxed everyday rain shell"),
    ),
    dict(
        slug="spitz-shell",
        category="jackets", subcategory="shell", gender="mens",
        activity_tags=["Shell"],
        name_en="Spitz GTX Pro II Jacket Men",
        model_number="608570",
        price="¥110,000",
        price_note=" (tax included, per uplnd.com JP listing — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Spitz GTX Pro II Jacket — 3-layer GORE-TEX PRO mountaineering shell, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "GORE-TEX PRO 3L, ePE laminate"),
            ("Weight", "520g (men's size L)"),
            ("Waterproof", "28,000mm"),
            ("Hood", "Yes, 3-way adjustable, helmet-compatible"),
        ],
        about=("Haglöfs' top-tier mountaineering shell, built on a 3-layer GORE-TEX PRO laminate for the most "
               "demanding days out — ski touring, alpine climbing, or anything where the weather can turn fast. "
               "A helmet-compatible hood, long underarm vents and reinforced shoulders and waist are all built "
               "around a harness-friendly, articulated cut — not a jacket most people need for a city rain shower, "
               "but the one to reach for when conditions get serious."),
        features=[
            "GORE-TEX PRO 3-layer shell, PFAS-free ePE laminate",
            "70D 100% recycled polyamide face fabric",
            "Soft brushed tricot collar lining",
            "bluesign-approved fabric",
            "3-way adjustable, helmet-compatible hood with laminated brim",
            "Long, 2-way underarm ventilation zips",
            "Inner zipped mesh pocket, 2 zippered chest pockets",
            "Arm ski-pass pocket",
            "Adjustable hem, Velcro-adjustable cuffs",
            "2-way center front zip",
            "Raglan sleeves; reinforced shoulders and waist for harness use",
        ],
        specs_rows=[
            ("Shell", "70D 100% recycled polyamide, GORE-TEX PRO 3L (PFAS-free ePE laminate), bluesign-approved"),
            ("Collar lining", "Soft brushed tricot"),
            ("Waterproofing", "28,000mm hydrostatic head"),
            ("Breathability", "RET 13.5"),
            ("Weight", "520g (men's size L)"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["S", "116.0", "109.5", "112.5", "78.5", "86.5"],
            ["M", "122.0", "115.5", "118.5", "79.5", "88.0"],
            ["L", "128.0", "121.5", "124.5", "80.5", "89.5"],
            ["XL", "134.0", "127.5", "130.5", "81.5", "91.0"],
            ["XXL", "140.0", "133.5", "136.5", "82.5", "92.5"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). Multiply by 0.39 for an approximate inch value.",
        colors=["True Black", "Stone Brick/Magnetit"],
        sizes=["S", "M", "L", "XL"],
        best_for="Haglöfs' top-tier mountaineering shell — ski touring, alpine climbing, serious weather",
        images=[
            {"src": "../assets/img/spitz-shell-true-black-front.webp",
             "alt": "Spitz GTX Pro II Jacket, True Black colorway, front",
             "caption": "True Black — Front"},
            {"src": "../assets/img/spitz-shell-true-black-back.webp",
             "alt": "Spitz GTX Pro II Jacket, True Black colorway, back",
             "caption": "True Black — Back"},
            {"src": "../assets/img/spitz-shell-colorblock-front.webp",
             "alt": "Spitz GTX Pro II Jacket, Stone Brick/Magnetit colorway, front",
             "caption": "Stone Brick/Magnetit — Front"},
            {"src": "../assets/img/spitz-shell-colorblock-back.webp",
             "alt": "Spitz GTX Pro II Jacket, Stone Brick/Magnetit colorway, back",
             "caption": "Stone Brick/Magnetit — Back"},
        ],
        card_tag="GORE-TEX Pro Shell",
        card_name="Spitz GTX Pro II Jacket",
        mini_specs=["GORE-TEX PRO 3L", "520g", "Helmet-compatible hood"],
        thumb_src="assets/img/spitz-shell-true-black-front.webp",
        thumb_alt="Spitz GTX Pro II Jacket",
        radar_scores=[5, 4, 3, 5, 4],
        radar_alt="Spitz GTX Pro II Jacket fit chart: top-tier waterproofing and wind resistance, built for serious conditions",
        compare=dict(shell_insulation="GORE-TEX PRO 3L / Shell only", waterproof="28,000mm",
                     breathability="13.5", weight="520g (men's size L)", best_for_short="Top-tier mountaineering shell"),
    ),
    dict(
        slug="spitz-shell-women",
        category="jackets", subcategory="shell", gender="womens",
        activity_tags=["Shell"],
        name_en="Spitz GTX Pro II Jacket Women",
        model_number="608571",
        price="¥110,000",
        price_note=" (tax included; same listed price as the men's style at uplnd.com — confirm final total and current stock with staff)",
        meta_desc="Haglöfs Spitz GTX Pro II Jacket Women — 3-layer GORE-TEX PRO mountaineering shell, specs and sizing for international customers.",
        gallery_labels=["Front", "Back", "Hood up"],
        kf_items=[
            ("Shell", "GORE-TEX PRO 3L, ePE laminate"),
            ("Weight", "460g"),
            ("Waterproof", "GORE-TEX PRO 3L"),
            ("Hood", "Yes, 3-way adjustable, helmet-compatible"),
        ],
        about=("The women's Spitz GTX Pro II — Haglöfs' top-tier mountaineering shell, built on a 3-layer "
               "GORE-TEX PRO laminate for the most demanding days out. A helmet-compatible hood, long underarm "
               "vents and a profiled cut for climbing-harness use make this the one to reach for when conditions "
               "get serious, not an everyday city rain shell."),
        features=[
            "GORE-TEX PRO 3-layer shell, PFAS-free ePE laminate",
            "bluesign-approved fabric",
            "3-way adjustable, helmet-compatible hood",
            "Long underarm ventilation zips",
            "Easy-access pockets",
            "Profiled cut for climbing-harness use",
            "Reinforced shoulders and hips",
        ],
        specs_rows=[
            ("Shell", "70D 100% recycled polyamide, GORE-TEX PRO 3L (PFAS-free ePE laminate), bluesign-approved"),
            ("Waterproofing", "GORE-TEX PRO 3L — Haglöfs doesn't publish a separate mm figure for this style; see men's Spitz GTX Pro II (28,000mm) for the same laminate"),
            ("Breathability", "Not separately published for this size"),
            ("Weight", "460g"),
        ],
        size_headers=["Size", "Chest", "Waist width", "Hem width", "Body length", "Sleeve length"],
        size_rows=[
            ["XS", "104.0", "97.5", "105.5", "72.5", "76.5"],
            ["S", "110.0", "103.5", "111.5", "73.5", "78.0"],
            ["M", "116.0", "109.5", "117.5", "74.5", "79.5"],
            ["L", "122.0", "115.5", "123.5", "75.5", "81.0"],
        ],
        size_note="All measurements in cm, garment laid flat (external measurements). XL may also be available — please ask staff. Multiply by 0.39 for an approximate inch value.",
        colors=["Dew Green/Chlorophyll Green"],
        sizes=["XS", "S", "M", "L"],
        best_for="Haglöfs' top-tier mountaineering shell — ski touring, alpine climbing, serious weather",
        images=[
            {"src": "../assets/img/spitz-shell-women-colorblock-front.webp",
             "alt": "Spitz GTX Pro II Jacket Women, Dew Green/Chlorophyll Green colorway, front",
             "caption": "Dew Green/Chlorophyll Green — Front"},
            {"src": "../assets/img/spitz-shell-women-colorblock-back.webp",
             "alt": "Spitz GTX Pro II Jacket Women, Dew Green/Chlorophyll Green colorway, back",
             "caption": "Dew Green/Chlorophyll Green — Back"},
        ],
        card_tag="GORE-TEX Pro Shell",
        card_name="Spitz GTX Pro II Jacket Women",
        mini_specs=["GORE-TEX PRO 3L", "460g", "Helmet-compatible hood"],
        thumb_src="assets/img/spitz-shell-women-colorblock-front.webp",
        thumb_alt="Spitz GTX Pro II Jacket Women",
        radar_scores=[5, 4, 3, 5, 4],
        radar_alt="Spitz GTX Pro II Jacket Women fit chart: top-tier waterproofing and wind resistance, built for serious conditions",
        compare=dict(shell_insulation="GORE-TEX PRO 3L / Shell only", waterproof="28,000mm (men's style; same laminate)",
                     breathability="— (not separately published)", weight="460g", best_for_short="Top-tier mountaineering shell"),
    ),
]

def products_in(category_slug, gender=None, exclude_ski=False):
    out = [p for p in PRODUCTS if p["category"] == category_slug]
    if gender:
        out = [p for p in out if p["gender"] == gender]
    if exclude_ski:
        out = [p for p in out if "Ski" not in (p.get("activity_tags") or [])]
    return out

def ski_products_in(garment_category, gender=None):
    """Products in a garment category (jackets/pants) tagged for skiing —
    the cross-cutting activity filter that powers the standalone "Ski"
    category page. Jackets/Pants themselves stay untouched and will keep
    showing non-ski items too once those are added (hardshell, softshell,
    insulation, etc. for other activities)."""
    out = [p for p in products_in(garment_category, gender) if "Ski" in (p.get("activity_tags") or [])]
    return out

# ---------------------------------------------------------------
# Product page template + builder
# ---------------------------------------------------------------
TEMPLATE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name_en} — Haglöfs Shibuya</title>
<meta name="description" content="{meta_desc}">
<link rel="stylesheet" href="../assets/style.css">
</head>
<body class="has-ask-bar">

<header class="site-header">
  <div class="wrap">
    <a class="brand" href="../index.html">Haglöfs Shibuya<small>Shop Guide</small></a>
    <div class="header-right">
      <nav><a href="../index.html">All items</a></nav>
      {lang_switch}
    </div>
  </div>
</header>

<div class="wrap">

  <a class="back-link" href="{back_href}">&larr; {back_label}</a>

  <div class="gallery">
{gallery}
  </div>

  <div class="product-head">
    <div class="model-tag">Haglöfs · Style {model_number}</div>
    <h1>{name_en}</h1>
    <p class="price">{price}<small>{price_note}</small></p>
    <p class="currency-note">Paying in another currency? Rates vary by country and change daily — search &quot;JPY to [your currency]&quot; online for today's rate.</p>
    <div class="best-for">Best for: {best_for}</div>
    {activity_pills}
    <div class="radar-chart-block">
      <p class="radar-chart-caption">Fit chart</p>
      <img src="../assets/img/radar-{slug}.svg" loading="eager" decoding="sync" alt="{name_en} fit chart ({axes_str})">
    </div>
  </div>

  <div class="key-features">
{key_features}
  </div>

  <section class="section-block">
    <h2>About this item</h2>
    <p>{about}</p>
  </section>

{insulation_section}
  <section class="section-block">
    <h2>Key features</h2>
    <ul class="feature-list">
{features}
    </ul>
  </section>

  <section class="section-block">
    <h2>Materials &amp; specs</h2>
    <table class="specs">
{specs}
    </table>
  </section>

  <section class="section-block">
{size_section}
  </section>

  <section class="section-block">
    <h2>Colors &amp; sizes in this style</h2>
    <p style="font-size:12.5px;color:var(--muted);margin:0 0 6px;">Colors</p>
    <div class="avail-grid">
{colors}
    </div>
    <p style="font-size:12.5px;color:var(--muted);margin:14px 0 6px;">Sizes</p>
    <div class="avail-grid">
{sizes}
    </div>
    <p class="stock-note">Sizes shown above run {size_note_range}. Some items and colors may also be available in other sizes depending on style — please ask staff to confirm what's currently in stock.</p>
  </section>

  <section class="section-block">
    <h2>{related_heading}</h2>
    <div class="related-grid">
{related}
    </div>
  </section>

  <div class="staff-note">
    <strong>Tax-free shopping:</strong> Japan's tax refund system changed in November 2026 — you now pay the tax-included price here in store, then claim a refund of the consumption tax when you leave Japan. Show your passport and receipt at the tax refund counter at the airport (within 90 days of purchase). Ask staff for details.
  </div>

  <div class="staff-note">
    Not sure which one fits your trip? Feel free to show this page to any Haglöfs Shibuya staff member — we're happy to help.
  </div>

</div>

<footer class="site-footer">
  <div class="wrap">
    <span>Haglöfs Shibuya · RCT Japan</span>
    <span>Feel free to ask any staff member — we're happy to help with sizing, color or anything else.</span>
  </div>
</footer>

<div class="ask-staff-bar">Need help deciding? <strong>Ask any staff member</strong> — we're happy to help.</div>

<script>
(function(){{
  var ENDPOINT = "https://haglofs-shibuya-analytics.ktatebe.workers.dev/collect";
  var path = location.pathname;
  function send(data){{
    try {{
      var blob = new Blob([JSON.stringify(data)], {{type: "application/json"}});
      if (navigator.sendBeacon) {{ navigator.sendBeacon(ENDPOINT, blob); }}
      else if (window.fetch) {{ fetch(ENDPOINT, {{method:"POST", body: blob, keepalive:true, mode:"cors"}}); }}
    }} catch (e) {{}}
  }}
  send({{type:"pageview", path: path}});
  var start = Date.now();
  var sent = false;
  function sendDuration(){{
    if (sent) return;
    sent = true;
    send({{type:"duration", path: path, dur_ms: Date.now() - start}});
  }}
  document.addEventListener("visibilitychange", function(){{
    if (document.visibilityState === "hidden") sendDuration();
  }});
  window.addEventListener("pagehide", sendDuration);
  document.addEventListener("click", function(e){{
    var el = e.target.closest ? e.target.closest("[data-track]") : null;
    if (el) send({{type:"click", path: path, label: el.getAttribute("data-track")}});
  }});
}})();
</script>
</body>
</html>
'''

def build_product_page(p):
    slug = p["slug"]
    cat = CATEGORY_BY_SLUG[p["category"]]
    if "Ski" not in (p.get("activity_tags") or []) and (p["category"], p.get("subcategory")) in NONSKI_AXIS_OVERRIDES:
        axes = NONSKI_AXIS_OVERRIDES[(p["category"], p.get("subcategory"))]
    else:
        axes = AXIS_SETS[p["category"]]

    badge = fill_type_badge(p)
    gallery = gallery_images_html(p["images"], badge=badge) if p.get("images") else gallery_html(p["gallery_labels"], badge=badge)
    key_features = kf_html(p["kf_items"])
    feat_list = feature_list_html(p["features"])
    specs = specs_table_html(p["specs_rows"])

    if p["size_headers"]:
        head, body = size_table_html(p["size_headers"], p["size_rows"])
        size_section = f'''    <h2>Size chart (cm)</h2>
    <p class="scroll-hint">Swipe left to see all columns &rarr;</p>
    <div class="size-table-wrap">
      <table class="size">
        <thead><tr>{head}</tr></thead>
        <tbody>
{body}
        </tbody>
      </table>
    </div>
    <p class="size-note">{p['size_note']}</p>'''
    else:
        size_section = f'''    <h2>Size chart</h2>
    <p class="size-note">{p['size_note']}</p>'''

    colors_html = color_chips_html(p["colors"])
    sizes_html = chips_html(p["sizes"])
    size_note_range = "XS–L" if p["gender"] == "womens" else "S–XL"

    # Ski-tagged products now live only under the Ski > Jackets/Pants
    # sub-pages (the generic Jackets/Pants category pages exclude them —
    # see exclude_ski on products_in), so their "back" link — and their
    # "Compare with other ___" section — should scope to that room instead
    # of the full category. Likewise, a non-ski jacket filed under a
    # Jackets "room" (e.g. Insulation) should scope to that room, not the
    # whole Jackets category (which would otherwise mix ski shells in with
    # down/synthetic-insulated jackets in the same compare list).
    jacket_sub = next((s for s in ALL_JACKET_ROOM_SUBCATEGORIES if p.get("subcategory") in s.get("subcategory_values", ())), None)
    if "Ski" in (p.get("activity_tags") or []):
        back_href = f"../category/ski-{cat['slug']}.html"
        back_label = f"Ski {cat['label'].lower()}"
        related_pool = ski_products_in(p["category"], p["gender"])
    elif cat["slug"] == "jackets" and jacket_sub:
        back_href = f"../category/{jacket_sub['slug']}.html"
        back_label = jacket_sub["heading"]
        related_pool = jacket_sub["products_fn"](p["gender"])
    else:
        back_href = f"../category/{cat['slug']}.html"
        back_label = f"All {cat['label'].lower()}"
        related_pool = products_in(p["category"], gender=p["gender"])
    related = related_html(related_pool, slug)

    html = TEMPLATE.format(
        slug=slug, name_en=p["name_en"], model_number=p["model_number"],
        price=p["price"], price_note=p["price_note"], meta_desc=p["meta_desc"],
        gallery=gallery, key_features=key_features, about=p["about"],
        features=feat_list, specs=specs, size_section=size_section,
        colors=colors_html, sizes=sizes_html, size_note_range=size_note_range, related=related,
        best_for=p["best_for"],
        back_href=back_href,
        back_label=back_label,
        activity_pills=activity_pills_html(p.get("activity_tags")),
        axes_str=" / ".join(axes),
        related_heading=f"Compare with other {cat['label'].lower()} in this category",
        insulation_section=insulation_section_html(p),
        lang_switch=lang_switch_html("en", f"products/{slug}.html"),
    )
    out_path = os.path.join(OUT_DIR, f"{slug}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", out_path)

    write_radar_svg(slug, p["radar_scores"], axes)
    print("wrote", os.path.join(IMG_DIR, f"radar-{slug}.svg"))

# ---------------------------------------------------------------
# Category-page card row (used on category/<slug>.html) + builder
# ---------------------------------------------------------------
def radar_row_html(p, path_prefix=""):
    tag_pills = activity_pills_html(p.get("activity_tags"))
    badge_html = fill_badge_html(fill_type_badge(p))
    if p.get("images"):
        thumb_html = f'<div class="radar-row-thumb">{badge_html}<img src="{path_prefix}{p["thumb_src"]}" alt="{p["thumb_alt"]}"></div>'
    else:
        thumb_html = f'<div class="radar-row-thumb radar-row-thumb-placeholder">{badge_html}{PLACEHOLDER_ICON}</div>'
    return f'''      <a class="radar-row" href="{path_prefix}products/{p['slug']}.html">
        <div class="radar-row-card">
          {thumb_html}
          <div class="radar-row-info">
            <div class="card-tag">{p['card_tag']}</div>
            <h3>{p['card_name']}</h3>
            {tag_pills}
            <div class="mini-specs">
              {''.join(f'<span>{s}</span>' for s in p['mini_specs'])}
            </div>
          </div>
        </div>
        <div class="radar-row-chart">
          <p class="radar-chart-caption radar-chart-caption-sm">Fit chart</p>
          <img src="{path_prefix}assets/img/radar-{p['slug']}.svg" loading="eager" decoding="sync" alt="{p['radar_alt']}">
        </div>
      </a>'''

def compare_table_html(cat_slug, products):
    headers = COMPARE_HEADERS.get(cat_slug)
    if not headers or not products:
        return ""
    head_html = ''.join(f'<th>{h}</th>' if i > 0 else f'<th class="row-label">{h}</th>' for i, h in enumerate(headers))
    rows = []
    for p in products:
        c = p.get("compare")
        if not c:
            continue
        rows.append(
            f'          <tr>\n'
            f'            <th class="row-label"><a class="compare-name-link" data-track="compare-view-details" href="../products/{p["slug"]}.html">'
            f'<span class="compare-name-text">{p["card_name"]}</span>'
            f'<span class="compare-view-details">View full details &rarr;</span></a></th>\n'
            f'            <td>{c["shell_insulation"]}</td>\n'
            f'            <td>{c["waterproof"]}</td>\n'
            f'            <td>{c["breathability"]}</td>\n'
            f'            <td>{c["weight"]}</td>\n'
            f'            <td>{c["best_for_short"]}</td>\n'
            f'          </tr>'
        )
    if not rows:
        return ""
    return f'''    <h2 style="margin-top:28px;">Quick compare</h2>
    <p class="scroll-hint">Swipe left to see all columns &rarr;</p>
    <div class="compare-wrap">
      <table class="compare">
        <caption>Key specs at a glance — tap a name to open the full page</caption>
        <thead>
          <tr>
            {head_html}
          </tr>
        </thead>
        <tbody>
{chr(10).join(rows)}
        </tbody>
      </table>
    </div>
    <p class="size-note">Figures above are men's size L / women's size M unless noted. Reference prices and specs — please confirm final price and stock with a staff member.</p>'''

def gender_panel_html(cat_slug, gender, label):
    # Ski items live only under the "Ski" category page now (see
    # ski_gender_panel_html) — the generic Jackets/Pants/etc. category pages
    # only show non-ski items, and will read as "Coming soon" until
    # non-ski jackets/pants are added. A product's own "Compare with
    # other ___ in this category" section on its product page is separate
    # (built via related_html + an unfiltered products_in call) and is
    # intentionally unaffected by this.
    products = products_in(cat_slug, gender, exclude_ski=True)
    if not products:
        return f'    <p class="category-empty-note">{label} items are not yet available on this guide — ask staff in store, or check back soon.</p>'
    rows = '\n'.join(radar_row_html(p, path_prefix="../") for p in products)
    compare = compare_table_html(cat_slug, products)
    out = f'    <div class="radar-list">\n{rows}\n    </div>'
    if compare:
        out += "\n" + compare
    return out

CATEGORY_TEMPLATE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{label} — Haglöfs Shibuya</title>
<meta name="description" content="{meta_desc}">
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="../index.html">Haglöfs Shibuya<small>Shop Guide</small></a>
    <div class="header-right">
      <nav><a href="../index.html">All items</a></nav>
      {lang_switch}
    </div>
  </div>
</header>

<div class="wrap">

  <a class="back-link" href="../index.html">&larr; All categories</a>

  <section class="section-block" style="border-top:none; padding-top:0;">
    <h1>{label}</h1>
    <p class="radar-note">{blurb}</p>

    <div class="gender-tabs">
      <span id="gender-jump-{slug}-mens" class="gender-jump-mens" aria-hidden="true"></span>
      <span id="gender-jump-{slug}-womens" class="gender-jump-womens" aria-hidden="true"></span>
      <input type="radio" name="gender-{slug}" id="gender-{slug}-mens">
      <input type="radio" name="gender-{slug}" id="gender-{slug}-womens">
      <label for="gender-{slug}-mens">Men's</label>
      <label for="gender-{slug}-womens">Women's</label>

      <div class="gender-panel">
{mens_panel}
      </div>
      <div class="gender-panel">
{womens_panel}
      </div>
    </div>
  </section>

</div>

<footer class="site-footer">
  <div class="wrap">
    <span>Haglöfs Shibuya · RCT Japan</span>
    <span>Feel free to ask any staff member — we're happy to help with sizing, color or anything else.</span>
  </div>
</footer>

<script>
(function(){{
  var ENDPOINT = "https://haglofs-shibuya-analytics.ktatebe.workers.dev/collect";
  var path = location.pathname;
  function send(data){{
    try {{
      var blob = new Blob([JSON.stringify(data)], {{type: "application/json"}});
      if (navigator.sendBeacon) {{ navigator.sendBeacon(ENDPOINT, blob); }}
      else if (window.fetch) {{ fetch(ENDPOINT, {{method:"POST", body: blob, keepalive:true, mode:"cors"}}); }}
    }} catch (e) {{}}
  }}
  send({{type:"pageview", path: path}});
  var start = Date.now();
  var sent = false;
  function sendDuration(){{
    if (sent) return;
    sent = true;
    send({{type:"duration", path: path, dur_ms: Date.now() - start}});
  }}
  document.addEventListener("visibilitychange", function(){{
    if (document.visibilityState === "hidden") sendDuration();
  }});
  window.addEventListener("pagehide", sendDuration);
  document.addEventListener("click", function(e){{
    var el = e.target.closest ? e.target.closest("[data-track]") : null;
    if (el) send({{type:"click", path: path, label: el.getAttribute("data-track")}});
  }});
}})();
</script>
</body>
</html>
'''

def build_category_page(cat):
    mens_panel = gender_panel_html(cat["slug"], "mens", "Men's")
    womens_panel = gender_panel_html(cat["slug"], "womens", "Women's")
    html = CATEGORY_TEMPLATE.format(
        slug=cat["slug"], label=cat["label"], blurb=cat["blurb"],
        meta_desc=f"{cat['label']} available at Haglöfs Shibuya — specs, features and sizing for international customers.",
        mens_panel=mens_panel, womens_panel=womens_panel,
        lang_switch=lang_switch_html("en", f"category/{cat['slug']}.html"),
    )
    out_path = os.path.join(CATEGORY_DIR, f"{cat['slug']}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", out_path)

# ---------------------------------------------------------------
# "Ski" category — a cross-cutting activity view on top of the
# Jackets/Pants garment-type categories (added 2026-11-13). Those two
# categories keep listing everything they always have (and will keep
# growing with non-ski items later); the Ski section just pulls out
# whichever of their products are tagged "Ski" and groups them by
# garment type.
#
# Structure (updated 2026-11-24): "Ski" is now a hub page
# (category/ski.html) with two tiles — "Jackets" and "Pants" — each
# linking to its own dedicated sub-page (category/ski-jackets.html,
# category/ski-pants.html) instead of stacking both garment types on
# one page. Each sub-page keeps the usual Men's/Women's tab pattern,
# scoped to just that garment type's ski products.
#
# Generalized (2026-11-28): the hub/sub-page machinery below
# (HUB_TEMPLATE, SUBPAGE_TEMPLATE, build_hub_page, build_subpage) is no
# longer Ski-specific — it's reused by the new Jackets hub (see
# "Jackets" section further down) to add a "room" for non-ski jacket
# types (starting with "Insulation") without duplicating the templates.
# Each subcategory entry is a dict with: slug, heading, blurb, page_label
# (the sub-page's <h1>), compare_category (which COMPARE_HEADERS to use),
# and products_fn(gender=None) returning that subcategory's product list.
# ---------------------------------------------------------------
SKI_SUBCATEGORIES = [
    {"slug": "ski-jackets", "heading": "Jackets",
     "blurb": "Ski jackets for resort, backcountry and touring.",
     "page_label": "Ski Jackets", "compare_category": "jackets",
     "products_fn": lambda gender=None: ski_products_in("jackets", gender)},
    {"slug": "ski-pants", "heading": "Pants",
     "blurb": "Ski pants for resort, backcountry and touring.",
     "page_label": "Ski Pants", "compare_category": "pants",
     "products_fn": lambda gender=None: ski_products_in("pants", gender)},
]

def ski_tile_count():
    return len(ski_products_in("jackets")) + len(ski_products_in("pants"))

SKI_CATEGORY_TEMPLATE = CATEGORY_TEMPLATE

HUB_TEMPLATE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{label} — Haglöfs Shibuya</title>
<meta name="description" content="{meta_desc}">
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>

<header class="site-header">
  <div class="wrap">
    <a class="brand" href="../index.html">Haglöfs Shibuya<small>Shop Guide</small></a>
    <div class="header-right">
      <nav><a href="../index.html">All items</a></nav>
      {lang_switch}
    </div>
  </div>
</header>

<div class="wrap">

  <a class="back-link" href="{back_href}">&larr; {back_label}</a>

  <section class="section-block" style="border-top:none; padding-top:0;">
    <h1>{label}</h1>
    <p class="radar-note">{blurb}</p>

    <div class="category-grid">
{subtiles}
    </div>
  </section>

</div>

<footer class="site-footer">
  <div class="wrap">
    <span>Haglöfs Shibuya · RCT Japan</span>
    <span>Feel free to ask any staff member — we're happy to help with sizing, color or anything else.</span>
  </div>
</footer>

<script>
(function(){{
  var ENDPOINT = "https://haglofs-shibuya-analytics.ktatebe.workers.dev/collect";
  var path = location.pathname;
  function send(data){{
    try {{
      var blob = new Blob([JSON.stringify(data)], {{type: "application/json"}});
      if (navigator.sendBeacon) {{ navigator.sendBeacon(ENDPOINT, blob); }}
      else if (window.fetch) {{ fetch(ENDPOINT, {{method:"POST", body: blob, keepalive:true, mode:"cors"}}); }}
    }} catch (e) {{}}
  }}
  send({{type:"pageview", path: path}});
  var start = Date.now();
  var sent = false;
  function sendDuration(){{
    if (sent) return;
    sent = true;
    send({{type:"duration", path: path, dur_ms: Date.now() - start}});
  }}
  document.addEventListener("visibilitychange", function(){{
    if (document.visibilityState === "hidden") sendDuration();
  }});
  window.addEventListener("pagehide", sendDuration);
  document.addEventListener("click", function(e){{
    var el = e.target.closest ? e.target.closest("[data-track]") : null;
    if (el) send({{type:"click", path: path, label: el.getAttribute("data-track")}});
  }});
}})();
</script>
</body>
</html>
'''

def hub_subtile_html(sub):
    count = len(sub["products_fn"]())
    if count == 0:
        return f'''      <div class="category-tile category-tile-soon">
        <div class="category-tile-label">{sub['heading']}</div>
        <div class="category-tile-count">Coming soon</div>
        <p class="category-tile-blurb">{sub['blurb']}</p>
      </div>'''
    style_word = "style" if count == 1 else "styles"
    return f'''      <a class="category-tile" href="{sub['slug']}.html">
        <div class="category-tile-label">{sub['heading']}</div>
        <div class="category-tile-count">{count} {style_word}</div>
        <p class="category-tile-blurb">{sub['blurb']}</p>
      </a>'''

def build_hub_page(cat, subcats, meta_desc, back_href="../index.html", back_label="All categories"):
    subtiles = '\n'.join(hub_subtile_html(sub) for sub in subcats)
    html = HUB_TEMPLATE.format(
        label=cat["label"], blurb=cat["blurb"], meta_desc=meta_desc, subtiles=subtiles,
        back_href=back_href, back_label=back_label,
        lang_switch=lang_switch_html("en", f"category/{cat['slug']}.html"),
    )
    out_path = os.path.join(CATEGORY_DIR, f"{cat['slug']}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", out_path)

def build_ski_hub_page(cat):
    build_hub_page(
        cat, SKI_SUBCATEGORIES,
        f"{cat['label']} gear available at Haglöfs Shibuya — jackets and pants for resort, backcountry and touring, specs and sizing for international customers.",
    )

SUBPAGE_TEMPLATE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{label} — Haglöfs Shibuya</title>
<meta name="description" content="{meta_desc}">
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="../index.html">Haglöfs Shibuya<small>Shop Guide</small></a>
    <div class="header-right">
      <nav><a href="../index.html">All items</a></nav>
      {lang_switch}
    </div>
  </div>
</header>

<div class="wrap">

  <a class="back-link" href="{hub_back_href}">&larr; {hub_back_label}</a>

  <section class="section-block" style="border-top:none; padding-top:0;">
    <h1>{label}</h1>
    <p class="radar-note">{blurb}</p>
{intro_block}
    <div class="gender-tabs">
      <span id="gender-jump-{slug}-mens" class="gender-jump-mens" aria-hidden="true"></span>
      <span id="gender-jump-{slug}-womens" class="gender-jump-womens" aria-hidden="true"></span>
      <input type="radio" name="gender-{slug}" id="gender-{slug}-mens">
      <input type="radio" name="gender-{slug}" id="gender-{slug}-womens">
      <label for="gender-{slug}-mens">Men's</label>
      <label for="gender-{slug}-womens">Women's</label>

      <div class="gender-panel">
{mens_panel}
      </div>
      <div class="gender-panel">
{womens_panel}
      </div>
    </div>
  </section>

</div>

<footer class="site-footer">
  <div class="wrap">
    <span>Haglöfs Shibuya · RCT Japan</span>
    <span>Feel free to ask any staff member — we're happy to help with sizing, color or anything else.</span>
  </div>
</footer>

<script>
(function(){{
  var ENDPOINT = "https://haglofs-shibuya-analytics.ktatebe.workers.dev/collect";
  var path = location.pathname;
  function send(data){{
    try {{
      var blob = new Blob([JSON.stringify(data)], {{type: "application/json"}});
      if (navigator.sendBeacon) {{ navigator.sendBeacon(ENDPOINT, blob); }}
      else if (window.fetch) {{ fetch(ENDPOINT, {{method:"POST", body: blob, keepalive:true, mode:"cors"}}); }}
    }} catch (e) {{}}
  }}
  send({{type:"pageview", path: path}});
  var start = Date.now();
  var sent = false;
  function sendDuration(){{
    if (sent) return;
    sent = true;
    send({{type:"duration", path: path, dur_ms: Date.now() - start}});
  }}
  document.addEventListener("visibilitychange", function(){{
    if (document.visibilityState === "hidden") sendDuration();
  }});
  window.addEventListener("pagehide", sendDuration);
  document.addEventListener("click", function(e){{
    var el = e.target.closest ? e.target.closest("[data-track]") : null;
    if (el) send({{type:"click", path: path, label: el.getAttribute("data-track")}});
  }});
}})();
</script>
</body>
</html>
'''

def subpage_panel_html(sub, gender, label):
    products = sub["products_fn"](gender)
    if not products:
        return f'    <p class="category-empty-note">{label} {sub["heading"].lower()} are not yet available on this guide — ask staff in store, or check back soon.</p>'
    rows = '\n'.join(radar_row_html(p, path_prefix="../") for p in products)
    compare = compare_table_html(sub["compare_category"], products)
    out = f'    <div class="radar-list">\n{rows}\n    </div>'
    if compare:
        out += "\n" + compare
    return out

def build_subpage(sub, hub_back_href, hub_back_label):
    mens_panel = subpage_panel_html(sub, "mens", "Men's")
    womens_panel = subpage_panel_html(sub, "womens", "Women's")
    html = SUBPAGE_TEMPLATE.format(
        slug=sub["slug"], label=sub["page_label"], blurb=sub["blurb"],
        meta_desc=f"{sub['page_label']} available at Haglöfs Shibuya — specs, features and sizing for international customers.",
        mens_panel=mens_panel, womens_panel=womens_panel,
        hub_back_href=hub_back_href, hub_back_label=hub_back_label,
        intro_block=sub.get("intro_html", ""),
        lang_switch=lang_switch_html("en", f"category/{sub['slug']}.html"),
    )
    out_path = os.path.join(CATEGORY_DIR, f"{sub['slug']}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", out_path)

def build_ski_subpage(sub):
    build_subpage(sub, hub_back_href="ski.html", hub_back_label="Ski")

# ---------------------------------------------------------------
# "Jackets" hub (added 2026-11-28) — same hub + sub-page pattern as Ski,
# for non-ski jacket "rooms" within the Jackets category. The generic
# Jackets category page already excludes ski-tagged items (exclude_ski,
# see gender_panel_html/category_tile_html above); this hub is what a
# non-ski jacket actually lands on once it's added to PRODUCTS. Each room
# is one entry in ALL_JACKET_ROOM_SUBCATEGORIES (defined further down)
# plus products tagged with its subcategory value(s).
# ---------------------------------------------------------------
def jackets_subcategory_products(subcategory_value, gender=None):
    return [p for p in products_in("jackets", gender, exclude_ski=True) if p.get("subcategory") == subcategory_value]

INSULATION_BADGE_SUBCATEGORIES = {"insulated", "vest-layer", "parka"}

def fill_type_badge(p):
    """The small corner-of-photo label distinguishing fill type (added
    2026-12, extended 2026-11-29 to the new Vests & Layers and Parkas
    rooms) — these are the Jackets rooms that mix "Down" and "Synthetic"
    products together, so this reuses each product's existing card_tag
    there and returns None everywhere else (no badge on ski jackets,
    pants, etc., where card_tag means something else)."""
    if p["category"] == "jackets" and p.get("subcategory") in INSULATION_BADGE_SUBCATEGORIES and "Ski" not in (p.get("activity_tags") or []):
        return p.get("card_tag")
    return None

# ---------------------------------------------------------------
# Down vs. Synthetic education content (added 2026-12). 建部さん asked for
# this because in-store QR codes point straight at a product's own page
# (not the category list), so each Down or Synthetic product needs its own
# full explanation — not just a one-liner pointing elsewhere. A product
# opts in by setting insulation_kind ("down" or "synthetic") plus
# insulation_fact_rows (a small specs-style table of that product's own
# grade facts); insulation_section_html(p) renders the shared intro/why
# text for that kind plus those product-specific facts. Products that
# don't set insulation_kind get an empty section (see TEMPLATE's
# {insulation_section} placeholder) — this never appears on ski jackets,
# pants, etc. The shorter side-by-side comparison on the Jackets >
# Insulation room page (ALL_JACKET_ROOM_SUBCATEGORIES' intro_html below)
# is the browsing-level version of the same information.
# ---------------------------------------------------------------
DOWN_EXPLAINER_INTRO = (
    "Down is prized for the best warmth-to-weight ratio of any insulation: natural down clusters trap a deep "
    "layer of still air, which your body heat then warms, so you get serious warmth without serious weight. "
    "It's also noticeably more comfortable to wear — down moves and drapes with your body rather than feeling "
    "stiff — and it compresses down to a fraction of its size, so it's easy to pack away once you don't need it."
)
DOWN_EXPLAINER_WHY = (
    "Down's one weakness is water. Each down cluster only insulates by trapping air, and when it gets wet the "
    "clusters stick together and collapse, so they can no longer trap that air — the jacket loses its loft and "
    "most of its warmth, and picks up weight and loses breathability in the process. Haglöfs treats every single "
    "filament of its H DOWN with a water-based, PFC-free hydrophobic coating to delay that collapse, so the down "
    "keeps its loft — and its warmth — far longer in damp or snowy conditions than untreated down would."
)
SYNTHETIC_EXPLAINER_INTRO = (
    "Synthetic insulation trades a little of down's warmth-to-weight advantage for three practical wins: it keeps "
    "insulating even when it's wet, it's machine washable at home rather than needing specialist down-cleaning, "
    "and it holds its shape through years of washing and compression — none of the \"down shift\" where loose "
    "fill migrates and clumps after repeated use."
)
SYNTHETIC_EXPLAINER_WHY = (
    "The reason comes down to structure. Down only insulates by trapping air between its clusters, and those "
    "clusters collapse when wet; synthetic fibers are solid and hold their shape — or, like Haglöfs' Mimic Silver, "
    "are compressed into a stable sheet rather than loose fill — so they keep trapping air and warming you even "
    "when damp, instead of matting down the way wet down does. That same solid structure is also what lets you "
    "machine-wash it without the insulation shifting or losing loft."
)

def insulation_section_html(p):
    kind = p.get("insulation_kind")
    if not kind:
        return ""
    if kind == "down":
        heading, intro, why = "Understanding this jacket's insulation: Down", DOWN_EXPLAINER_INTRO, DOWN_EXPLAINER_WHY
    else:
        heading, intro, why = "Understanding this jacket's insulation: Synthetic", SYNTHETIC_EXPLAINER_INTRO, SYNTHETIC_EXPLAINER_WHY
    rows = '\n'.join(f'      <tr><th>{label}</th><td>{value}</td></tr>' for label, value in p.get("insulation_fact_rows", []))
    table = f'    <table class="specs">\n{rows}\n    </table>\n' if rows else ''
    return f'''  <section class="section-block">
    <h2>{heading}</h2>
    <p>{intro}</p>
    <p>{why}</p>
{table}  </section>
'''

def down_vs_synthetic_compare_html(extra_note=None):
    """Shared short comparison table used as the intro_html for every
    Jackets room that mixes down and synthetic products (Insulation,
    Vests & Layers, Parkas — added 2026-11-29). extra_note lets a room add
    one room-specific caveat (e.g. Parkas' waterproof-shell note) without
    duplicating the whole table three times."""
    extra_html = f'<p>{extra_note}</p>\n      ' if extra_note else ''
    return f'''
    <div class="section-block" style="border-top:none; padding-top:0; padding-bottom:0;">
      <h2 style="margin-top:0;">Down vs. Synthetic — which is right for you?</h2>
      <p>This room mixes two different kinds of insulation. In short: down packs smaller and warms more per gram,
      synthetic keeps working when it's wet and is easier to live with day to day. Each product's own page goes
      into why, in full — this is just the quick version for comparing before you pick one.</p>
      {extra_html}<table class="compare">
        <thead>
          <tr><th class="row-label">&nbsp;</th><th>Down</th><th>Synthetic (Mimic)</th></tr>
        </thead>
        <tbody>
          <tr><th class="row-label">Warmth-to-weight</th><td>Best in class — warmest for the lightest weight</td><td>Good, but heavier for the same warmth</td></tr>
          <tr><th class="row-label">When it's wet</th><td>Loses loft and warmth unless hydrophobic-treated (Haglöfs H DOWN is)</td><td>Keeps insulating even when damp</td></tr>
          <tr><th class="row-label">Packability</th><td>Compresses down to a fraction of its size</td><td>Bulkier to pack down</td></tr>
          <tr><th class="row-label">Care</th><td>Needs specialist down-wash care</td><td>Machine washable at home</td></tr>
          <tr><th class="row-label">Durability over time</th><td>Can lose loft ("down shift") with heavy long-term use</td><td>Keeps its shape even after many washes/compressions</td></tr>
          <tr><th class="row-label">Best for</th><td>Minimizing weight &amp; bulk — alpine, travel, everyday cold</td><td>Frequent wear, wet climates, easy care</td></tr>
        </tbody>
      </table>
    </div>
'''

DOWN_VS_SYNTHETIC_INTRO_HTML = down_vs_synthetic_compare_html()

# ---------------------------------------------------------------
# Jackets top-level split (added 2026-11-30, flattened 2026-12-04):
# 建部さん asked for a split between the Jackets category tile and its
# rooms — "Insulation" and "Shell". An intermediate 3-tile hub (Insulation /
# Vests & Layers / Casual) was tried first, but that fragmented the
# "quick compare" table across 3 separate pages, which broke the idea of
# one shelf QR code per section. Fixed by flattening: Insulation is now
# ONE room, exactly like Shell — all 22 products (down/synthetic jackets,
# vests, layers and casual pieces) with photos and a single quick-compare
# table on one page. No more intermediate hub; Jackets → Insulation /
# Shell is 2 tiles, each leading straight to one flat room.
# ---------------------------------------------------------------
INSULATION_ROOM_EXTRA_NOTE = (
    "This room also includes the Fram Mimic Jacket, a snap-button synthetic liner meant to be worn under a shell "
    "rather than alone, and the Salix Proof Mimic Parka, whose PROOF 2L shell is fully waterproof rather than "
    "just DWR-treated — see each product's own page for how they differ from the rest of the room."
)
INSULATION_ROOM_INTRO_HTML = down_vs_synthetic_compare_html(INSULATION_ROOM_EXTRA_NOTE)

def jackets_all_insulation_products(gender=None):
    return (
        jackets_subcategory_products("insulated", gender)
        + jackets_subcategory_products("vest-layer", gender)
        + jackets_subcategory_products("parka", gender)
    )

ALL_JACKET_ROOM_SUBCATEGORIES = [
    {"slug": "jackets-insulation", "heading": "Insulation",
     "blurb": "Down and synthetic-insulated jackets, vests, layers and casual pieces for warmth off the hill — plus one fully waterproof parka for wet days.",
     "page_label": "Jackets · Insulation", "compare_category": "jackets",
     "subcategory_values": {"insulated", "vest-layer", "parka"},
     "products_fn": jackets_all_insulation_products,
     "intro_html": INSULATION_ROOM_INTRO_HTML},
    {"slug": "jackets-shell", "heading": "Shell",
     "blurb": "Waterproof and windproof hardshells, from packable everyday rain shells to a top-tier mountaineering GORE-TEX PRO jacket.",
     "page_label": "Jackets · Shell", "compare_category": "jackets",
     "subcategory_values": {"shell"},
     "products_fn": lambda gender=None: jackets_subcategory_products("shell", gender),
     "intro_html": ""},
]

JACKETS_TOP_LEVEL = [
    {"slug": "jackets-insulation", "heading": "Insulation",
     "blurb": "Down and synthetic-insulated jackets, vests, layers and casual pieces for warmth off the hill.",
     "products_fn": jackets_all_insulation_products},
    {"slug": "jackets-shell", "heading": "Shell",
     "blurb": "Waterproof and windproof hardshells for wet, windy days on and off the mountain.",
     "products_fn": lambda gender=None: jackets_subcategory_products("shell", gender)},
]

def build_jackets_hub_page(cat):
    # Top-level hub: 2 tiles, Insulation / Shell — each a flat room, no
    # further nesting.
    build_hub_page(
        cat, JACKETS_TOP_LEVEL,
        f"{cat['label']} available at Haglöfs Shibuya — specs, features and sizing for international customers.",
    )

def build_jacket_room_subpage(sub):
    build_subpage(sub, hub_back_href="jackets.html", hub_back_label="Jackets")

# ---------------------------------------------------------------
# index.html category-grid block
# ---------------------------------------------------------------
def category_tile_html(cat):
    count = ski_tile_count() if cat["slug"] == "ski" else len(products_in(cat["slug"], exclude_ski=True))
    if count == 0:
        return f'''      <div class="category-tile category-tile-soon">
        <div class="category-tile-label">{cat['label']}</div>
        <div class="category-tile-count">Coming soon</div>
        <p class="category-tile-blurb">{cat['blurb']}</p>
      </div>'''
    style_word = "style" if count == 1 else "styles"
    return f'''      <a class="category-tile" href="category/{cat['slug']}.html">
        <div class="category-tile-label">{cat['label']}</div>
        <div class="category-tile-count">{count} {style_word}</div>
        <p class="category-tile-blurb">{cat['blurb']}</p>
      </a>'''

def update_index_category_grid():
    """Replace the content between the CATEGORY_GRID markers in index.html
    with freshly generated category tiles. Everything else in index.html
    (intro, tax-free notice, payment methods, footer) is left untouched."""
    with open(INDEX_PATH, encoding="utf-8") as f:
        html = f.read()
    new_block = '\n'.join(category_tile_html(c) for c in CATEGORIES)
    pattern = re.compile(
        r"(<!-- CATEGORY_GRID:START -->\n)(.*?)(\n *<!-- CATEGORY_GRID:END -->)",
        re.DOTALL,
    )
    if not pattern.search(html):
        raise RuntimeError(
            "CATEGORY_GRID:START / CATEGORY_GRID:END markers not found in index.html — "
            "can't auto-update the category grid. Check index.html wasn't edited to remove them."
        )
    html = pattern.sub(lambda m: m.group(1) + new_block + m.group(3), html)
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"updated {INDEX_PATH} ({len(CATEGORIES)} category tiles)")


if not os.path.isdir(CATEGORY_DIR):
    os.makedirs(CATEGORY_DIR)

for product in PRODUCTS:
    build_product_page(product)

for category in CATEGORIES:
    if category["slug"] == "ski":
        build_ski_hub_page(category)
        for sub in SKI_SUBCATEGORIES:
            build_ski_subpage(sub)
    elif category["slug"] == "jackets":
        build_jackets_hub_page(category)
        for sub in ALL_JACKET_ROOM_SUBCATEGORIES:
            build_jacket_room_subpage(sub)
    else:
        build_category_page(category)

update_index_category_grid()

print("done")
