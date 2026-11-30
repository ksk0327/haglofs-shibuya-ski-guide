# Haglöfs Shibuya — Shop Guide (QR product pages)

Static, no-build, no-JavaScript website. English-language product pages for Haglöfs
items carried at the Shibuya store, meant to be opened by scanning a QR code placed
next to each item in store, mainly for inbound (non-Japanese-speaking) customers.

This README is written so it can be handed directly to a local Claude Code session for
deployment. If you are Claude Code reading this: follow "Deploy to GitHub Pages" below,
asking the user to confirm anything that needs their GitHub account.

## Multi-category architecture (added 2026-11-12)

The site started as a single "ski jacket series" guide (5 jackets, one flat list on
`index.html`). It's now a general shop guide that can grow to cover every product type
the store carries, organized as:

- **Top level — `index.html`:** a tile grid, one tile per **category** (product type):
  Jackets, Pants, Base Layers, Mid Layers, Backpacks & Bags. A category with no products
  yet shows as a greyed-out "Coming soon" tile, so the intended final shape of the site
  is visible immediately — it activates on its own once products are added to it.
- **Category pages — `category/<slug>.html`:** one page per category, e.g.
  `category/jackets.html`. Each has a **Men's / Women's tab switch** (pure CSS, no
  JavaScript — two radio buttons styled as pills) showing that gender's products as a
  card + fit-chart list, plus a quick-compare table where defined. A gender with no
  products yet shows a plain "not yet available" message instead of an empty list.
- **Product pages — `products/<slug>.html`:** unchanged in spirit — this is still what
  a QR code points to directly. Each links back up to its own category page (not
  straight to the top-level index), and its "Compare with other ___" section only
  lists products from the *same category* (not the whole site).

Activity use-cases (e.g. "Ski") are **tags** on a product, shown as a small pill, not a
separate category — so a ski jacket lives in exactly one place (`Jackets`), never
duplicated under both "Jackets" and "Ski".

## What's in this folder

```
ski-series/
├── index.html                     ← category tile grid + site-wide info (intro, tax-free, payment)
├── category/
│   ├── jackets.html                   ← populated (5 products)
│   ├── pants.html                      ← "coming soon" until products are added
│   ├── base-layers.html                ← "
│   ├── mid-layers.html                 ← "
│   └── backpacks.html                  ← "
├── products/
│   ├── vassi-gtx-pro-ii.html
│   ├── vassi-gtx-ii.html
│   ├── alper-proof.html
│   ├── latnja-gtx-insulated.html
│   └── nallo-touring-gtx.html
├── assets/
│   ├── style.css                  ← single shared stylesheet, no framework
│   └── img/                       ← EMPTY — see "Adding real photos" below
├── tools/
│   └── build_products.py          ← single source of truth — see below
└── README.md                      ← this file
```

No JavaScript is used anywhere (including the Men's/Women's tabs — pure CSS). No build
step, no npm, no dependencies — these are plain HTML files that can be opened directly
in a browser or served by any static host.

## One script drives (almost) everything — `tools/build_products.py`

Running:

```
python3 tools/build_products.py
```

regenerates everything below from one `PRODUCTS` list (one dict per product — see the
top of the script), so adding or changing a product is editing **one place**:

1. Every file in `products/` (full product detail pages).
2. Every product's fit-chart SVG at `assets/img/radar-<slug>.svg`. The 5 axis labels
   depend on the product's `category` — see `AXIS_SETS` near the top of the script
   (Jackets use Resort/Powder/Off-piste/Touring/Cold; Pants, Base Layers, Mid Layers
   and Backpacks each have their own first-draft axis set, easy to rename once real
   products of that type are being added).
3. Every file in `category/` (one per entry in `CATEGORIES`) — the Men's/Women's tab
   list and quick-compare table for that category, built from whichever `PRODUCTS`
   entries have that `category`.
4. Just the category-tile grid inside `index.html` — the block between the
   `<!-- CATEGORY_GRID:START -->` / `<!-- CATEGORY_GRID:END -->` HTML comments.
   Everything else in `index.html` (intro text, tax-free notice, payment methods) is
   still hand-maintained and untouched by the script.

To add a new product: copy one of the `dict(...)` entries in the `PRODUCTS` list near
the middle of `tools/build_products.py`, change its values (including `category`,
`subcategory`, `gender`, `activity_tags`), then re-run the script above. Its product
page, fit chart, and card on its category page all appear automatically — no other
file needs hand-editing. Don't hand-edit the generated blocks inside `category/*.html`
or the `CATEGORY_GRID:START`/`END` markers in `index.html` directly — they'll be
overwritten the next time the script runs.

(This replaced an earlier setup where the fit charts were a one-off script and
`index.html`'s card content was typed by hand in two different places — worth knowing
if you're looking at git history and wondering why those don't exist anymore. The
single-ski-jacket-list version of `index.html` was itself replaced by the
multi-category tile grid on 2026-11-12 — see the architecture section above.)

## Important: things to double-check before going live

