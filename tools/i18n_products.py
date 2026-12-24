# -*- coding: utf-8 -*-
"""Per-product translation overrides for zh-tw / zh-cn, consumed by
tools/localize_build.py as exact-substring substitutions applied to the
already-rendered English product page HTML.

Schema per product slug:
    PRODUCT_I18N[slug] = {
        "zh-tw": {"subs": [(english_substring, zh_tw_substring), ...]},
        "zh-cn": {"subs": [(english_substring, zh_cn_substring), ...]},
    }

zh-cn entries are derived from zh-tw via OpenCC — only zh-tw text is
hand-written, in tools/i18n_products_data.py (split out to keep this file's
schema/helpers readable).
"""
from i18n_products_data import PRODUCT_I18N
