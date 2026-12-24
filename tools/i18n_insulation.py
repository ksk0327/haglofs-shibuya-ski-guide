# -*- coding: utf-8 -*-
"""Traditional Chinese translations for the Down vs. Synthetic insulation
education content (build_products.py's insulation_section_html() on 22
product pages, and down_vs_synthetic_compare_html()'s shared comparison
table on the Jackets > Insulation category page). This content was added to
build_products.py after the first localization pass and was missed in the
first translation sweep -- caught during visual verification. Simplified
Chinese is auto-derived via OpenCC.
"""

INSULATION_HEADING_ZH_TW = {
    "Understanding this jacket's insulation: Down": "了解本外套的保暖材質：羽絨",
    "Understanding this jacket's insulation: Synthetic": "了解本外套的保暖材質：合成纖維",
}

INSULATION_EXPLAINER_ZH_TW = {
    "Down is prized for the best warmth-to-weight ratio of any insulation: natural down clusters trap a deep "
    "layer of still air, which your body heat then warms, so you get serious warmth without serious weight. "
    "It's also noticeably more comfortable to wear — down moves and drapes with your body rather than feeling "
    "stiff — and it compresses down to a fraction of its size, so it's easy to pack away once you don't need it.":
        "羽絨因其無與倫比的保暖重量比而備受青睞：天然羽絨簇能鎖住厚實的靜止空氣層，再由體溫加溫，讓您以極輕的"
        "重量獲得極佳的保暖效果。穿著體驗也更為舒適 — 羽絨能隨身體自然擺動、垂墜，不會感覺僵硬 — 並且可壓縮至"
        "極小體積，不需要時也方便收納。",

    "Down's one weakness is water. Each down cluster only insulates by trapping air, and when it gets wet the "
    "clusters stick together and collapse, so they can no longer trap that air — the jacket loses its loft and "
    "most of its warmth, and picks up weight and loses breathability in the process. Haglöfs treats every single "
    "filament of its H DOWN with a water-based, PFC-free hydrophobic coating to delay that collapse, so the down "
    "keeps its loft — and its warmth — far longer in damp or snowy conditions than untreated down would.":
        "羽絨唯一的弱點是水氣。每個羽絨簇僅靠鎖住空氣來保暖，一旦淋濕，羽絨簇便會黏結塌陷，無法再鎖住空氣 — "
        "外套因此失去蓬鬆度與大部分保暖力，同時變重且透氣度下降。Haglöfs 為其 H DOWN 的每一根羽絨纖維都進行"
        "水性、不含 PFC 的疏水塗層處理，延緩這種塌陷現象，讓羽絨在潮濕或下雪的環境中，能比未經處理的羽絨維持"
        "蓬鬆度與保暖力更久。",

    "Synthetic insulation trades a little of down's warmth-to-weight advantage for three practical wins: it keeps "
    "insulating even when it's wet, it's machine washable at home rather than needing specialist down-cleaning, "
    "and it holds its shape through years of washing and compression — none of the \"down shift\" where loose "
    "fill migrates and clumps after repeated use.":
        "合成保暖材質犧牲了羽絨的部分保暖重量優勢，換來三項實用好處：即使淋濕仍能持續保暖、可直接居家機洗而不"
        "需羽絨專業送洗，並且經年累月的洗滌與壓縮後仍能維持原本形狀 — 不會發生羽絨常見的「位移結塊」問題，"
        "即填充物因反覆使用而移動並結塊。",

    "The reason comes down to structure. Down only insulates by trapping air between its clusters, and those "
    "clusters collapse when wet; synthetic fibers are solid and hold their shape — or, like Haglöfs' Mimic Silver, "
    "are compressed into a stable sheet rather than loose fill — so they keep trapping air and warming you even "
    "when damp, instead of matting down the way wet down does. That same solid structure is also what lets you "
    "machine-wash it without the insulation shifting or losing loft.":
        "原因在於結構不同。羽絨僅靠羽絨簇之間鎖住的空氣來保暖，淋濕後羽絨簇便會塌陷；合成纖維則是實心結構，"
        "能維持原本形狀 — 或如 Haglöfs 的 Mimic Silver，是壓製成穩定棉片而非鬆散填充物 — 因此即使受潮也能"
        "持續鎖住空氣並保暖，不會像濕羽絨那樣結塊。正因為這種實心結構，才能直接機洗而不會造成填充物位移或"
        "塌陷。",
}

