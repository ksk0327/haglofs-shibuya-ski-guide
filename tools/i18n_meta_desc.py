# -*- coding: utf-8 -*-
"""Traditional Chinese translations for the <meta name="description"> text on
product pages. This text is not visible on the page (SEO/share-preview only),
so the product model name is kept in English as usual, but the descriptive
words around it are translated. Simplified Chinese is auto-derived via OpenCC.

Applied via apply_meta_desc_substitution() in localize_build.py, which
extracts the <meta name="description" content="..."> value, runs these
substitutions on that extracted string only (never against the rest of the
page), and writes it back -- so this never touches visible body text even
where a phrase below happens to also appear there.
"""

# Ordered list (longest/most-specific first) for the "ski {jacket/pant/bib}"
# family used in meta_desc for the 20 ski jacket/pant/bib pages.
SKI_GARMENT_DESCRIPTORS_ZH_TW = [
    ("freeride ski jacket", "自由滑雪外套"),
    ("freeride ski pant", "自由滑雪褲款"),
    ("freeride ski bib", "自由滑雪吊帶褲"),
    ("all-mountain ski jacket", "全能滑雪外套"),
    ("all-mountain ski pant", "全能滑雪褲款"),
    ("ski touring jacket", "登山滑雪外套"),
    ("ski touring pant", "登山滑雪褲款"),
    ("ski jacket", "滑雪外套"),
    ("ski pant", "滑雪褲款"),
]

# The descriptive clause between " — " and ", specs and sizing..." on the
# non-ski (down/synthetic/shell) product pages.
META_DESC_CLAUSE_ZH_TW = {
    "2-layer GORE-TEX hardshell with a ski-pass pocket": "二層 GORE-TEX 硬殼外套，附滑雪證口袋",
    "3-layer GORE-TEX PRO mountaineering shell": "三層 GORE-TEX PRO 登山硬殼外套",
    "expedition-grade 800 fill-power down jacket": "遠征等級 800 蓬鬆度羽絨外套",
    "full-length down parka with Mimic Silver panels at the hood and shoulders": "全長羽絨大衣，連帽與肩部採用 Mimic Silver 保暖片",
    "hooded synthetic-insulated jacket": "連帽合成保暖外套",
    "hooded version of the 700 fill-power ROC Flash Down Jacket": "700 蓬鬆度 ROC Flash Down Jacket 的連帽版本",
    "hooded version of the 700 fill-power ROC Flash Down Jacket Women": "700 蓬鬆度 ROC Flash Down Jacket Women 的連帽版本",
    "lightweight 3-layer GORE-TEX hardshell": "輕量三層 GORE-TEX 硬殼外套",
    "lightweight PERTEX Shield Revolve waterproof shell": "輕量 PERTEX Shield Revolve 防水外層",
    "oversized, relaxed-fit down jacket": "寬鬆版型羽絨外套",
    "packable 700 fill-power down jacket": "可收納 700 蓬鬆度羽絨外套",
    "packable 700 fill-power down jacket with hood": "可收納 700 蓬鬆度連帽羽絨外套",
    "relaxed, everyday waterproof rain shell": "寬鬆版型日常防水雨衣",
    "sleeveless 700 fill-power down vest": "無袖 700 蓬鬆度羽絨背心",
    "snap-button synthetic liner jacket": "按扣式合成保暖內裡外套",
    "stand-collar synthetic-insulated jacket": "立領合成保暖外套",
    "stand-collar synthetic-insulated vest": "立領合成保暖背心",
    "top-tier 800 fill-power H DOWN Platinum hooded jacket": "頂規 800 蓬鬆度 H DOWN Platinum 連帽羽絨外套",
    "waterproof PROOF 2L shell parka with zoned synthetic insulation": "防水 PROOF 2L 外層大衣，內附分區合成保暖棉",
}

META_DESC_SUFFIX_ZH_TW = {
    "specs, features and size chart for international customers.": "規格、特色與尺寸表，專為國際顧客提供。",
    "specs and sizing for international customers.": "規格與尺寸資訊，專為國際顧客提供。",
}