The product copy, specs, and prices were sourced from the UPLND online store
(https://uplnd.com) product pages, since that was the reference the content owner (建部さん)
provided. Status as of the latest update:

1. **Prices** — confirmed correct against the in-store tags (建部さん, 2026-11). ✅
2. **Alper Proof colorways** — confirmed: Northern Blue / Tarn Blue, Seaweed Green /
   Chlorophyll Green, Teak Brown, True Black. ✅
3. **Latnja GTX Insulated specs** — fully confirmed from the in-store product tag:
   waterproofness (28,000mm), membrane (GORE-TEX® ePE 2-layer), insulation (Mimic
   SILVER, 3-zone mapped), breathability (RET > 13), weight (860g, men's L), full
   size chart (S–XXL, cm), and all 4 colorways (Chlorophyll Green, Chalk Beige,
   Turn Blue, True Black). ✅ All content for this product is now confirmed.
4. **Vassi GTX Pro II colorway** — ✅ confirmed (2026-11-09) by 建部さん against the
   in-store tag: "True Black / Chlorophyll Green" is correct.
5. **bluesign® / PFAS-free DWR claims** — ✅ resolved (2026-11-08): 建部さん decided to
   drop these claims from all 5 pages rather than add them to Alper Proof, since this
   information is already on each product's physical in-store tag and doesn't need to
   be duplicated on the online guide. All "Certification" / "Water repellent finish"
   rows and related bullet points were removed across every product for consistency.
6. **Currency conversion** — ✅ resolved (2026-11-12): no fixed exchange rate is shown
   (rates change daily and a traveler could be from any country, so a hard-coded
   number would go stale or simply not cover their currency). Each product page has
   a small note under the price suggesting the customer search "JPY to [their
   currency]" themselves — needs no upkeep and works for anyone. A fully-automatic
   version (JavaScript fetching a live rate on page load) was discussed and declined
   by 建部さん: it would need the customer's phone to have a working internet
   connection in that moment, and would depend on a free external rate service
   staying available — 建部さん preferred the simpler, dependency-free text hint.
   The note no longer suggests asking staff for the rate (removed 2026-11-12, since
   staff can't know a given visitor's home currency either).
7. **Accepted payment methods** — ✅ added (2026-11-08), based on the store's
   payment-acceptance signage (PAYGATE by スマレジ): credit/debit cards, Japan
   QR/mobile payment (PayPay, d払い, 楽天ペイ, au PAY, メルペイ, WeChat Pay, UnionPay
   QR), and international e-wallets (Alipay+, Alipay, AlipayHK, GCash, Touch 'n Go
   eWallet, TrueMoney). 建部さん confirmed generic pictogram icons (not exact brand
   logos, for trademark reasons) + the text list are fine. Moved to the very bottom
   of the index page (2026-11-11) and shrunk, since it's lower-priority information
   than the product content above it. ✅ resolved (2026-11-12): one icon on the
   original sign (a yellow "Pay" mark) was never confidently identified — likely
   one of the Chinese QR-payment brands, per 建部さん — and was intentionally left
   off the list rather than guessed at. No action needed unless it's identified later.
8. **Tax-free shopping notice** — ✅ added (2026-11-08) to every product page and the
   index page, reflecting Japan's tax-free system reform that took effect
   2026-11-01: customers now pay the tax-included price in store and claim the
   refund at the airport on departure (passport + receipt, within 90 days), rather
   than getting an on-the-spot discount at checkout. Source: Japan Tourism Agency
   (観光庁) — https://www.mlit.go.jp/kankocho/tax-free/page01_000001_00021.html
9. **"Which jacket fits your trip?" charts** — ✅ added (2026-11-08) to the index
   page: a 5-axis chart (Resort / Powder / Off-piste / Touring / Cold) per jacket.
   The 1–5 scores were editorial starting points, then adjusted by 建部さん over
   several rounds to match how staff actually position each jacket — current
   scores: Vassi GTX Pro II [3,5,5,4,2], Vassi GTX II [3,4,4,3,3], Alper Proof
   [3,3,3,3,3], Latnja GTX Insulated [5,2,1,2,5], Nallo Touring GTX [3,3,4,5,1].
   Layout changed (2026-11-11) from a 2-column grid to a single vertical list —
   each jacket's own photo sits directly beside its chart, so it's unambiguous
   which chart belongs to which jacket on a phone screen. Updated again
   (2026-11-12): the separate product-listing grid at the top of the index page
   was removed, and its full card content (photo, tag, name, Japanese name,
   mini-specs) was merged directly into each row of this list, so every jacket
   now appears only once on the page — as one row with its card on the left and
   its fit chart on the right — instead of twice. The same fit chart was also
   added to each individual product page (just below the "Best for" badge),
   since previously it only existed on the index page.
10. **Price wording** — ✅ changed (2026-11-11) from "reference price — please
    confirm in store" (which read as uncertain) to "(tax included) — final total
    confirmed at checkout", a more reassuring phrasing.
11. **Color swatches** — ✅ added (2026-11-11): each colorway chip on a product page
    now shows a small color dot (or a split dot for two-tone colorways) so the
    color is visible without scrolling back up to the gallery photos. Swatch colors
    are approximate (mapped from the colorway name), not exact Pantone matches.
12. **Stock-availability note** — ✅ added (2026-11-11) under the Colors & Sizes
    section on every product page: "please ask staff to confirm what's currently
    in stock," since the site can't show real-time inventory.
13. **Sticky "Ask staff" bar** — ✅ added (2026-11-11): a small bar now stays pinned
    to the bottom of the screen on every product page (not the index page), so the
    "ask any staff member" prompt stays visible no matter how far the customer has
    scrolled down a long product page.
14. All text was rewritten in the Agent's own words from the factual specs (not copied
    verbatim from UPLND's marketing copy, nor from any other source material provided),
    to avoid any copyright concerns. Feel free to adjust tone/wording further.
15. **Japanese jacket names removed** — ✅ changed (2026-11-12): every page previously
    showed the Japanese product name under the English one (`.jp-name`). Since this
    site is for inbound, non-Japanese-speaking customers, 建部さん asked for it to be
    removed everywhere (product pages and the index-page cards). The `name_jp` data
    is still kept in `tools/build_products.py` (harmless, unused) in case it's wanted
    again later — it's just no longer rendered anywhere.
16. **Fit-chart size on product pages** — ✅ enlarged (2026-11-12): the chart was hard
    to make out at its original size next to the much larger product photo above it,
    so it's now shown much bigger (up to 340px, labeled "Fit chart"). The index page's
    charts (next to the small thumbnail) are unchanged.
17. **Index-page thumbnail size** — ✅ enlarged (2026-11-12): the small product photo in
    each "Which jacket fits your trip?" row was increased from 64px to 92px wide (card
    column widened from 54%→58% of the row, chart column 46%→42%, to make room).
18. **Index-page card layout bug** — ✅ fixed (2026-11-12): the thumbnail, tag, product
    name and mini-specs were all direct children of a 2-column CSS grid
    (`.radar-row-card`), so the grid's row-by-row auto-placement put the product name
    underneath the photo instead of next to it (visible once the thumbnail grew —
    建部さん caught this). Fixed by wrapping the tag/name/specs in their own
    `.radar-row-info` container, so the grid only has 2 real columns: photo, then
    text. This freed up room to enlarge the photo again, to 118px.
19. **"Fit chart" label on the index page** — ✅ added (2026-11-12): the small caption
    was already on each product page's chart; now the index page's charts have the
    same label (smaller size, to fit the narrower column), for consistency.
20. **Payment sign's unidentified yellow icon** — ✅ dropped (2026-11-12): per 建部さん,
    likely one of the Chinese QR-payment brands, but can't be confirmed, so it's
    intentionally left off the payment-methods list rather than guessed at.
21. **Cross-checked against the UPLND reference pages** (2026-11-12) — 建部さん asked for
    a pass comparing every product's price/specs/colorways against the live UPLND
    product pages (uplnd.com/products/<style-number>). Results:
    - Vassi GTX Pro II, Vassi GTX II, Nallo Touring GTX: everything matches exactly,
      no changes.
    - **Fixed a real typo:** Latnja GTX Insulated's "Turn Blue" colorway was renamed
      to "Tarn Blue" everywhere (display text, alt text, captions) — "Turn Blue" isn't
      a real Haglöfs colorway name, this was simply a misspelling. Image filenames
      were left as-is (internal only, not shown to customers).
    - **Colors — resolved (2026-11-12):** 建部さん confirmed the colorways already
      shown on this site are the complete, correct set carried in the Shibuya store
      (the extra colorways on UPLND's full online catalog — e.g. Alper Proof's
      "Deep Teal" and "Carmine Red / Tech Red" — are simply not stocked here). No
      changes needed.
    - **Sizes — resolved (2026-11-12):** every product page now shows sizes S–XL only
      (previously some pages also listed XXL). Per 建部さん, whether XXL exists
      depends on the specific item/color and isn't worth tracking per-SKU on this
      site, so the sizes shown are capped at S–XL everywhere and the note under
      "Colors & sizes" was reworded to: "Sizes shown above run S–XL. Some items and
      colors may also be available in other sizes (e.g. XXL) depending on style —
      please ask staff to confirm what's currently in stock." Alper Proof's old
      product-specific "No XXL in this style" wording was removed since the shared
      note now covers it.
22. **Multi-category architecture** — ✅ built (2026-11-12): 建部さん asked to start
    adding pants, women's items, and non-ski categories going forward. Rather than
    bolting these onto the flat ski-jacket list, the site was restructured first (see
    "Multi-category architecture" near the top of this file): `index.html` is now a
    category tile grid (Jackets / Pants / Base Layers / Mid Layers / Backpacks & Bags),
    each category has its own page with CSS-only Men's/Women's tabs, and
    `tools/build_products.py` generates all of it from one `PRODUCTS` data list. The
    existing 5 ski jackets were migrated in as `category="jackets"`, `gender="mens"`,
    `activity_tags=["Ski"]` (one of them, Nallo Touring GTX, also tagged `"Touring"`)
    with no content changes. The 4 empty categories show as "Coming soon" tiles and
    will activate automatically once products are added to them. Fit-chart axes for
    the 4 not-yet-populated categories (Pants, Base Layers, Mid Layers, Backpacks) are
    first-draft proposals in `AXIS_SETS` — worth a quick review with 建部さん before
    the first real product in each lands, since they're easy to rename now and harder
    to change once a fit-chart score has been set against them.
23. **First 5 pants added — men's ski pants (2026-11-13), DRAFT, pending confirmation.**
    建部さん gave the 5 product names (mirroring the jacket lineup): Vassi GTX Pro II
    Bib, Vassi GTX II Pant, Alper Proof Pant, Nallo Touring GTX Pant, Latnja GTX
    Insulated Pant — all men's. Specs/prices/colorways/size charts were sourced from
    UPLND's reference product pages (model numbers 608576, 608575, 607939, 608335,
    607470) the same way the original 5 jackets were, and **have not yet been checked
    against the physical in-store tags** — treat everything below as a first draft,
    the same way items 1–21 above started out for the jackets.
    - All 5 use `sizes=["S","M","L","XL"]` (XXL dropped from the size rows, per the
      site-wide S–XL rule 建部さん set on 2026-11-12) and the same shared stock-note
      disclaimer as the jackets.
    - **Latnja GTX Insulated Pant** is missing two things no reference source had: a
      cm size chart (the product page currently shows a note asking customers to ask
      staff instead of a table — every other product on the site has a real table, so
      this one stands out and should get real measurements before launch) and a
      confident weight figure (used 632g from Haglöfs' own SE site; UPLND didn't list
      a weight; a different third-party retailer listed 600g). Its listed colorways
      (6 — Chlorophyll Green, Chalk Beige, True Black, Tarn Blue, Woodland Brown,
      Seaweed Green) are UPLND's full online range and, per the pattern already seen
      with the jackets, likely include some colors this store doesn't actually stock —
      needs the same "which of these are really on the shelf" check 建部さん did for
      the jackets on 2026-11-12.
    - ~~No real photos yet for any of the 5~~ — ✅ resolved, see item 24 below: real
      photos and confirmed colorways are now in for all 5 pants.
    - Prices assume the same "(tax included) — final total confirmed at checkout"
      wording as the jackets; not yet checked against the in-store tags either.
    - Alper Proof Pant's shell fabric spec omits a denier number (UPLND's page didn't
      give one for this item, unlike its jacket counterpart's "75 denier") — worth
      checking the physical tag for the real number.

24. **Pants colorways confirmed + real photos added (2026-11-13).** 建部さん sent
    in-store product photos for all 5 pants, one product per message, with the
    instruction that each photo set represents the colors actually carried in this
    store. Each photo's filename embeds the item's Haglöfs color-code suffix (e.g.
    `...2C5` = True Black), which was cross-checked against Haglöfs' own product
    pages / retailer listings for that exact model number:
    - **Vassi GTX Pro II Bib** — True Black, Purple Night, Chlorophyll Green. Exact
      match to the UPLND draft — no colorway change, just real photos added.
    - **Vassi GTX II Pant** — True Black, Tarn Blue, Chalk Beige. Exact match to the
      draft — no colorway change, just real photos added.
    - **Alper Proof Pant** — True Black, Tarn Blue, Seaweed Green confirmed by photo.
      **"Carmine Red" removed** from the colors list — no red pair was among the
      photos sent, so per 建部さん's "this is what's on the shelf" framing it's
      treated as not currently stocked here. (The Tarn Blue confirmation used the
      same color-code suffix, `3N5`, that was separately confirmed as Tarn Blue on
      both the Vassi GTX II Pant for this store and, directly, on Haglöfs' own site
      for this exact Alper Proof Pant model — see sources below.)
    - **Latnja GTX Insulated Pant** — True Black, Tarn Blue, Chalk Beige, Chlorophyll
      Green confirmed by photo (4 of the original 6-color UPLND draft). **"Woodland
      Brown" and "Seaweed Green" removed** — not among the photos sent, so not
      currently stocked here, same reasoning as Alper Proof Pant above.
    - **Nallo Touring GTX Pant** — Chalk Beige, True Black confirmed by photo — exact
      match to the draft (this one only had 2 colors to begin with) — no colorway
      change, just real photos added.
    - All 5 products now have real front/back photos per confirmed colorway, replacing
      every dashed-placeholder gallery and house-icon category-page thumbnail from
      item 23. Weight, size-chart, and denier open questions from item 23 are
      otherwise unchanged and still pending.
    - Sources used to confirm the color-code → color-name mapping: Haglöfs' own
      product pages (`haglofs.com/.../alper-proof-pant-men-6079392C5`, `...-6079393N5`,
      `.../latnja-gtx-insulated-pant-men-6074705S9`, `...-6074705YE`), and retailer
      listings on outnorth.com, mplusstore.es and alpinstore.com for the Vassi/Nallo
      pants.