INSULATION_FACT_LABELS_ZH_TW = {
    "Sourcing": "來源",
    "Insulation grade": "保暖材質等級",
    "Water resistance": "防潮性",
    "Construction": "構造",
    "Care": "保養方式",
    "Fill power": "蓬鬆度",
    "Fill weight": "填充克重",
    "Certification": "認證",
    "Fit": "版型",
    "Shell": "外層",
    "Waterproofing": "防水性",
    "Water resistance (insulation)": "防潮性（保暖層）",
}

INSULATION_FACT_VALUES_ZH_TW = {
    "Responsible Down Standard (RDS) certified — traceable, no live-plucking or force-feeding":
        "RDS 責任羽絨標準認證 — 來源可追溯，不活拔、不強迫灌食",
    "Hydrophobic-treated — rated to withstand roughly 5,000 minutes of continuous wet exposure in industry shake testing":
        "經疏水處理 — 依業界搖晃測試標準，可承受約 5,000 分鐘的持續潮濕環境",
    "Synthetic sheet insulation (not loose fill) — keeps its shape through washing and packing":
        "合成棉片保暖層（非鬆散填充）— 洗滌與收納後仍能維持原本形狀",
    "Naturally hydrophobic synthetic fibers — keeps insulating even if it gets damp, unlike untreated down":
        "天然疏水合成纖維 — 即使受潮仍能持續保暖，不同於未經處理的羽絨",
    "Machine washable at home (check the garment care label)": "可居家機洗（請參閱衣物洗滌標籤）",
    "800 fill power (90/10 down/feather)": "800 蓬鬆度（90/10 羽絨／羽毛比例）",
    "700 fill power (85/15 down/feather)": "700 蓬鬆度（85/15 羽絨／羽毛比例）",
    "Natural down + Mimic Silver (hood & shoulders)": "天然羽絨＋Mimic Silver（連帽與肩部）",
    "Haglöfs' top hydrophobic treatment, developed with Nikwax — rated to withstand roughly 10,000 minutes (about "
    "a week) of continuous wet exposure in industry shake testing, roughly double the H DOWN Gold used elsewhere "
    "in this room":
        "Haglöfs 與 Nikwax 共同開發的頂級疏水處理 — 依業界搖晃測試標準，可承受約 10,000 分鐘（約一週）的持續"
        "潮濕環境，約為本系列其他款式所用 H DOWN Gold 的兩倍",
    "700 fill power (CUIN)": "700 蓬鬆度（CUIN）",
    "60g/m² synthetic insulation": "60g/m² 合成保暖棉",
    "Naturally hydrophobic synthetic fibers — keeps insulating even if it gets damp":
        "天然疏水合成纖維 — 即使受潮仍能持續保暖",
    "Snap-button front closure, not a zip — designed as a simple mid-layer worn under a shell rather than as a "
    "standalone outer jacket":
        "按扣式前襟，非拉鍊設計 — 作為疊穿於外層之下的簡約中層衣，而非單穿的外套",
    "ExpeDRY hydrophobic treatment — developed for sustained exposure on multi-day expeditions":
        "ExpeDRY 疏水處理 — 專為多日遠征的持續暴露環境所開發",
    "bluesign-approved fabric": "bluesign® 認證環保面料",
    "600 fill power (80/20 down/feather)": "600 蓬鬆度（80/20 羽絨／羽毛比例）",
    "DWR-treated shell; Mimic Silver panels at the hood and shoulders keep insulating even where moisture is most "
    "likely to get in":
        "外層經潑水處理；連帽與肩部的 Mimic Silver 保暖片，在最容易滲入濕氣的部位仍能持續保暖",
    "Oversized, relaxed fit with raglan sleeves for easy layering": "寬鬆版型搭配蝙蝠袖設計，方便疊穿",
    "Haglöfs Mimic Silver, zoned 100–170g/m²": "Haglöfs Mimic Silver，分區採 100–170g/m²",
    "Haglöfs PROOF 2L — fully waterproof membrane, not just DWR":
        "Haglöfs PROOF 2L — 全防水透濕薄膜，而非僅止於潑水處理",
    "10,000mm hydrostatic head / 10,000g breathability rating": "耐水壓 10,000mm／透濕量 10,000g",
    "Naturally hydrophobic synthetic fibers keep insulating even if moisture reaches the fill":
        "天然疏水合成纖維，即使濕氣滲入填充層仍能持續保暖",
    "600 fill power (CUIN)": "600 蓬鬆度（CUIN）",
    "DWR-treated shell; Mimic Silver panels at the hood and shoulders keep insulating even where moisture is most "
    "likely to get in — same build as the Rosson Down Hood Women, just a longer cut":
        "外層經潑水處理；連帽與肩部的 Mimic Silver 保暖片，在最容易滲入濕氣的部位仍能持續保暖 — 構造與 Rosson "
        "Down Hood Women 相同，僅衣身加長",
    "Standard, full-coverage parka length with raglan sleeves — longer than the Rosson Down Hood Women above":
        "標準全罩式大衣長度，搭配蝙蝠袖設計 — 比上方的 Rosson Down Hood Women 更長",
}

