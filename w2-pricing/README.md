# W2 — Chupps Competitive Pricing Intelligence

Workstream 2 of the Easy Spirit Enterprises (Chupps) diligence. Tests the
"₹600–2,000 mid-premium open-footwear white space" thesis from the Jul-17-2026
investment screen with scraped, timestamped, source-linked price data.

## Deliverables

| File | Content |
|---|---|
| `data/brands.csv` | Indian open-footwear brand universe (≥60 brands, tier-classified) |
| `data/skus/{brand}.csv` | Per-brand SKU price lists |
| `data/master_skus.csv` | All SKUs across all brands / sources — the single source of truth |
| `outputs/comparison_matrix.xlsx` | 5-tab workbook: product matchup / price ladders / discount depth / demand proxy / sources |
| `outputs/price_ladders.csv` | Per brand × silhouette price distribution stats |
| `outputs/discount_tracker.csv` | MRP vs SP by brand (weekly-refresh format) |
| `outputs/W2_findings_memo.md` | ~2-page synthesis answering the six screen questions |
| `logs/progress.md` | Run log: what's done, what was blocked, decisions, next steps |

## Data channels (in preferred order)

1. **Shopify D2C `/products.json`** — cleanest source, exposes MRP via
   `compare_at_price`. Most Indian D2C footwear brands (Chupps, Neeman's,
   Solethreads, Yoho, Bahamas.co.in) run on Shopify.
2. **Myntra** — `application/ld+json` on PDPs; `window.__myx` state blob on
   listing pages carries brand facets and SKU cards.
3. **Amazon.in** — buy-box price scraped from PDP DOM; flag third-party seller.
4. **Ajio** — Next.js hydration blob (`__NEXT_DATA__`) on PDPs.
5. **Flipkart** — preloaded-state JSON on PDPs.
6. **Tata CLiQ / Nykaa Fashion** — used only where a brand has no marketplace
   presence on the top four.

## How to run

```bash
# Install
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Phase 1 — brand universe (marketplace facet mining)
python scripts/enumerate_brands.py --output data/brands.csv

# Phase 2 — per-brand SKU capture (idempotent; resumes from progress.md)
python scripts/run.py --brands data/brands.csv --checkpoint logs/progress.md

# Phase 3 — compile deliverables from master_skus.csv
python scripts/compile_matrix.py \
  --skus data/master_skus.csv \
  --anchor-brand chupps \
  --out-xlsx outputs/comparison_matrix.xlsx \
  --out-ladders outputs/price_ladders.csv \
  --out-discounts outputs/discount_tracker.csv
```

## Ground rules

- **Public data only.** No auth, no CAPTCHA bypass, no private APIs.
- **Rate limit:** 2–5 s per request per domain; exponential backoff on 429/403;
  randomized UA; no parallel hammering of one host.
- **Prefer structured data over HTML.** Shopify `/products.json` → `ld+json` →
  `__NEXT_DATA__` → HTML regex, in that order.
- **Checkpoint constantly.** Every brand appended to `data/skus/{brand}.csv`
  immediately; `logs/progress.md` updated per brand × source. Resume-safe.
- **Raw evidence.** Every brand × source drops a raw JSON/HTML snapshot into
  `data/raw/{source}/{brand}/` so any final-table price is traceable.
- **No fabrication.** A blocked source is logged and skipped; a fabricated
  number is a defect. Rows with unverified prices carry `MUST_VERIFY_LIVE=y`.

## Environment note

This pipeline was scaffolded in a network-restricted execution environment
that blocks direct HTTPS to Indian e-commerce hosts (CONNECT-tunnel 403 on
chupps.com, myntra.com, amazon.in, ajio.com, flipkart.com, crocs.in, and
every D2C domain tested). The scripts are complete, tested-runnable code — but
the actual scrape must be executed from an unblocked network. See
`logs/progress.md` for the full incident log.

Where possible, `data/brands.csv` and `data/master_skus.csv` have been
pre-populated using WebSearch snippets (which route through a different
egress and did return usable price data). Every such row is tagged
`source_channel=websearch_snippet` and `MUST_VERIFY_LIVE=y` so the deal team
can distinguish them from live-scraped rows on a clean re-run.

## Per-SKU schema (`master_skus.csv`)

```
brand              — canonical brand name (matches brands.csv)
product_name       — full title as shown on source
style_id           — vendor SKU / style code (may be blank)
silhouette         — clog | slide | vstrap | flipflop | sandal | floater | recovery
gender             — M | W | Kids | Unisex
mrp                — INR
selling_price      — INR (buy-box on Amazon; page-shown on others)
discount_pct       — computed
source             — d2c | myntra | ajio | amazon | flipkart | tatacliq | nykaa
source_channel     — scraper | ld_json | products_json | websearch_snippet
url                — canonical PDP / listing URL
rating             — 1–5 or blank
rating_count       — int or blank
sizes_listed       — semi-colon-separated
material_claims    — free text; vegan / EVA / rubber / PU / Croslite / etc.
badge_notes        — bestseller / sponsored / IPL merch / new arrival / EOSS
capture_ts         — ISO-8601 UTC
must_verify_live   — y|n
notes              — free text
```

## Refresh cadence

Runs are idempotent by `(brand, style_id, source)`. Weekly refresh cadence
recommended for the discount tracker; monthly for the ladders.