25. **Pants fit-chart axes unified with jackets (2026-11-13).** 建部さん asked for the
    "ski series" fit charts (jackets + pants) to use the same axes, rather than pants
    having their own separate set. `AXIS_SETS["pants"]` was changed from
    `["Warmth","Breathability","Mobility","Durability","Weather protection"]` to the
    same `["Resort","Powder","Off-piste","Touring","Cold"]` used by jackets. Since
    each pant is the bottom half of a matching jacket model (same shell/insulation
    technology, same use case), each pant's `radar_scores` was set to mirror its
    jacket counterpart exactly rather than re-scored from scratch:
    - Vassi GTX Pro II Bib ← Vassi GTX Pro II Jacket: `[3, 5, 5, 4, 2]`
    - Vassi GTX II Pant ← Vassi GTX II Jacket: `[3, 4, 4, 3, 3]`
    - Alper Proof Pant ← Alper Proof Jacket: `[3, 3, 3, 3, 3]`
    - Latnja GTX Insulated Pant ← Latnja GTX Insulated Jacket: `[5, 2, 1, 2, 5]`
    - Nallo Touring GTX Pant ← Nallo Touring GTX Jacket: `[3, 3, 4, 5, 1]`
    Base Layers / Mid Layers / Backpacks keep their own separate first-draft axes for
    now (item 22) — this change was scoped to the ski series (jackets + pants) only,
    since that's what's live today. Worth revisiting whether those should also unify
    with jackets once real products land in them.

