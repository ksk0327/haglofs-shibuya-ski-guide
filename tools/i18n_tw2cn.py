# -*- coding: utf-8 -*-
"""Tiny shared helper: Traditional (Taiwan-register) -> Simplified conversion,
used by both i18n_chrome.py and i18n_products_data.py. Split into its own
module purely to avoid a circular import between those two."""
import opencc

_tw2sp = opencc.OpenCC("tw2sp")

def tw_to_cn(text):
    return _tw2sp.convert(text)

def build_subs(tw_pairs):
    """tw_pairs: list of (english_substring, zh_tw_substring). Returns the
    {"zh-tw": {...}, "zh-cn": {...}} entry for one product, auto-deriving the
    zh-cn substring from each zh-tw substring."""
    return {
        "zh-tw": {"subs": tw_pairs},
        "zh-cn": {"subs": [(en, tw_to_cn(zh)) for en, zh in tw_pairs]},
    }
