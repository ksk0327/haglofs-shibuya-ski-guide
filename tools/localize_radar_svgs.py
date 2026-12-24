# -*- coding: utf-8 -*-
"""Generates locale-specific fit-chart radar SVGs (assets/img/radar-{slug}-zh-tw.svg,
assets/img/radar-{slug}-zh-cn.svg) for every product, with translated axis
labels (e.g. "Warmth" -> "保暖性").

The radar chart is rendered as literal <text> elements baked directly into
an SVG file by build_products.py's radar_svg() -- a completely separate
mechanism from the HTML substitution pipeline localize_build.py uses for
everything else, so it needs its own small generator. Run this AFTER
build_products.py (needs p["radar_scores"] from the live PRODUCTS data) and
BEFORE (or after -- order doesn't matter, they touch different files)
localize_build.py, since localize_build.py's localize_radar_svg_refs()
repoints <img src="...radar-{slug}.svg"> to the locale-specific filename it
expects this script to have already written.

Run with: python3 tools/localize_radar_svgs.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import build_products as bp
from i18n_radar_axes import AXIS_LABEL_ZH_TW
from i18n_tw2cn import tw_to_cn

AXIS_LABEL_BY_LOCALE = {
    "zh-tw": AXIS_LABEL_ZH_TW,
    "zh-cn": {k: tw_to_cn(v) for k, v in AXIS_LABEL_ZH_TW.items()},
}

IMG_DIR = bp.IMG_DIR

def axes_for_product(p):
    """Exact same axis-selection logic as build_product_page() in
    build_products.py -- kept in sync by reading from the same AXIS_SETS /
    NONSKI_AXIS_OVERRIDES dicts rather than re-deriving it independently."""
    if "Ski" not in (p.get("activity_tags") or []) and (p["category"], p.get("subcategory")) in bp.NONSKI_AXIS_OVERRIDES:
        return bp.NONSKI_AXIS_OVERRIDES[(p["category"], p.get("subcategory"))]
    return bp.AXIS_SETS[p["category"]]

def main():
    count = 0
    for p in bp.PRODUCTS:
        slug = p["slug"]
        axes_en = axes_for_product(p)
        values = p["radar_scores"]
        for locale, table in AXIS_LABEL_BY_LOCALE.items():
            axes_zh = [table[a] for a in axes_en]
            svg = bp.radar_svg(slug, values, axes_zh)
            out_path = os.path.join(IMG_DIR, f"radar-{slug}-{locale}.svg")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(svg)
            count += 1
    print(f"wrote {count} localized radar SVGs for {len(bp.PRODUCTS)} products")

if __name__ == "__main__":
    main()