26. **First 8 women's products added — jackets + pants (2026-11-13), DRAFT, pending
    confirmation.** 建部さん gave 8 product names mirroring 4 of the 5 men's model
    families (no Nallo Touring GTX women's item was given): Vassi GTX Pro II
    Jacket/Bib, Vassi GTX II Jacket/Pant, Alper Proof Jacket/Pant, Latnja GTX Insulated
    Jacket/Pant — all women's (`gender="womens"`). She did not say whether she had
    the women's model numbers/specs on hand, so — per her standing instruction to make
    a reasonable assumption and say so when she doesn't answer — these were researched
    directly from Haglöfs' own women's product pages (model numbers 607792, 607798,
    607793, 607816, 607937, 607938, 607471, 607472) the same way the men's lineup was,
    and **have not yet been checked against the physical in-store tags or photos**.
    Several specific assumptions were made and need her review before launch:
    - **Prices were assumed identical to the matching men's item** (e.g. Vassi GTX
      Pro II Jacket Women = ¥126,500, same as the men's version) since Haglöfs
      typically prices men's/women's versions of the same technology the same —
      this has NOT been checked against any women's-specific pricing.
    - **No cm size chart was available** from Haglöfs' women's product pages for any
      of the 8 items (only "model is 174–177cm, wears size M" is given, no body
      measurements) — all 8 show the same "ask staff" fallback note the Latnja GTX
      Insulated Pant (men's) used in item 23.
    - **Sizes shown are capped to `["S","M","L","XL"]`**, matching the site-wide rule
      (item 10 / 2026-11-12) — but Haglöfs' women's sizing actually runs XS–XXL on
      most of these items. Worth confirming with 建部さん whether this store's
      women's stock actually starts at XS rather than S, since that's a real
      difference from the men's line, not just a display simplification.
    - **Waterproofness/breathability figures were assumed identical to the men's
      version's shell technology** wherever the women's product page didn't restate
      them (flagged inline in each item's specs table, e.g. "(assumed)") — several
      Haglöfs women's pages give far less spec detail than the men's pages did.
    - **Colors are a first-draft list** sourced from retailer listings (outnorth,
      alpinstore, snowleader, etc.), not yet confirmed against this store's actual
      stock — needs the same photo-based color confirmation 建部さん did for the
      men's lineup (items 21 and 24) once she can send photos.
    - **No real photos yet** for any of the 8 — each shows the same dashed/house-icon
      placeholder as a new product without photos.
    - Fit-chart (`radar_scores`) for each women's item mirrors its matching men's
      counterpart exactly (same shell/insulation technology, same axes per item 25) —
      e.g. Alper Proof Jacket Women uses the same `[3,3,3,3,3]` as Alper Proof Jacket
      Men.
    - **Self-caught fix while adding these:** the "Compare with other ___ in this
      category" section on every product page was comparing across genders (e.g. a
      women's jacket page would list men's jackets as its comparison set) since the
      category only had one gender in it until now. Fixed so `related_html` filters
      by the product's own gender as well as its category — verified via a visual
      check of the Vassi GTX Pro II Jacket Women page before this fix (showed men's
      jackets in the compare list) and after (shows only the other 3 women's jackets).

27. **Women's model numbers corrected + 6 of 8 items confirmed with real photos, 2
    new Nallo Touring GTX women's items added (2026-11-13, round 2).** 建部さん sent
    real in-store photos for 6 of the 8 draft women's items from item 26, plus 2
    brand-new women's products not in the original list (Nallo Touring GTX
    Jacket/Pant Women — the men's lineup's 5th model family, which she hadn't
    mentioned having in women's sizing until these photos arrived).
    - **Critical model-number fix for all 4 "Vassi family" women's items.** The
      draft model numbers in item 26 (607792, 607798, 607793, 607816) turned out to
      be from an older/different Haglöfs catalog season. Haglöfs' current own site
      lists these same 4 products under different numbers — 608582 (Vassi GTX Pro II
      Jacket Women), 608581 (Vassi GTX Pro II Bib Women), 608578 (Vassi GTX II Jacket
      Women), 608580 (Vassi GTX II Pant Women) — confirmed by cross-checking against
      photo filename prefixes once photos for the other 6 items showed the same
      pattern (filenames are `<model_number><color_code>_..._1440x.webp`, and every
      other item's filename model number matched Haglöfs' current site exactly).
      **Model numbers in `build_products.py` corrected to 608582/608581/608578/608580.**
    - **Photo-recovery gap — now resolved.** The actual in-store photos for these
      same 4 Vassi-family items were lost on our side earlier in this round (a
      technical issue with this chat session, before they could be saved). 建部さん
      resent all 4 batches (22 photos total, front + back per colorway) later the
      same day, and every photo's filename prefix (`608582...`, `608581...`,
      `608578...`, `608580...`) matched the model numbers and colors already
      corrected above exactly — strong independent confirmation that the
      Haglöfs-current-site research was right. All 4 products now have real
      front/back photos wired in, same as the other 6.
    - **Colors corrected for all 4 Vassi-family items** (previous draft guesses were
      wrong — sourced from the wrong catalog season): Vassi GTX Pro II Jacket Women
      is now True Black / Chlorophyll Green, Maroon Trail / Misty Mauve (was True
      Black / Chlorophyll Green, Lantana Pink / Oak Brown). Vassi GTX Pro II Bib
      Women is now True Black, Dew Green, Misty Mauve (was True Black, Woodland
      Brown). Vassi GTX II Jacket Women is now Tarn Blue, Dew Green, Misty Mauve
      (was Teak Brown / Woodland Brown, Dew Green, Misty Mauve). Vassi GTX II Pant
      Women is now True Black, Tarn Blue, Chalk Beige (was True Black, Tarn Blue,
      Woodland Brown).
    - **Real photos added, colors corrected, for 6 confirmed items** — Alper Proof
      Jacket Women (True Black, Teak Brown, Dew Green / Chlorophyll Green, Maroon
      Trail / Misty Mauve — previous draft's "Tech Red / Carmine Red" guess was
      wrong, no red colorway is in store), Alper Proof Pant Women (True Black, Tarn
      Blue, Chlorophyll Green, Maroon Trail — previous "Carmine Red" guess dropped),
      Latnja GTX Insulated Jacket Women (True Black, Tarn Blue, Chalk Beige,
      Chlorophyll Green — fixed from "Seaweed Green"), Latnja GTX Insulated Pant
      Women (True Black, Tarn Blue, Chalk Beige, Chlorophyll Green — "Carmine Red"
      swapped for Chalk Beige, which is what's actually in store). Each item's photo
      was viewed directly to confirm its color before adding it — only one in-store
      photo per color was sent for these 6 items (no separate back-view shot), so
      each of their `images` entries is a single front photo per colorway rather
      than a front/back pair like the men's lineup. (The 4 Vassi-family items, by
      contrast, got full front+back pairs — see above.)
    - **2 new products added — not in 建部さん's original 8-item list:** Nallo
      Touring GTX Jacket Women (model 608334, colors Chalk Beige / Misty Mauve) and
      Nallo Touring GTX Pant Women (model 608336, colors True Black / Chalk Beige),
      completing the 5th model family in women's sizing. Since Haglöfs' women's pages
      for these two didn't restate full specs, weight/waterproofness/breathability
      figures mirror the men's Nallo Touring GTX Jacket/Pant exactly and are flagged
      "(assumed, mirrors men's version)" throughout — same approach as item 26.
    - **Prices still not confirmed in JPY.** No JPY-denominated price could be found
      for any of these 8 items — only DKK (Danish retail), EUR, and GBP listings.
      The existing draft JPY prices from item 26 were kept as-is since they're close
      to a rough DKK→JPY conversion of the newer official listings, but none of this
      round's prices have been checked against this store's actual price tags.

28. **New "Ski" category added on top of Jackets/Pants (2026-11-13).** 建部さん
    pointed out that skiing is Haglöfs' strongest category and asked for a
    dedicated "Ski" tile on the homepage, rather than making the customer think
    of it as "Jackets" and "Pants" separately. Implementation:
    - A brand-new `category/ski.html` page was added, shown first in the "Shop by
      category" grid on index.html (ahead of Jackets, which comes second) since
      she called it out as the flagship category.
    - This is a **cross-cutting activity view**, not a new garment-type category:
      every current jacket and pant already has `"Ski"` in its `activity_tags`, so
      the Ski page pulls in all of them (10 jackets + 10 pants = 20 styles) and
      groups them into "Jackets" and "Pants" subsections, each with its own
      quick-compare table — same Men's/Women's tab pattern as every other
      category page, just with two subsections stacked inside each tab instead of
      one flat list.
    - Jackets and Pants stay as general garment-type categories for the future —
      建部さん's plan is to add non-ski items to them later (softshell, insulation,
      etc. for other activities). **(Superseded by item 29 below — see there for
      how Jackets/Pants now actually behave.)**
    - The "Compare with other ___ in this category" section on individual product
      pages is unaffected — it's still scoped to the product's own `category`
      field (jackets or pants), not the new Ski grouping.
    - Verified via a full rebuild + tag-balance check + visual check of
      index.html (Ski tile now shows "20 styles", first in the grid) and
      category/ski.html in both Men's and Women's tabs (Jackets section, its
      compare table, then Pants section, then its compare table — all 20 styles
      present, all images and compare-table links resolve correctly).

29. **Jackets/Pants de-duplicated against Ski (2026-11-20).** After seeing item 28
    live, 建部さん pointed out that the homepage now showed the same 20 products
    twice — once under "Ski" (20 styles) and again split across "Jackets" (10
    styles) and "Pants" (10 styles) — and asked for the overlap removed: ski items
    should appear ONLY inside the Ski category's Jacket/Pants subsections, and the
    top-level Jackets/Pants categories should go back to showing nothing (until
    she adds actual non-ski jackets/pants to them later). The number of tiles on
    the homepage stays the same (6: Ski, Jackets, Pants, Base Layers, Mid Layers,
    Backpacks & Bags) — only what counts as "in" Jackets/Pants changed.
    - `products_in()` gained an `exclude_ski=True` option that filters out any
      product with `"Ski"` in its `activity_tags`.
    - The generic category-page builder (`gender_panel_html`, used by every
      category except Ski) and the homepage tile counter (`category_tile_html`)
      now both call `products_in(..., exclude_ski=True)`. Since every current
      jacket/pant is Ski-tagged, this makes Jackets and Pants both render as
      empty — Jackets/Pants are back to the "Coming soon" tile on the homepage and
      the "not yet available" message on their own category pages, exactly as
      they'll look again whenever a future ski item is the only thing in them.
      The moment a genuinely non-ski jacket or pant is added to `PRODUCTS`, it
      will show up there automatically — no further code change needed.
    - **Deliberately left unfiltered:** the "Compare with other ___ in this
      category" section on each product's own page still uses the plain,
      unfiltered `products_in(p["category"], gender=p["gender"])` — so e.g. the
      Vassi GTX Pro II Jacket Men page still compares itself against the other 4
      men's ski jackets, which is still the only useful comparison available
      right now. Filtering ski out of that too would have left every current
      product's compare section empty, which didn't seem to be what was being
      asked for — only the top-level Jackets/Pants category-page listing and
      homepage tile count were in scope. Worth flagging to 建部さん if that
      assumption turns out wrong.
    - Verified via a full rebuild + tag-balance check + a visual check of:
      index.html (Jackets/Pants now show "Coming soon", Ski still shows "20
      styles"), category/jackets.html (shows the "not yet available" message
      for both Men's and Women's), and a sample product page
      (products/vassi-gtx-pro-ii.html) to confirm its own "Compare with other
      jackets in this category" section still lists the other 4 men's ski
      jackets correctly, unaffected by the change.

30. **Ski category split into Jackets/Pants sub-pages (2026-11-24).** After seeing
    item 29 live, 建部さん pointed out that `category/ski.html` still stacked both
    "Jackets" and "Pants" sections (with their own compare tables) one after the
    other on a single page per gender tab, and asked for Ski itself to work like a
    mini category picker instead — a Jackets choice and a Pants choice, each with
    its own dedicated page, for both Men's and Women's.
    - `category/ski.html` is now a hub page: just the "Ski" heading/blurb and two
      tiles — "Jackets" (10 styles) and "Pants" (10 styles) — reusing the same
      `.category-grid` / `.category-tile` styling as the homepage grid, so it
      looks and behaves like one more level of the same pattern rather than a new
      concept.
    - Two new pages do the actual listing: `category/ski-jackets.html` and
      `category/ski-pants.html`, each with the usual Men's/Women's tab toggle,
      scoped to just that garment type's ski-tagged products (radar rows +
      quick-compare table), via the existing `ski_products_in()` helper.
    - New builder functions: `build_ski_hub_page()` (writes `ski.html`),
      `ski_subtile_html()` (the two tiles), `build_ski_subpage()` +
      `ski_subpage_panel_html()` (write `ski-jackets.html` / `ski-pants.html`).
      The old single-page `ski_gender_panel_html()` / `ski_garment_section_html()`
      / `build_ski_category_page()` functions were removed, replaced by this
      hub + sub-page pair. `SKI_SUBCATEGORIES` is the 2-item list (jackets/pants)
      that drives both the hub tiles and which sub-pages get built.
    - **Related fix, not separately requested:** every ski product's "&larr; back"
      link on its own product page used to point at `../category/jackets.html` or
      `../category/pants.html` — which, since item 29, show nothing but "Coming
      soon" for ski items. That was a dead end. `build_product_page()` now checks
      `"Ski" in activity_tags` and points ski products' back-link at
      `../category/ski-jackets.html` / `ski-pants.html` instead (label "Ski
      jackets" / "Ski pants"); non-ski products are unaffected and still point at
      their plain garment-type category page.
    - The homepage Ski tile is unaffected (`ski_tile_count()` still sums both
      garment types for the "20 styles" count), and the "Compare with other ___ in
      this category" section on product pages is unaffected (still the unfiltered
      `products_in()` call from item 29).
    - Verified via a full rebuild + tag-balance check + image-existence check +
      an internal-link check across every page in `category/`, plus Playwright
      screenshots of `category/ski.html` (two tiles, 10 styles each),
      `category/ski-jackets.html` (Men's tab: all 5 men's ski jackets + compare
      table; confirmed Women's tab switches correctly), `category/ski-pants.html`,
      and `products/vassi-gtx-pro-ii.html` (back-link now reads "&larr; Ski
      jackets" and points at `ski-jackets.html`).

31. **First non-ski products added — Jackets gets an "Insulation" room (2026-11-28).**
    建部さん started on non-ski items, beginning with down/insulated jackets, and
    asked for them to live in a new sub-room inside Jackets (same hub pattern as
    Ski) rather than a flat list on the Jackets page itself.
    - **Hub/sub-page code generalized.** The Ski-specific hub/sub-page builder
      from item 30 (`SKI_HUB_TEMPLATE`, `SKI_SUBPAGE_TEMPLATE`,
      `build_ski_hub_page`, `build_ski_subpage`) was generalized into
      `HUB_TEMPLATE` / `SUBPAGE_TEMPLATE` / `build_hub_page(cat, subcats, meta_desc)`
      / `build_subpage(sub, hub_back_href, hub_back_label)`, driven by a list of
      subcategory dicts (`slug`, `heading`, `blurb`, `page_label`,
      `compare_category`, `products_fn(gender=None)`). `SKI_SUBCATEGORIES` was
      rewritten onto this shape; `build_ski_hub_page`/`build_ski_subpage` are now
      one-line wrappers around the generic functions. This is what let the new
      Jackets hub reuse the same code instead of duplicating it.
    - **Jackets is now a hub page too** (`category/jackets.html`), currently
      showing one tile — "Insulation" — linking to
      `category/jackets-insulation.html` (Men's/Women's tabs, same pattern as
      every other category/sub-page). `JACKET_SUBCATEGORIES` is the list this
      reads from, so a future room (e.g. "Shell" for non-ski shell jackets) is
      one more entry plus products tagged with that `subcategory` value — no
      template changes needed. The Jackets homepage tile count is unaffected
      (still the existing `products_in("jackets", exclude_ski=True)` count,
      which now correctly includes these new non-ski products).
    - **New axis set for non-ski insulated jackets.** The Jackets category's
      existing fit-chart axes (Resort/Powder/Off-piste/Touring/Cold) are
      ski-specific and don't fit an everyday down/synthetic jacket. Added
      `NONSKI_AXIS_OVERRIDES`, keyed by `(category, subcategory)` and only
      applied when the product is NOT Ski-tagged — so the existing Latnja GTX
      Insulated jackets (also `subcategory="insulated"`, but Ski-tagged) keep
      their original ski axes, while the new down/synthetic jackets get
      Warmth / Packability / Breathability / Wind resistance / Versatility.
    - **Back-link and "Compare with other ___" scoping extended.** Following the
      same logic as the Ski fix in item 30, a product now resolves its back-link
      and its related/compare pool by room: Ski-tagged → scoped to
      `ski_products_in()` (unchanged from item 30); non-ski jacket in a
      `JACKET_SUBCATEGORIES` room → scoped to that room's `products_fn()`
      (so a down jacket only compares against other Insulation-room jackets,
      never against ski shells); everything else → the original unfiltered
      category list. Without this, the new down jackets' "Compare with other
      jackets in this category" section would have mixed in all 10 ski jackets,
      which made no sense once two different kinds of "jackets" coexisted.
    - **4 new products**, specs drafted from Haglöfs' Japanese retailer
      (uplnd.com) listings — no in-store photos sent yet, so these currently use
      placeholder gallery slots like every product's very first draft did:
      - **ROC Flash Down Jacket Men** (¥41,800, style 607462) — 700 fill-power
        hydrophobic down, PERTEX QUANTUM shell, no hood, 407g.
      - **ROC Flash Down Jacket Women** (¥41,800, style 607465) — same down/shell,
        helmet-compatible hood, 341g. Only "True Black" was listed online;
        worth confirming other colors in store.
      - **L.I.M Mimic Barrier Hood Men** (¥39,600, style 607964) — synthetic
        Mimic insulation (stretch sheet, not down), packs into its own chest
        pocket, 332g.
      - **L.I.M Mimic Barrier Hood Women** (¥39,600, style 607967) — same
        construction, 267g. The source page showed a conflicting 332g figure
        elsewhere on the same listing — flagged in its specs row to check
        in store.
      - All four: `category="jackets"`, `subcategory="insulated"`, no `"Ski"`
        in `activity_tags` (tagged `["Down"]` or `["Insulated"]` instead), so
        they're automatically picked up by `products_in(..., exclude_ski=True)`
        and never appear under the Ski category.
      - Pricing, breathability (no RET rating published) and a couple of specs
        are flagged inline as needing an in-store check — same "draft first,
        correct with real info" approach used for every product so far.
    - Verified via a full rebuild + tag-balance check + image-existence check +
      internal-link check + Playwright screenshots of `category/jackets.html`
      (hub, one "Insulation" tile, "4 styles"), `category/jackets-insulation.html`
      (Men's tab: both products + compare table with the new axis-appropriate
      columns; Women's tab switches correctly), and
      `products/roc-flash-down.html` (back-link reads "&larr; Insulation" and
      points at `jackets-insulation.html`; its "Compare with other jackets"
      section lists only the L.I.M Mimic Barrier Hood, not any ski jacket).

32. **Down vs. Synthetic corner badge on Insulation-room photos (2026-12).**
    建部さん pointed out that the Insulation room mixes down jackets (ROC Flash)
    and synthetic-insulated jackets (L.I.M Mimic Barrier Hood), and asked how to
    tell them apart at a glance — a text label in the corner of each photo, or
    splitting into separate rooms. Recommended the label for now (the room only
    has 4 products today; a 3-level hub would add an extra tap for very little
    payoff at this size, and the room-based structure from item 31 means we can
    switch to separate Down/Synthetic rooms later with no rework if the catalog
    grows). She agreed.
    - Renamed the L.I.M Mimic Barrier Hood products' `card_tag` from
      `"Insulated"` to `"Synthetic"` (its existing small red label above the
      product name was already "Down" vs. "Insulated" — just not specific
      enough for this ask). The ski Latnja GTX Insulated jackets keep
      `card_tag="Insulated"` unchanged — that's a different label in a
      different (unmixed) room, not part of this distinction.
    - New `fill_type_badge(p)` helper: returns `p["card_tag"]` only when
      `category=="jackets"`, `subcategory=="insulated"`, and the product is NOT
      Ski-tagged (i.e. only for products actually inside the mixed Insulation
      room) — `None` everywhere else, so no badge appears on ski jackets, pants,
      or any other category.
    - New `fill_badge_html()` renders a small dark pill (`.fill-badge` in
      `assets/style.css`) absolutely positioned in the top-right corner. Wired
      into both `radar_row_html()` (the thumbnail on `category/jackets-insulation.html`)
      and `gallery_html()` / `gallery_images_html()` (every photo slide on the
      product's own page — placeholder or real photo alike), so the badge
      follows the product onto its detail page too, not just the category list.
    - Verified via rebuild + a grep across every `category/*.html` and
      `products/*.html` confirming `fill-badge` appears on exactly the 4
      Insulation-room pages (2 category-page thumbnails, 2 product-page photo
      slots each) and nowhere else (0 occurrences on `ski-jackets.html`,
      `pants.html`, etc.), plus Playwright screenshots of
      `category/jackets-insulation.html` ("DOWN" / "SYNTHETIC" labels on the
      two thumbnails) and `products/roc-flash-down.html` ("DOWN" label on the
      placeholder photo slot).

33. **Full Down vs. Synthetic education content, on every product page (2026-12).**
    建部さん asked for real educational content explaining the benefits of each
    insulation type and the "why" behind them (not just the corner badge from
    item 32) — specifically: synthetic's machine-washability, warmth-when-wet,
    and no-shedding-over-time benefits; down's light weight, comfort, packability,
    and warmth-for-weight benefits; plus Haglöfs' own grade tiers (Gold, Platinum,
    etc.) and the physical reason behind design choices like hydrophobic-treated
    down (her own example: wet down clusters clump and lose their trapped air
    layer, so hydrophobic treatment keeps each cluster from taking on water in
    the first place).
    - First proposed a 2-tier split where the full explanation lived only on the
      category page and each product page got a one-line callout. 建部さん
      explicitly corrected this: in-store QR codes are placed on each product's
      own shelf tag and link straight to that product's own page, not the
      category list — so most customers would never see a category-page-only
      explanation. Revised to: **every relevant product page carries the full
      explanation**, and the category page additionally gets a short
      side-by-side comparison table for browsing. This is why the content below
      is intentionally repeated in full across all 4 product pages rather than
      centralized — do not "deduplicate" it later without checking with her
      first, since that was a deliberate, explicit design decision made for a
      specific real-world reason (QR-code-to-product-page flow).
    - Researched Haglöfs' actual insulation technology (haglofs.com/en/insulation2
      and Haglöfs press releases) rather than inventing generic claims:
      - **H DOWN Gold** — hydrophobic-treated natural down, withstands ~5,000
        minutes of continuous wet exposure in the IDFB 18a industry shake test.
      - **H DOWN Platinum** — top-tier hydrophobic treatment (with Nikwax),
        ~10,000 minutes (about a week) of wet-exposure resistance.
      - All Haglöfs down is Responsible Down Standard (RDS) certified (no
        live-plucking or force-feeding), traceable via trackmydown.com.
      - **Mimic Silver** (used in our L.I.M Mimic Barrier Hood products) —
        recycled polyester fibers compressed into a durable sheet, naturally
        hydrophobic, keeps its shape through many washes/compressions — this is
        the construction that makes synthetic insulation machine-washable and
        resistant to the "down shift" (loft loss) that loose-fill down can
        experience over time.
      - Mechanism: down only insulates by trapping still air between its
        clusters; when wet, the clusters clump together, can no longer trap air,
        and lose both loft and warmth. Hydrophobic treatment (water-based,
        PFC-free) coats each individual cluster to delay this. Synthetic fibers
        are structurally solid rather than loose fill, so they keep their shape
        (and keep trapping air) even when damp.
    - New constants: `DOWN_EXPLAINER_INTRO`, `DOWN_EXPLAINER_WHY`,
      `SYNTHETIC_EXPLAINER_INTRO`, `SYNTHETIC_EXPLAINER_WHY` — the full prose,
      written once and reused by every down or synthetic product respectively.
    - New `insulation_section_html(p)`: returns `""` if the product has no
      `insulation_kind` field; otherwise renders a `<section class="section-block">`
      headed "Understanding this jacket's insulation: Down" or "...Synthetic",
      the two prose paragraphs above, and (if the product has
      `insulation_fact_rows`) a `<table class="specs">` of that product's own
      grade/fill-power/water-resistance/sourcing facts — reusing the same
      `.specs` table styling already used elsewhere on product pages, so no new
      CSS was needed.
    - Wired in via a new `{insulation_section}` placeholder in the product page
      `TEMPLATE`, positioned between "About this item" and "Key features", and
      `insulation_section=insulation_section_html(p)` added to
      `build_product_page`'s template-fill call.
    - All 4 Insulation-room products got `insulation_kind` (`"down"` or
      `"synthetic"`) and `insulation_fact_rows` (their specific grade, fill
      power/construction, water-resistance rating, and sourcing/care facts).
      Every other product in the catalog has neither field, so
      `insulation_section_html()` returns `""` for them automatically — no
      per-category exclusion logic needed.
    - New `DOWN_VS_SYNTHETIC_INTRO_HTML`: a shorter side-by-side comparison
      block (reusing the existing `.compare` table CSS) covering warmth-to-weight,
      behavior when wet, packability, care, long-term durability, and "best for"
      — assigned to `JACKET_SUBCATEGORIES[0]["intro_html"]`.
    - New `{intro_block}` placeholder added to `SUBPAGE_TEMPLATE`, right after
      the category blurb and before the Men's/Women's gender-tabs div, passed
      through `build_subpage()` as `intro_block=sub.get("intro_html", "")` — so
      any sub-page can carry optional intro content, not just this one; it's
      empty (and invisible) for every sub-page that doesn't set `intro_html`.
    - Verified via rebuild + grep: `"Understanding this jacket's insulation"`
      appears on exactly the 4 target product pages
      (`roc-flash-down(-women).html`, `lim-mimic-barrier-hood(-women).html`)
      and 0 times on the ski-tagged `vassi-gtx-pro-ii.html` and
      `latnja-gtx-insulated.html`; `"Down vs. Synthetic"` appears only on
      `category/jackets-insulation.html`. Tag-balance check and image-existence
      check both passed clean. Playwright screenshots confirmed: the comparison
      table on `category/jackets-insulation.html` renders correctly above the
      Men's/Women's tabs, and the full explainer section + facts table on
      `products/roc-flash-down.html` and `products/lim-mimic-barrier-hood.html`
      render correctly between "About this item" and "Key features".

34. **10 new products from 11 in-store photos; two new Jackets rooms — Vests & Layers, Parkas (2026-11-29).**
    建部さん sent 11 real product photos (all True Black) with no further
    detail beyond "こちらの11種類です" (these are the 11 types) and asked
    whether I could identify and judge the products from the photos myself.
    The filenames encoded a style number + color code + image index (e.g.
    `6074452C5_01_1440x.webp`); decomposed that as a 6-digit style number
    plus a 3-character color code, confirmed `2C5` = True Black by
    cross-checking several already-known products' haglofs.com URLs. Used a
    research subagent to identify all 11 style numbers against haglofs.com,
    outnorth.com, alpinetrek.co.uk, bergfreunde.eu, sportsshoes.com and
    altitude-sports.com — one (607462) was already in the catalog (ROC Flash
    Down Jacket Men) and matched exactly, which cross-validated the whole
    identification approach. The other 10:
    - **Spitz Down Hood Men** (607459) — hooded, H DOWN Platinum, 800 FP,
      Haglöfs' top wet-weather down grade (~10,000 min shake-test rating,
      vs. H DOWN Gold's ~5,000 min).
    - **ROC Flash Down Hood Men** (607463) — the hooded sibling of the
      already-cataloged ROC Flash Down Jacket; same H DOWN Gold 700 FP +
      Mimic SILVER shoulders.
    - **ROC Flash Down Vest Men** (607461) — sleeveless version, same fill.
    - **Fram Mimic Jacket Men** (608481) — a snap-button (no zip, no hood)
      synthetic liner meant to be worn under a shell, not alone.
    - **Mimic Alert Hood Men** (607444), **Mimic Alert Jacket Men** (607446),
      **Mimic Alert Vest Men** (607445, confirmed first via direct web
      search before the subagent ran) — a casual, everyday Mimic Silver
      synthetic line (hooded / hoodless / sleeveless).
    - **Nallo Touring Down Hood Men** (608341) — expedition-grade, 800 FP
      ExpeDRY down, heaviest-duty piece added.
    - **Rosson Down Hood Men** (607460) — oversized, relaxed-fit 600 FP down
      with Mimic SILVER panels at the hood/shoulders.
    - **Salix Proof Mimic Parka Men** (608241) — the one genuinely
      waterproof piece added (Haglöfs PROOF 2L membrane, 10,000mm
      hydrostatic head), with zoned Mimic Silver insulation underneath.
    - Several facts could not be confirmed online and are flagged inline
      rather than invented: Fram Mimic Jacket's and Mimic Alert Jacket's
      and Rosson Down Hood's JPY prices (shown as "Price not listed in JPY
      online for this style" with a reference foreign-currency price in
      `price_note`); several weights (Spitz, ROC Flash Down Hood, Fram
      Mimic — shown as "Not listed online — ask staff"); Rosson Down
      Hood's weight (retailer listings disagreed, ~420–440g range shown
      with a note to confirm in store). None of the 10 have a real size
      chart yet either (not fetched/confirmed) — `size_headers`/`size_rows`
      are empty and `size_note` reads "Size chart not available online for
      this style yet — ask any staff member for a fitting guide or to try
      it on in store" instead of showing a fabricated table.
    - **Site structure**: asked 建部さん where to put the 3 parkas and the
      2 vests + 1 liner (none fit the existing single "Insulation" room).
      She said: parkas together on one page, vests+liner together on one
      page — so added two new rooms to the existing `JACKET_SUBCATEGORIES`
      hub/subpage framework (no new top-level categories, no new code
      patterns): **Vests & Layers** (`jackets-vests-layers.html`: ROC Flash
      Down Vest, Mimic Alert Vest, Fram Mimic Jacket) and **Parkas**
      (`jackets-parkas.html`: Nallo Touring Down Hood, Rosson Down Hood,
      Salix Proof Mimic Parka). The existing **Insulation** room grew from
      2 to 6 products (added Spitz Down Hood, ROC Flash Down Hood, Mimic
      Alert Hood, Mimic Alert Jacket — all hooded/non-hooded jacket-shaped
      pieces, as opposed to vests/liners/parkas). The Jackets hub
      (`category/jackets.html`) now shows 3 tiles instead of 1.
    - New product field values: `subcategory="vest-layer"` and
      `subcategory="parka"` (alongside the existing `"insulated"`), each
      with its own `NONSKI_AXIS_OVERRIDES` entry (reusing the same 5 axes:
      Warmth/Packability/Breathability/Wind resistance/Versatility) and its
      own `JACKET_SUBCATEGORIES` entry — the existing hub/subpage/back-link/
      related-pool machinery (from item 31) picked both up with no changes
      needed beyond adding the entries.
    - `fill_type_badge()` generalized from checking `subcategory=="insulated"`
      only to checking membership in a new
      `INSULATION_BADGE_SUBCATEGORIES = {"insulated", "vest-layer", "parka"}`
      set, so the DOWN/SYNTHETIC corner badge (item 32) now also appears on
      the new rooms' thumbnails and product photos.
    - Refactored `DOWN_VS_SYNTHETIC_INTRO_HTML` (item 33) from a single
      hardcoded constant into `down_vs_synthetic_compare_html(extra_note=None)`,
      so all three rooms share the same comparison table without
      tripling the HTML — Vests & Layers' intro adds a short note about
      the Fram Mimic Jacket being a liner, not a standalone piece; Parkas'
      intro adds a note about the Salix parka being the only fully
      waterproof item in that room. `insulation_section_html()` itself
      (the full per-product explainer) needed no changes — it already
      keys off `insulation_kind`/`insulation_fact_rows` regardless of
      category or subcategory, so the 10 new products just needed those
      two fields set, same as the original 4.
    - Verified via rebuild (no errors) + tag-balance check (clean) +
      image/internal-link existence check (clean) + grep: the Jackets hub
      shows exactly 3 tiles (8/3/3 styles); `jackets-insulation.html` lists
      exactly 6 products (2 original + 4 new); `jackets-vests-layers.html`
      and `jackets-parkas.html` each list exactly their 3 products;
      `fill-badge` appears on exactly 14 product pages (4 original +
      10 new) and 3 category pages, nowhere else; each new product's
      back-link and "Compare with other jackets" section points at its own
      room, not the other two. Playwright screenshots of the Jackets hub,
      both new room pages, and two individual product pages (Fram Mimic
      Jacket — showing the "Price not listed" / "Not listed online" /
      "Size chart not available" honest-gap treatment; Salix Proof Mimic
      Parka — showing its waterproofing specs and the "Stone Brick" color
      swatch) all confirmed clean rendering.