# Brand/material proper nouns in this section that stay in Latin script,
# same convention as elsewhere (so they are NOT in INSULATION_FACT_VALUES_ZH_TW
# above and simply pass through unchanged): "Haglöfs Mimic Silver",
# "Haglöfs H DOWN Gold", "Haglöfs H DOWN Platinum", "Haglöfs ExpeDRY down".

# down_vs_synthetic_compare_html()'s shared table -- appears once, on the
# Jackets > Insulation category page.
INSULATION_COMPARE_HEADING_ZH_TW = "羽絨 vs. 合成纖維 — 哪一款適合您？"
INSULATION_COMPARE_INTRO_ZH_TW = (
    "本分類混合展示兩種不同的保暖材質。簡單來說：羽絨收納體積更小、每公克保暖力更高，合成纖維則在潮濕環境中"
    "仍能持續發揮效果，日常保養也更簡便。詳細原理請參考各商品頁面 — 這裡僅提供快速比較，方便您選購前參考。"
)
INSULATION_COMPARE_TABLE_ZH_TW = {
    "Down": "羽絨",
    "Synthetic (Mimic)": "合成纖維（Mimic）",
    "Warmth-to-weight": "保暖重量比",
    "Best in class — warmest for the lightest weight": "同級最佳 — 以最輕的重量達到最佳保暖效果",
    "Good, but heavier for the same warmth": "表現良好，但同等保暖度下較重",
    "When it's wet": "淋濕時",
    "Loses loft and warmth unless hydrophobic-treated (Haglöfs H DOWN is)":
        "若未經疏水處理會失去蓬鬆度與保暖力（Haglöfs H DOWN 已處理）",
    "Keeps insulating even when damp": "即使受潮仍能持續保暖",
    "Packability": "收納性",
    "Compresses down to a fraction of its size": "可壓縮至極小體積",
    "Bulkier to pack down": "收納體積較大",
    "Care": "保養方式",
    "Needs specialist down-wash care": "需要羽絨專業送洗",
    "Machine washable at home": "可直接居家機洗",
    "Durability over time": "長期耐用度",
    "Can lose loft (\"down shift\") with heavy long-term use": "長期大量使用可能發生「位移結塊」，降低蓬鬆度",
    "Keeps its shape even after many washes/compressions": "即使多次洗滌／壓縮仍能維持形狀",
    "Best for": "適合族群",
    "Minimizing weight &amp; bulk — alpine, travel, everyday cold": "追求輕量與小體積 — 高山活動、旅行、日常禦寒",
    "Frequent wear, wet climates, easy care": "經常穿著、潮濕氣候、重視保養便利性",
}
INSULATION_ROOM_EXTRA_NOTE_ZH_TW = (
    "本分類也包含 Fram Mimic Jacket（按扣式合成保暖內裡外套，建議疊穿於外層之下而非單穿）與 Salix Proof Mimic "
    "Parka（其 PROOF 2L 外層為全防水，而非僅止於潑水處理）— 詳細差異請參考各商品頁面。"
)
