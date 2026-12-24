# -*- coding: utf-8 -*-
"""Traditional Chinese translations for the 20 unique radar/fit-chart axis
labels used across AXIS_SETS and NONSKI_AXIS_OVERRIDES in build_products.py.
These are rendered as literal <text> elements baked directly into each
radar-{slug}.svg file (not part of the HTML substitution pipeline at all),
so they're handled separately by tools/localize_radar_svgs.py, which
regenerates a locale-specific SVG per product using these translated labels.
Simplified Chinese is derived via OpenCC (see i18n_tw2cn.tw_to_cn).
"""

AXIS_LABEL_ZH_TW = {
    "Resort": "雪場",
    "Powder": "粉雪",
    "Off-piste": "非壓雪道",
    "Touring": "登山滑雪",
    "Cold": "耐寒",
    "Warmth": "保暖性",
    "Breathability": "透氣性",
    "Moisture-wicking": "排汗性",
    "Stretch": "彈性",
    "Odor control": "抗異味",
    "Packability": "可收納性",
    "Durability": "耐用性",
    "Versatility": "多功能性",
    "Capacity": "容量",
    "Load comfort": "背負舒適度",
    "Weight": "重量",
    "Organization": "收納規劃",
    "Wind resistance": "防風性",
    "Waterproofing": "防水性",
    "Mobility": "活動性",
}