35. **Real in-store colorway photos for all 11 products from item 34, plus
    color-name corrections and an item removed (2026-11-29).** 建部さん sent
    additional in-store photos — one product per message, waiting for a final
    "完了" before anything was processed — covering every colorway actually on
    the shelf for all 10 new products from item 34 plus the pre-existing ROC
    Flash Down Jacket (which had never had real photos before). She then chose,
    via a clarifying question, to both post the real photos and correct the
    `colors` lists to match what's actually in stock.
    - **Haglöfs color-code research**: photo filenames encoded a 3-character
      color code per style (e.g. `3N5`, `6B7`). Confirmed 8 of 9 codes needed
      directly against official haglofs.com product pages (fetched only URLs
      already surfaced by a prior web search, never a guessed URL):
      `2C5`=True Black, `3N5`=Tarn Blue, `6B7`=Northern Blue, `5YF`=Dew Green,
      `5YG`=Maroon Trail, `4Q9`=Seaweed Green, `5S9`=Chalk Beige,
      `5YE`=Chlorophyll Green. One code, `5YJ` (a plain grey on ROC Flash Down
      Hood, Fram Mimic Jacket and Salix Proof Mimic Parka), could not be
      matched to an official name despite multiple search/fetch attempts —
      rather than guess a plausible-sounding name, it's labeled plainly as
      "Grey" in the site's color lists, image captions and alt text. If
      建部さん knows the name from the garment tag, it's a one-line fix.
    - **`colors` lists corrected** to match actual in-store stock (narrower
      than the full online catalog in several cases) for 6 of the 11
      products: ROC Flash Down Hood (→ True Black, Grey, Northern Blue),
      ROC Flash Down Vest (→ True Black only), Fram Mimic Jacket (→ True
      Black, Grey), Mimic Alert Vest (→ True Black only), Rosson Down Hood
      (→ True Black, Seaweed Green, Chalk Beige), Salix Proof Mimic Parka
      (→ True Black, Grey). The other 5 (Spitz Down Hood, Mimic Alert Hood,
      Mimic Alert Jacket, Nallo Touring Down Hood, and the original ROC Flash
      Down Jacket) already matched what was photographed.
    - **Real photos added** to all 11 products (54 image files total, front +
      back per colorway, `assets/img/<slug>-<color-slug>-front.webp` /
      `-back.webp`, 1440×1557 WEBP), replacing the dashed gallery placeholders
      from item 34 and giving the pre-existing ROC Flash Down Jacket its
      first-ever real photos. Each product also got a `thumb_src`/`thumb_alt`
      pair so its hub/category-page card thumbnail shows the real photo
      instead of a placeholder icon.
    - **L.I.M Mimic Barrier Hood removed** (men's style 607964 and women's
      style 607967), per 建部さん's explicit instruction that it isn't a
      current-season (this fall/winter) item — both product dict entries
      deleted from `tools/build_products.py`, plus their stale generated
      `products/*.html` pages and `radar-*.svg` fit-chart files. No other
      code changes were needed: `products_in()` filters dynamically by
      category/subcategory rather than off a hardcoded product list, so every
      hub/category page picked up the removal automatically.
    - Verified via a full rebuild (no errors) + tag-balance check (clean) +
      image/internal-link existence check (clean) + a per-product grep
      sanity check (all 11 showed exactly the expected colors and image
      counts) + Playwright screenshots of 4 individual product pages and 2
      category hubs, all confirmed clean: correct color swatches, real photo
      galleries, and the Insulation/Jackets hubs rendering with no trace of
      the removed Mimic Barrier Hood.

