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

## Change history (condensed 2026-11-30)

The product copy, specs, and prices were originally sourced from the UPLND
online store (https://uplnd.com) and from Haglöfs' own product pages, since
that was the reference 建部さん provided; most of it has since been checked
against in-store tags and real photos. The full round-by-round research log
(sourcing URLs, verification-screenshot lists, etc.) was trimmed from this
file on 2026-11-30 to keep it light for whichever Claude Code session reads
it next — only outcomes that still matter for future edits are kept below.
Ask if the detail behind any item is needed; the live facts themselves are
what's in `tools/build_products.py`.

**Confirmed / resolved, no action needed:**
- Prices, Alper Proof colorways, Latnja GTX Insulated full specs, and Vassi
  GTX Pro II colorway — all confirmed against in-store tags.
- bluesign® / PFAS-free DWR claims removed site-wide (already on physical
  in-store tags, no need to duplicate online).
- Currency: no fixed exchange rate shown; each page suggests the customer
  look up their own conversion instead.
- Accepted payment methods listed at the bottom of the index page.
- Tax-free shopping notice added, reflecting Japan's 2026-11-01 tax-free
  system reform (refund claimed at the airport, not at checkout).
- "Which jacket fits your trip?" fit charts added on the index page and
  every product page; scores were adjusted over several rounds by 建部さん.
- Standing site-wide rules: sizes `S–XL` for men's, `XS–L` for women's;
  Japanese product names removed from customer-facing pages (the data is
  kept internally, unused, in case it's wanted again); a stock-availability
  note and a sticky "ask staff" bar on every product page; all copy written
  in the Agent's own words rather than copied from source material, for
  copyright safety.

**Site structure (current shape):**
- `index.html` → category tiles: Ski, Jackets, Pants, Base Layers, Mid
  Layers, Backpacks & Bags.
- **Ski** is a cross-cutting view of every ski-tagged jacket/pant, split
  into `ski-jackets.html` / `ski-pants.html`. The plain Jackets/Pants
  category pages exclude ski-tagged items, so they only show genuinely
  non-ski products.
- **Jackets** has 3 non-ski rooms under `JACKET_SUBCATEGORIES`:
  **Insulation** (down/synthetic jackets, including hoods), **Vests &
  Layers** (vests + the Fram Mimic liner), and **Casual** (Rosson Down
  Hood/Parka, Salix Proof Mimic Parka — relaxed everyday pieces; renamed
  from "Parkas" on 2026-11-30 after Nallo Touring Down Hood moved into
  Insulation, since functionally it's an 800 FP down piece like Spitz/ROC
  Flash, not a casual parka).
- Each non-ski jacket room has a DOWN/SYNTHETIC corner badge
  (`fill_type_badge()`) and, where applicable, a full insulation-education
  section per product (`insulation_section_html()`), plus a short
  comparison table at the room level. This explainer is deliberately
  repeated in full on every product page rather than centralized, since QR
  codes link straight to each product's own page — don't deduplicate it
  without checking with 建部さん first.
- Every product page's size chart, price, and weight is sourced from
  `uplnd.com/products/<model number>`'s "素材／実寸" tab where available;
  one exception, Mimic Alert Vest (men's), only has a size-S row published
  there, shown honestly with the other sizes left for in-store fitting.

**Known open items / things to flag to 建部さん:**
- One Haglöfs color code, `5YJ`, couldn't be matched to an official color
  name — shown plainly as "Grey" on ROC Flash Down Hood, Fram Mimic Jacket,
  and Salix Proof Mimic Parka (men's). One-line fix if she can read the
  name off the garment tag.
- Latnja GTX Insulated Pant's weight (632g) and cm size chart are still
  unconfirmed against the in-store tag.

**2026-11-30, later the same day — wording pass + this changelog trimmed.**
建部さん pointed out that several of my own notes had leaked into the
customer-facing copy — things like "(per uplnd.com)" source citations in
weight fields, "not listed online" framing on Mimic Alert Vest's size
chart, and a research-style "Note: Haglöfs' current catalog lists this
style as..." aside on Salix Proof Mimic Parka Women — all of which read as
information addressed to her rather than retail copy for customers. Fixed:
- Mimic Alert Vest (men's) `size_note` rewritten to show the S-size figures
  plainly and invite customers to try other sizes on in store, with no
  mention of online publishing status.
- Removed "(per uplnd.com)" / "(per haglofs.com)" source citations from the
  weight fields on Rosson Down Hood (men's + women's) and Rosson Down Parka
  Women, restoring the "(women's size M)"-style qualifier where one was
  dropped.
- Removed "— exact fabric weight not listed online" from Fram Mimic
  Jacket's (men's + women's) Shell & lining row.
- Reworded Salix Proof Mimic Parka Women's "II" naming aside into a plain
  product-copy sentence.
- Spitz Down Hood (men's) — found via a full-file scan that this was the
  one in-scope product missed from the size-chart/price research pass
  earlier the same day — fetched real data from uplnd.com (style 607459)
  and filled in its price (¥58,300), weight (654g, men's L), and full S–XXL
  size chart, removing its placeholder "ask staff" / EU-reference-price
  copy.
- 建部さん also flagged that repeated edits were taking a long time to
  generate and asked for unneeded detail to be trimmed. This changelog
  (previously ~990 lines of round-by-round research notes) was condensed
  into the "Change history" section above — same facts, far less text —
  since this file is read in full by whichever Claude Code session works
  on the site next.
- Verified via `ast.parse`, a full rebuild (no errors), the tag-balance and
  image/internal-link checks (54 HTML files, 0 tag errors, 786 references,
  0 missing), and Playwright screenshots of Mimic Alert Vest, Spitz Down
  Hood, Rosson Down Hood (men's + women's), Salix Proof Mimic Parka Women,
  and Fram Mimic Jacket — all confirmed correct.

**2026-11-30, later still — added a "Shell" room under Jackets, plus a new
top-level split.** 建部さん asked for an intermediate tier between the
Jackets tile and its rooms: clicking Jackets now shows 2 tiles, "Insulation"
and "Shell" (her choice, confirmed via a question: keep the inner room also
named "Insulation" rather than rename it). Clicking "Insulation" leads to
the original 3-room page (Insulation / Vests & Layers / Casual), which moved
from `category/jackets.html` to `category/jackets-insulation-hub.html`;
`category/jackets.html` is now the new outer 2-tile hub. Clicking "Shell"
leads to a new flat room, `category/jackets-shell.html`, with 10 new
products (5 styles × men's/women's) — a new `shell` subcategory value and a
new Waterproofing/Breathability/Packability/Wind resistance/Mobility fit-
chart axis set, since these aren't insulated pieces. `build_hub_page()` and
`HUB_TEMPLATE` were generalized to take a `back_href`/`back_label` (were
hardcoded to "All categories"), and the product-page back-link/compare-
scope lookup now checks `ALL_JACKET_ROOM_SUBCATEGORIES` (all 4 rooms)
instead of just the original 3, so Shell products scope correctly too.

The 10 new products — colors deliberately limited to exactly what's
photographed in store, not the full online catalog:
- **Airak GTX** (607609/607614, ¥68,200) — GORE-TEX 3L, 290g/280g, 28,000mm/RET13. Colors: True Black + Chlorophyll Green (men's); True Black (women's).
- **Airak 2.5L** (607610/607615, ¥36,960) — PERTEX Shield Revolve 2.5L, 20,000mm. Colors: True Black, Tarn Blue, Oak Brown, Tech Red, Chlorophyll Green, Purple Fog (men's); True Black (women's).
- **Astral** (607593/607563, ¥64,900) — GORE-TEX 2L with a ski-pass pocket, 590g/500g, 28,000mm/RET20 (men's). Colors: True Black, Tarn Blue, Teak Brown (men's); True Black (women's).
- **Breeze** (607680/607681, ¥31,900) — PROOF 2L everyday rain shell, 623g/529g, 15,000mm. Colors: True Black + Tarn Blue (men's); True Black (women's).
- **Spitz GTX Pro II** (608570/608571, ¥110,000) — top-tier GORE-TEX PRO 3L mountaineering shell, 520g/460g, 28,000mm/RET13.5 (men's). Colors: True Black + Stone Brick/Magnetit (men's); Dew Green/Chlorophyll Green (women's).

- Verified via `ast.parse`, a full rebuild (no errors, 66 HTML files
  written), a tag-balance + internal-link checker (0 errors), and
  Playwright screenshots of the new Jackets hub, the Insulation sub-hub,
  the Shell room (Men's + Women's tabs), and 4 of the 10 new product pages
  — all confirmed correct, including back-links and the Shell-scoped
  compare table.

**2026-11-30, same day — 建部さん confirmed the 3 open items above:**
- Astral's `4LA` = **Teak Brown**, confirmed correct as published.
- Airak 2.5L men's weight = **350g** (size L), confirmed — the earlier
  conflicting 250g figure was wrong.
- Spitz GTX Pro II Women's (608571) real cm size chart supplied (from her
  own uplnd.com screenshot, XS–L: chest/waist width/hem width/body
  length/sleeve length) and built into the size table; also confirmed the
  face fabric as 70D 100% recycled polyamide, matching the men's style.
  Price (¥110,000, carried over from men's) is still unconfirmed for this
  specific SKU — the only item still open from this round.

**2026-12-04 — flattened the Insulation side of Jackets back to 1 room.**
While preparing in-store shelf QR codes (one QR per section, pointing at a
page that compares that section's whole lineup), 建部さん noticed the
3-tile intermediate hub added on 2026-11-30 (Insulation / Vests & Layers /
Casual) broke that idea: there was no longer one single page that compared
the whole Insulation lineup, only 3 separate ones. Her original plan never
called for that extra tier at all, so instead of patching around it with a
4th "compare all" page, the 3-room hub was removed and Insulation became
one flat room — exactly like Shell — showing all 22 products (down/
synthetic jackets, vests, layers and casual pieces) together with one
Men's/Women's-tabbed quick-compare table.

What changed in `build_products.py`:
- `JACKET_SUBCATEGORIES` (3 entries) + `JACKETS_SHELL_SUBCATEGORIES` (1
  entry) + the separate inner-hub machinery are gone, replaced by one list,
  `ALL_JACKET_ROOM_SUBCATEGORIES` (2 entries: Insulation, Shell), each a
  flat room one click under the Jackets hub. `JACKETS_TOP_LEVEL` (the
  Jackets hub's 2 tiles) now links "Insulation" straight to
  `jackets-insulation.html` — no more `jackets-insulation-hub.html`.
- A room's `subcategory_value` (one string) became `subcategory_values` (a
  set) so Insulation's entry can match all 3 of its products' underlying
  `insulated`/`vest-layer`/`parka` subcategory tags — individual product
  dicts were NOT renamed, only the room-lookup logic in
  `build_product_page()` changed (membership test, not equality).
- `build_jacket_subpage()` / `build_jackets_shell_subpage()` merged into
  one `build_jacket_room_subpage()` (both rooms now sit at the same depth,
  so both use the same back-link: `jackets.html` / "Jackets").
- The 3 old intro-comparison blurbs (`DOWN_VS_SYNTHETIC_INTRO_HTML` /
  `VESTS_LAYERS_INTRO_HTML` / `PARKAS_INTRO_HTML`) became one
  `INSULATION_ROOM_INTRO_HTML`, folding both rooms' extra notes (Fram
  Mimic Jacket being a liner, Salix Proof Mimic Parka being fully
  waterproof) into a single paragraph.
- Stale generated files from the previous round
  (`category/jackets-insulation-hub.html`, `category/jackets-vests-
  layers.html`, `category/jackets-parkas.html`) were deleted — the script
  doesn't clean up files it no longer generates on its own.
- Verified via `ast.parse`, a full rebuild (63 HTML files, down from 66 —
  3 stale room/hub pages gone), the tag-balance + link checker (0 errors),
  and Playwright screenshots of the Jackets hub (now 2 tiles: Insulation
  22 styles / Shell 10 styles), the flattened Insulation room (all 11
  men's products + 1 compare table on one page), and a product page
  (Spitz Down Hood) confirming its back-link and "compare with" section
  correctly span all 22 Insulation-room products, not just its old
  sub-room.
- Also confirmed live on GitHub Pages (via the browser, once 建部さん's
  computer was linked) that the previous round's Shell category push was
  live and correct before starting this change.

**2026-12-04, same day — generated the in-store QR POP cards.**
13 printable cards, as 2 kinds (per 建部さん: tag QRs go on each product's
price tag with the product name printed for clarity; shelf QRs go on the
shelf and link to that section's full compare page):
- **10 tag cards** (70mm × 100mm), one per Shell product (Airak GTX,
  Airak 2.5L, Astral, Breeze, Spitz GTX Pro II — Men's + Women's each),
  each showing the product name, style number, price, and a QR code to
  that product's own page (`products/<slug>.html`).
- **3 shelf cards** (100mm × 150mm): Ski · Jackets (→
  `category/ski-jackets.html`, 10 styles), Ski · Pants (→
  `category/ski-pants.html`, 10 styles), and Jackets · Insulation (→
  `category/jackets-insulation.html`, 22 styles — the flattened room from
  earlier today). Shell's shelf card is intentionally not made yet —
  建部さん asked to hold off on it for now.

Built with a one-off script (`qrcode` + `PIL`), not part of
`build_products.py` since these are print assets, not site pages.
Delivered as a single combined PDF (one card per page, ready to print)
plus a zip of the individual PNGs. Every QR code was decoded back
programmatically (OpenCV) to confirm it resolves to the exact intended
URL before delivery — all 13 matched.

**Depends on the 2026-12-04 flattening push above being live:** the
Insulation shelf card's QR points at `jackets-insulation.html` (the new
flat room). If that round's zip hasn't been extracted/committed/pushed
to GitHub yet, that URL isn't live on GitHub Pages yet — confirm it's
been pushed before printing/placing that card.

**2026-12-04, same day — added Shell's shelf card, split every shelf card
by gender.** 建部さん asked to make Shell's shelf card after all, and to
split every shelf card (not just Shell) into separate Men's / Women's
versions, since each compare page's Men's/Women's switch is a CSS-only
radio-button tab that always opens on Men's (no JS on this site, so there
is no way to deep-link straight to the Women's tab). Now **18 cards**
total:
- 10 tag cards (unchanged).
- **8 shelf cards** — one Men's + one Women's card for each of Ski ·
  Jackets (5/5 styles), Ski · Pants (5/5), Jackets · Insulation (11/11),
  and the new Jackets · Shell (5/5). Each card's style count is read from
  that gender's own `<div class="gender-panel">` block in the built HTML
  (counting `radar-row-card` only inside that panel), not a combined
  total. The Women's card adds a line — "This guide opens on Men's — tap
  'Women's' at the top" — since scanning it still lands on the Men's tab
  by default; the Men's card instead says "This guide opens on the Men's
  tab" (parallel wording, same card height, same font sizes).
- Shelf card height grew from 150mm to 168mm to fit the title's gender
  suffix (can wrap to 2 lines, e.g. "Jackets · Insulation — Women's") and
  the extra tab-hint line without crowding.

Delivered in 3 forms again: a 18-page print PDF, a zip of the 18 raster
PNGs, and a zip of 18 vector SVGs + an 18-page vector PDF (for opening and
editing in Illustrator — true `.ai` can only be saved by Illustrator
itself, so SVG/PDF is what's handed over; "Save As" → Illustrator format
from there keeps it fully editable). Every one of the 18 QR codes was
re-verified pixel-for-pixel against its source module matrix (not just
decoded) before delivery — 0 mismatches.

Also fixed wording the same day: the shelf card's footer originally said
"Ask any staff member for help **in English**" — 建部さん pointed out this
promises English-speaking staff, which contradicts the reason this guide
exists (most staff can't give an English explanation). Changed to "Any
staff member can help you use this guide" (offering help operating the
QR guide itself, not a promise of spoken English).

**2026-12-04, same day — shelf QR codes now deep-link straight to the
correct gender's tab.** 建部さん scanned the new Jackets · Insulation
Women's shelf card and got the Men's view instead (screenshot attached)
— the card said "Women's" but the compare page itself always opened on
Men's, since the gender switch was a plain `checked` HTML attribute
hardcoded onto the Men's radio, with no way for a URL to pick the other
one.

Fixed properly rather than just warning about it in the card text (the
"tap 'Women's' at the top" line added earlier today is now removed —
it's no longer needed):
- `tools/build_products.py` — `CATEGORY_TEMPLATE` and `SUBPAGE_TEMPLATE`
  no longer hardcode `checked` on the Men's radio. Two tiny invisible
  anchors (`<span id="gender-jump-{slug}-mens">` /
  `-womens">`) were added at the very top of `<body>`, before the
  header — these, not the radio inputs themselves, are what a URL
  `#fragment` targets.
- `assets/style.css` — the gender-tabs CSS now has 3 priority tiers: (1)
  `:checked` always wins once the visitor taps a tab — this is what
  keeps the tabs a normal two-way toggle even after landing via a deep
  link; (2) with nothing tapped yet, `:target` on the matching jump
  anchor (via a `:has()` lookup, not a sibling selector, which is why the
  anchors can sit up at the top of `<body>` instead of next to the
  radios) opens that gender first; (3) nothing tapped and no matching
  fragment — Men's, same as before. Targeting the invisible top-of-page
  anchors (instead of the radio inputs, which sit further down next to
  the tab pills) is what stops the browser's default "scroll to
  `:target`" behavior from jumping the page down past the title on
  first view — confirmed scrollY stays 0 in all cases. A
  `@supports not selector(:has(a))` fallback keeps the exact old
  behavior (Men's default, click-to-toggle, no deep link) for any
  browser without `:has()` support — `:has()` itself has shipped in
  every major browser since 2023, so this is a safety net, not the
  expected path.
- Every shelf QR's target URL now ends with
  `#gender-jump-<slug>-mens` or `-womens` to match.

Verified with Playwright across all 4 shelf pages (Ski · Jackets, Ski ·
Pants, Jackets · Insulation, Jackets · Shell) × 3 load cases each (no
fragment, `#...-mens`, `#...-womens`): correct panel shown, correct tab
pill highlighted, `window.scrollY === 0` in every case, and — critically
— tapping the *other* tab after landing via a deep link still switches
normally (no stuck state). All 18 shelf-card QR codes were regenerated
with the new URLs and re-verified pixel-for-pixel against their encoded
module matrix (0 mismatches), in both the raster and vector/Illustrator
deliverables.

**This round's site zip must be deployed before printing/placing the
women's shelf cards** — until it's live, those QR codes' `#...-womens`
fragment has no matching anchor on the currently-live pages and will
just silently land on Men's (today's exact bug, just without even the
tap-to-switch hint, since that hint text was also removed from the
cards). Deploy, then re-check a women's shelf card against the live
site before printing.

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
