# -*- coding: utf-8 -*-
"""Shared (non-product-specific) UI string translations for zh-tw (Traditional,
Taiwan-register) and zh-cn (Simplified, derived programmatically from zh-tw via
OpenCC's tw2sp — character-set + common regional-vocabulary conversion), used
by tools/localize_build.py when generating the zh-tw/ and zh-cn/ site trees.

Only zh-tw is hand-written here; CHROME_ZH_CN is built at import time by
running every zh-tw value through OpenCC. English strings live only in
build_products.py's templates/data themselves (locale="en" never consults
this file).
"""
import opencc

_tw2sp = opencc.OpenCC("tw2sp")  # Taiwan Traditional (w/ phrases) -> Simplified (w/ phrases)

def _conv(value):
    if isinstance(value, str):
        return _tw2sp.convert(value)
    if isinstance(value, list):
        return [_conv(v) for v in value]
    if isinstance(value, dict):
        return {k: _conv(v) for k, v in value.items()}
    return value

CHROME_ZH_TW = {
    "shop_guide": "購物指南",
    "all_items": "所有商品",
    "mens": "男款",
    "womens": "女款",
    "coming_soon": "即將上市",
    "style_count": "{count} 款",
    "about_this_item": "商品介紹",
    "key_features_heading": "主要特色",
    "materials_specs_heading": "材質與規格",
    "size_chart_cm_heading": "尺寸表（公分）",
    "size_chart_heading": "尺寸表",
    "swipe_hint": "左滑查看所有欄位 &rarr;",
    "colors_sizes_heading": "本商品的顏色與尺寸",
    "colors_label": "顏色",
    "sizes_label": "尺寸",
    "stock_note": "以上為{size_note_range}的尺寸。依款式不同，部分商品與顏色可能另有其他尺寸，確切庫存請洽詢店內工作人員。",
    "best_for_prefix": "適合情境：",
    "currency_note": "使用其他幣別付款？匯率依國家而異，且每日變動 — 可上網搜尋「JPY to [您的幣別]」查詢當日匯率。",
    "fit_chart_caption": "特色雷達圖",
    "ask_staff_bar": "不知道怎麼選？歡迎隨時詢問店內工作人員。",
    "footer_helpline": "歡迎隨時詢問店內工作人員，尺寸、顏色等問題我們都樂意協助。",
    "product_staff_note": "不確定哪一款適合您的行程？歡迎將此頁面出示給 Haglöfs Shibuya 的工作人員，我們樂意協助。",
    "tax_free_strong": "免稅購物：",
    "tax_free_body": "日本的退稅制度已於2026年11月變更 — 現在您在店內需先支付含稅價格，離境時再申請消費稅退稅。請於機場退稅櫃台出示護照與收據（須於購買後90天內辦理）。詳情請洽店內工作人員。",
    "quick_compare_heading": "快速比較",
    "compare_caption": "規格一覽 &mdash; 點選名稱查看完整頁面",
    "compare_footnote": "以上數值為男款 L 號／女款 M 號，另有標註者除外。價格與規格僅供參考，確切金額與庫存請洽店內工作人員。",
    "view_full_details": "查看完整詳情 &rarr;",
    "compare_headers": {
        "jackets": ["外套", "外層／保暖層", "防水度", "透氣度（RET）", "重量（L）", "適合情境"],
        "pants": ["褲款／吊帶褲", "外層／保暖層", "防水度", "透氣度（RET）", "重量（L）", "適合情境"],
    },
    # exact dynamic strings enumerated from the English build (back-links,
    # "Compare with other X" headings) — see tools/localize_build.py for how
    # these are looked up.
    "back_labels": {
        "All categories": "所有分類",
        "Insulation": "保暖層",
        "Jackets": "外套",
        "Shell": "外層",
        "Ski": "滑雪",
        "Ski jackets": "滑雪外套",
        "Ski pants": "滑雪褲",
        "All jackets": "所有外套",
        "All pants": "所有褲款",
        "All base layers": "所有排汗層",
        "All mid layers": "所有保暖中層",
        "All backpacks & bags": "所有背包與包款",
    },
    "compare_related_heading": {
        "Compare with other jackets in this category": "與本分類中其他外套比較",
        "Compare with other pants in this category": "與本分類中其他褲款比較",
    },
    # Category / sub-page <h1> + tile labels (mirrors CATEGORIES / SKI_SUBCATEGORIES
    # / *_TOP_LEVEL "label"/"heading"/"page_label" values 1:1 by exact English string).
    "category_labels": {
        "Ski": "滑雪",
        "Jackets": "外套",
        "Pants": "褲款",
        "Base Layers": "排汗層",
        "Mid Layers": "保暖中層",
        "Backpacks & Bags": "背包與包款",
        "Ski Jackets": "滑雪外套",
        "Ski Pants": "滑雪褲",
        "Jackets · Insulation": "外套 · 保暖層",
        "Jackets · Shell": "外套 · 外層",
    },
    "category_blurbs": {
        "Haglöfs' strongest category — ski jackets and pants for resort, backcountry and touring, all in one place.":
            "Haglöfs 最齊全的分類 — 滑雪外套與褲款，涵蓋雪場、後山與長途滑雪行程，一次齊備。",
        "Shell & insulated jackets for resort, backcountry and touring.":
            "外層與保暖外套，適合雪場、後山與長途滑雪行程。",
        "Ski and outdoor pants.": "滑雪與戶外褲款。",
        "Next-to-skin thermal layers.": "貼身保暖排汗層。",
        "Fleece and insulated layers for extra warmth.": "刷毛與保暖中層，提供額外保暖。",
        "Day packs and touring packs.": "日用背包與長途行程背包。",
        "Ski jackets for resort, backcountry and touring.": "滑雪外套，適合雪場、後山與長途滑雪行程。",
        "Ski pants for resort, backcountry and touring.": "滑雪褲，適合雪場、後山與長途滑雪行程。",
        "Down and synthetic-insulated jackets, vests, layers and casual pieces for warmth off the hill.":
            "羽絨與人造纖維保暖外套、背心與休閒單品，適合雪場以外的日常保暖。",
        "Waterproof and windproof hardshells for wet, windy days on and off the mountain.":
            "防水防風外層外套，適合濕冷多風的日子，不論在雪場內外。",
    },
    # index.html hand-maintained sections
    "index_title": "購物指南 — Haglöfs Shibuya",
    "index_meta_desc": "Haglöfs Shibuya 門市商品指南，提供給海外顧客使用。",
    "index_eyebrow": "秋冬系列",
    "index_h1": "找到適合您的裝備",
    "index_intro": "掃描店內商品旁的 QR Code 即可開啟商品頁面，查看規格、特色與尺寸資訊。依分類瀏覽，或隨時向店內工作人員洽詢。",
    "shop_by_category_heading": "依分類選購",
    "shop_by_category_note": "每個分類都分別顯示男款與女款。點選分類瀏覽商品，或掃描商品的 QR Code 直接開啟該頁面。",
    "payment_methods_heading": "可使用的付款方式",
    "payment_cards_label": "信用卡／金融卡",
    "payment_cards_list": "Visa, Mastercard, JCB, American Express, Diners Club, Discover, UnionPay — 支援感應式（輕觸）付款",
    "payment_qr_label": "日本 QR／行動支付",
    "payment_intl_label": "國際電子錢包",
    "payment_intl_list": "Alipay+, Alipay, AlipayHK, GCash, Touch 'n Go eWallet, TrueMoney 等",
    "empty_note": {
        "Men's items are not yet available on this guide — ask staff in store, or check back soon.":
            "本指南尚未提供男款商品資訊 — 請洽詢店內工作人員，或稍後再查看。",
        "Women's items are not yet available on this guide — ask staff in store, or check back soon.":
            "本指南尚未提供女款商品資訊 — 請洽詢店內工作人員，或稍後再查看。",
    },
}

CHROME_ZH_CN = _conv(CHROME_ZH_TW)

# A handful of terms where OpenCC's phrase table doesn't flip to the more
# natural mainland-retail wording on its own — applied as a plain string
# find/replace over every string/list/dict value above.
_CN_MANUAL_FIXES = [
    ("公分）", "厘米）"),  # "size (cm)" heading — mainland retail favors 厘米 over 公分
]

def _apply_fixes(value):
    if isinstance(value, str):
        for old, new in _CN_MANUAL_FIXES:
            value = value.replace(old, new)
        return value
    if isinstance(value, list):
        return [_apply_fixes(v) for v in value]
    if isinstance(value, dict):
        return {k: _apply_fixes(v) for k, v in value.items()}
    return value

CHROME_ZH_CN = _apply_fixes(CHROME_ZH_CN)