36. **Insulation-room ordering, a fit-chart correction, and site-wide size
    standardization (2026-11-29).** Three follow-up requests from 建部さん
    after reviewing item 35's screenshots:
    - **Insulation room reordered**: Spitz Down Hood now comes first
      (previously ROC Flash Down Jacket → Spitz → ROC Flash Down Hood; now
      Spitz → ROC Flash Down Jacket → ROC Flash Down Hood). Done by moving
      the `spitz-down-hood` product dict earlier in the `PRODUCTS` list — no
      other code changes needed, since every hub/compare page's order
      follows list order directly.
    - **Fram Mimic Jacket's fit chart corrected**: 建部さん pointed out it's
      genuinely packable, so its Packability score went from 4 to 5 (now
      tied with Versatility as its strongest axis) — `radar_scores` changed
      from `[3, 4, 3, 2, 5]` to `[3, 5, 3, 2, 5]`.
    - **Salix Proof Mimic Parka's waterproofing** — checked against the
      screenshot 建部さん sent: it was already stated in four places (the
      "Best for" banner, the key-features boxes, the materials & specs
      table, and the "Fully waterproof (PROOF 2L)" mini-spec pill on its
      card), matching the screenshot exactly, so no change was needed there.
    - **Sizes standardized site-wide, men's S–XL / women's XS–L** — a
      standing rule going forward, matching ski-wear sizing convention.
      Previously every women's product's `sizes` pill list (10 of them)
      showed the same `["S","M","L","XL"]` as the men's versions; these are
      now `["XS","S","M","L"]`. The one existing outlier, the men's ROC
      Flash Down Jacket (which additionally listed `XXL`), was trimmed to
      the standard `["S","M","L","XL"]`. The women's ROC Flash Down Jacket's
      size note, which previously read "currently listed as purchasable in
      S–L only," was also updated — it no longer contradicts the now-XS-
      inclusive size pills. The shared "Sizes shown above run S–XL…"
      footnote on every product page is no longer a hardcoded string: it's
      now `{size_note_range}`, filled in per-product from a new
      `size_note_range` variable in `build_product_page()` (`"XS–L"` for
      `gender="womens"`, `"S–XL"` otherwise), so it reads correctly on both
      men's and women's pages without needing per-product edits. This rule
      applies to every product added going forward, not just this round's.
    - Verified via a full rebuild (no errors), the tag-balance and
      image/internal-link checks (both clean), a grep confirming exactly 12
      `sizes=` lines changed (all 10 women's products plus the two
      outliers) and 0 unexpected changes, and Playwright screenshots of the
      Insulation hub (confirming the new order), the Fram Mimic Jacket page
      (confirming the updated fit chart), a women's product page (confirming
      the XS–L pills and matching footnote), and the Salix page (confirming
      its waterproofing claims were already complete).

37. **Women's lineup: 9 new products, 1 new-to-us product, and real photos for
    ROC Flash Down Jacket Women (2026-11-29).** 建部さん sent women's photos in
    11 batches ("次はレディースです"), one per chat message. Result:
    - **9 new products added**, following the exact dict schema used
      site-wide (men's equivalents already existed for all of these):
      Spitz Down Hood Women, ROC Flash Down Hood Women, ROC Flash Down Vest
      Women, Fram Mimic Jacket Women, Mimic Alert Hood Women, Mimic Alert
      Vest Women, Nallo Touring Down Hood Women, Rosson Down Hood Women, and
      Salix Proof Mimic Parka Women. Each got real front/back photos per
      colorway actually photographed — colors vary product-to-product and in
      a few cases differ from the men's version simply because a different
      color was what was sent (e.g. Nallo and Rosson Down Hood women's photos
      were Maroon Trail / Chalk Beige / Purple Fog rather than the men's
      Chlorophyll Green / Seaweed Green).
    - **ROC Flash Down Jacket Women got its first real photos** (True Black,
      front + back), replacing its item-34-era placeholder gallery. Its
      `gallery_labels` field was left in the dict (harmless — the page's
      `images` list takes priority over it whenever both are present, so
      nothing needed to be deleted, just added).
    - **One brand-new product discovered, not just a women's mirror of an
      existing one: Rosson Down Parka Women** (Haglöfs style 608124).
      Confirmed via haglofs.com (FR listing) that this is a genuinely
      separate style from Rosson Down Hood Women (style 607468) — same
      construction (600 FP down + Mimic Silver at hood/shoulders, Pertex
      Quantum ripstop shell, PFC-free DWR), just a longer, full-coverage
      parka-length cut rather than a hip-length hoodie. Weight 1,125g,
      reference price €399. Per 建部さん's instruction (2026-11-29), its
      water-repellency spec and compare-table row were updated to match the
      Rosson Down Hood Women's exactly ("DWR only — not a waterproof
      jacket") rather than the initial "not specified online" wording, since
      functionally it's the same jacket, just longer.
    - **Rosson Down Hood Women's weight was actually listed online** —
      建部さん caught that the site said "Not listed online for this style"
      when haglofs.com (NL listing) does list it: 886g. Updated the kf_items,
      specs_rows, and compare-table weight fields from "Not listed — ask
      staff" to "886g (per haglofs.com)".
    - **Rosson Down Hood Women's size chart and JPY price were also
      available** — 建部さん sent screenshots of the uplnd.com JP product
      page (style 607468, Purple Fog), which had both a 素材／実寸 (materials
      / actual measurements) tab with a full garment size chart and a listed
      price. Added the size chart (XS/S/M/L — Chest, Waist width, Shoulder
      width, Body length, Sleeve length, in cm, same format as every other
      product on the site) and updated the price from "Price not listed in
      JPY online" to the confirmed ¥45,100 (tax included, per uplnd.com JP).
    - **Sizes**: all 10 products use the standing site-wide rule from item 36
      — `["XS","S","M","L"]`.
    - **Color-code research — 4 codes newly confirmed** via haglofs.com
      color-selector pages, previously unresolved: `5YH` = Misty Mauve,
      `6B9` = Dusty Rose, `5YK` = Purple Fog, `5SA` = Oak Brown. Also
      reconfirmed `5YJ` = Stone Brick (two independent haglofs.com listings).
      Note: a few *existing* men's products (ROC Flash Down Hood, Fram Mimic
      Jacket, Salix Proof Mimic Parka) still show a plain, unconfirmed "Grey"
      label that may be this same `5YJ` code — left as-is since it wasn't
      part of this round's scope, flagging here in case 建部さん wants it
      corrected later.
    - **Naming finding, not changed on-site**: Haglöfs' current catalog
      lists Salix Proof Mimic Parka Women's official name with a "II" —
      "Salix Proof Mimic II Parka Women" — referring to an updated version of
      the same parka, not a different product. Kept the site's existing
      "Salix Proof Mimic Parka Women" name for consistency with the men's
      product's name; the product's "About this item" text notes the
      official catalog naming for anyone who looks it up.
    - **Insulation room reordered for the Women's tab too** (Spitz → ROC
      Flash Down Jacket → ROC Flash Down Hood → Mimic Alert Hood), mirroring
      item 36's men's-room reordering for Men's/Women's tab consistency. This
      wasn't explicitly requested for the women's round — it was done to keep
      the two tabs' ordering logic consistent — flagging it here rather than
      presenting it as something 建部さん asked for.
    - 46 new photo files added under `assets/img/` (file count 190 → 236),
      front + back per colorway, following the established
      `<slug>-<color-slug>-front/back.webp` naming convention.
    - Verified via a full rebuild (no errors), the tag-balance and
      image/internal-link checks (0 errors across 54 HTML files / 778
      references, both before and after the reordering fix), a byte-length
      equality check confirming the reordering was a pure cut-paste with no
      content lost, and Playwright screenshots of all three Women's-tab
      jacket-category rooms (Insulation, Vests & Layers, Parkas) plus
      individual pages for Spitz Women, Rosson Down Parka Women, and the
      updated ROC Flash Down Jacket Women — all confirmed correct: right
      product order, right thumbnails/colors/fit-charts, right compare
      tables (including the honest "ask staff" waterproof note on Rosson Down
      Parka Women), and real photos displaying on the updated ROC Flash Down
      Jacket Women page.

38. **Size charts, confirmed JPY prices and real weights for 19 products
    sitewide, plus an Insulation/Casual room restructure (2026-11-30).**
    建部さん pointed out that uplnd.com (the JP retailer used for pricing
    elsewhere on this site) publishes a real garment size chart for every
    style under its product page's "素材／実寸" (materials/measurements) tab —
    it just doesn't appear in a plain fetch because the tab is static HTML
    that happens to sit after a long product-description block, not because
    it needs JavaScript. Went through all 19 remaining products on the site
    that still had the dashed "Size chart not available online" placeholder
    (10 of this round's new women's products, their 9 men's equivalents, and
    the ski-category Vassi GTX Pro II Jacket Women) and pulled each one's
    real chart, confirmed JPY price, and confirmed weight from
    `uplnd.com/products/<model number>`:
    - Every one of the 19 got a real cm size chart (Chest/Waist
      width/Shoulder width or Hem width/Body length/Sleeve length — the
      exact column set varies by style, matching what uplnd.com actually
      publishes for that product rather than forcing a one-size-fits-all
      template). One exception: Mimic Alert Vest (men's) only has a size-S
      row published online for some reason — the site now shows that one row
      honestly with a note that other sizes aren't published, rather than
      inventing M/L/XL/XXL figures.
    - 12 products that previously showed "Price not listed in JPY online"
      got a confirmed ¥ price from uplnd.com: Spitz Down Hood Women
      (¥58,300), Fram Mimic Jacket men's/women's (¥39,600), Mimic Alert
      Jacket men's (¥33,000), Mimic Alert Hood/Vest Women (¥36,300/¥26,400),
      ROC Flash Down Hood/Vest Women (¥46,200/¥31,900), Nallo Touring Down
      Hood Women (¥99,000), Salix Proof Mimic Parka Women (¥46,200), Rosson
      Down Hood men's (¥45,100), and Rosson Down Parka Women (¥59,400 — this
      one previously only had a €399 EU reference price from haglofs.com;
      switched to the JP figure for consistency with how every other product
      on the site is priced).
    - Real weights replaced several placeholders and one likely-wrong
      estimate: most notably, men's Rosson Down Hood previously showed
      "roughly 420–440g" sourced from a retailer listing — cross-checking
      uplnd.com this round found that figure almost certainly came from the
      jacket's *down fill* weight (uplnd.com separately lists "422g" and
      "442g (size L)" as down-fill amounts, oddly inconsistent with each
      other but clearly labeled as fill, not garment weight), not the actual
      garment weight, which uplnd.com's feature list gives as 1,100g
      (men's L). Women's Rosson Down Hood, Rosson Down Parka Women, and
      Salix Proof Mimic Parka Women also got confirmed weights (886g/1,100g/
      906g respectively — the Parka Women's uplnd.com figure of 1,100g sits
      close to, not identical to, the 1,125g haglofs.com EU figure used
      earlier; kept the JP figure for consistency with the rest of the
      site's sourcing).
    - Every fetched size-chart/price/weight figure was cross-checked with a
      second, independent fetch pass before being entered, after the first
      pass's auto-summarized tail (pages run 40,000+ characters) produced a
      couple of wrong values for Mimic Alert Hood/Jacket men's — the
      corrected, verbatim-confirmed figures are what's in the site now.
    - **Insulation/Casual room restructure, at 建部さん's request**: Nallo
      Touring Down Hood (men's and women's) moved from the "Parkas" room
      into "Insulation" — it's fundamentally an 800 FP down hooded jacket
      like Spitz and the two ROC Flash pieces, just the heaviest-duty one,
      so it fits that room better than sitting alongside the more casual
      Rosson/Salix pieces. The room it left (now just Rosson Down Hood,
      Salix Proof Mimic Parka, and — women's only — Rosson Down Parka) was
      renamed from "Parkas" to "Casual" with a new description reflecting
      that it's now relaxed everyday wear rather than cold-weather parkas.
      Moving Nallo into Insulation created a wording conflict — Spitz Down
      Hood's card previously said "Warmest in this room," which stopped
      being true once Nallo (an equally warm, if bulkier, 800 FP piece)
      joined the same room — so that mini-spec was changed to "Most packable
      800 FP" on both the men's and women's Spitz pages, which better
      reflects Spitz's actual differentiator (most packable/versatile 800 FP
      option) versus Nallo's (heaviest-duty, expedition-only). The
      `subcategory_value` used internally for radar-chart axes and URLs
      wasn't touched — both rooms already shared the same axis set, so this
      was a safe, low-risk change limited to display labels and one product
      field (`subcategory`).
    - Verified via a full rebuild (no errors), the tag-balance and
      image/internal-link checks (0 errors across 54 HTML files / 786
      references — the reference count went up because every newly-added
      size chart is itself more content, not because anything broke), and
      Playwright screenshots of the Jackets hub (confirming "Insulation 11
      styles" / "Casual 5 styles"), both Casual-room tabs, the Insulation
      room's Women's tab (confirming Nallo now appears there with a correct
      compare-table row), and four individual product pages across different
      column layouts (Rosson Down Hood men's, Mimic Alert Vest men's — the
      single-row exception, Spitz Down Hood Women, Nallo Touring Down Hood
      men's) — all confirmed correct.

## Adding real product photos

Every photo slot on every page is currently a dashed placeholder box (so it's obvious
nothing has been swapped in yet). To add real photos:

1. Drop image files into `assets/img/`, named like `vassi-gtx-pro-ii-1.jpg`,
   `vassi-gtx-pro-ii-2.jpg`, etc. (slug matches the HTML filename).
2. In the relevant `products/<slug>.html` file, find the `.gallery` block and replace
   each placeholder `<div class="slide">...</div>` with:
   ```html
   <div class="slide"><img src="../assets/img/vassi-gtx-pro-ii-1.jpg" alt="Vassi GTX Pro II Jacket — front"></div>
   ```
3. If you're adding photos by hand rather than through `tools/build_products.py` (see
   below), do the same for the small thumbnail on that product's row in its category
   page, e.g. `category/jackets.html` (`.radar-row-thumb`, inside its `.radar-row-card`).

Make sure whoever supplies the photos has the right to use them (official Haglöfs/brand
assets, or new photos taken in-store) — these were deliberately **not** scraped from the
UPLND reference pages.

## Adding a new product later

Open `tools/build_products.py`, copy one of the `dict(...)` entries in the `PRODUCTS`
list, and change its values for the new product — most importantly:

- `slug` — used for its URL (`products/<slug>.html`) and its fit-chart file name.
- `category` — must match one of the slugs in `CATEGORIES` (`jackets`, `pants`,
  `base-layers`, `mid-layers`, `backpacks`). This decides which category page it
  appears on and which fit-chart axes it uses.
- `gender` — `"mens"` or `"womens"`. Decides which tab it appears under on its
  category page.
- `activity_tags` — a list like `["Ski"]`, shown as small pills on its card and
  product page. Not a category — just a label.
- `radar_scores` — five 1–5 numbers matching that category's `AXIS_SETS` order.

Then run:

```
python3 tools/build_products.py
```

This regenerates every product page, every category page, every fit-chart SVG, and
the category-tile grid on `index.html` — it's safe to re-run any time. If the new
product is the first one in a category that was previously empty, that category's
"Coming soon" tile on `index.html` automatically turns into a real link.

## Adding a whole new category later

Add an entry to the `CATEGORIES` list (slug, label, blurb) and, if it needs its own
fit-chart axes, an entry in `AXIS_SETS` keyed by that same slug (5 axis names). If you
want a quick-compare table on that category's page, add an entry to `COMPARE_HEADERS`
too and give each of that category's products a `compare` dict with matching keys.
Then add products with that `category` value as above.

## Deploy to GitHub Pages

These steps assume a free GitHub account and the `gh` CLI (or just git + the GitHub
website — either works).

1. **Create the account** (skip if you already have one): go to https://github.com/signup
   and sign up with an email address.

2. **Create a new repository** — e.g. named `haglofs-shibuya-ski-guide`. Easiest via the
   GitHub website: click "+" → "New repository" → give it a name → "Create repository"
   (leave it empty, no README/license, since we already have our own files).

3. **Push these files to it.** From inside this `ski-series/` folder:
   ```
   git init
   git add .
   git commit -m "Initial ski series product guide"
   git branch -M main
   git remote add origin https://github.com/<your-username>/haglofs-shibuya-ski-guide.git
   git push -u origin main
   ```
   (Replace `<your-username>` and the repo name with the real ones. If `git` asks for
   credentials, use a GitHub personal access token as the password, or sign in via the
   `gh` CLI first with `gh auth login`.)

4. **Enable GitHub Pages:** on the repository's GitHub page, go to
   Settings → Pages → under "Build and deployment", set Source to
   "Deploy from a branch", Branch to `main` / `/ (root)`, then Save.

5. **Wait ~1 minute**, then the site will be live at:
   ```
   https://<your-username>.github.io/haglofs-shibuya-ski-guide/
   ```
   Each product page's QR code should point to, e.g.:
   ```
   https://<your-username>.github.io/haglofs-shibuya-ski-guide/products/vassi-gtx-pro-ii.html
   ```

6. **This repository should be public** (GitHub Pages on a free account requires a public
   repo). There's no login/customer data involved, so this is fine — but worth knowing,
   since anyone could technically find the repo on GitHub too (not just via the QR code).

## Generating the QR codes

Once the live URL for each product page is known (step 5 above), a QR code can be
generated for each with any QR generator, or with Python:

```python
import qrcode
qrcode.make("https://<your-username>.github.io/haglofs-shibuya-ski-guide/products/vassi-gtx-pro-ii.html").save("vassi-gtx-pro-ii-qr.png")
```

Repeat for all 5 product URLs. Print each QR code and place it next to its jacket in store.
