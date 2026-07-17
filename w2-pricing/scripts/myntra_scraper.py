"""Myntra scraper.

Two extraction paths:
  1. Listing pages (e.g. /clogs, /sliders) carry a `window.__myx.pdpData`-style
     JSON blob with SKU cards — brand, product name, MRP, selling price,
     rating/review count. Use this to sweep by silhouette.
  2. PDPs embed `application/ld+json` (schema.org Product) with `offers`. Used
     for spot-verification.

Extract the brand-filter facets from the listing HTML to build the brand
universe (Phase 1). Facet nodes look like:
    <li class="brand-list"><label>...<span>Brand Name</span><span>(N)</span>...
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterator

from bs4 import BeautifulSoup  # type: ignore

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    SkuRow, dump_raw, log_progress, make_session, parse_inr,
    polite_sleep, write_rows,
)

MYNTRA_BASE = "https://www.myntra.com"

# Silhouette → Myntra listing paths (verified July 2026).
LISTING_PATHS = {
    "clog":     ["/clogs", "/men-clogs", "/women-clogs"],
    "slide":    ["/sliders", "/men-sliders", "/women-sliders"],
    "flipflop": ["/flip-flops", "/men-flip-flops", "/women-flip-flops"],
    "sandal":   ["/sandals", "/men-sandals", "/women-sandals"],
    "vstrap":   ["/v-strap-sandals", "/men-v-strap"],
    "floater":  ["/floaters", "/men-floaters"],
}


# --- Listing extraction ------------------------------------------------------
_STATE_RX = re.compile(r"window\.__myx\s*=\s*(\{.*?\});\s*window", re.S)


def _extract_state(html: str) -> dict:
    m = _STATE_RX.search(html)
    if not m:
        return {}
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError:
        return {}


def fetch_listing_page(session, path: str, page: int = 1) -> tuple[str, dict]:
    """Fetch a Myntra listing page and return (raw_html, extracted_state)."""
    url = f"{MYNTRA_BASE}{path}?p={page}"
    r = session.get(url, timeout=25)
    r.raise_for_status()
    return r.text, _extract_state(r.text)


def parse_brand_facets(state: dict) -> list[tuple[str, int]]:
    """Return [(brand_name, listing_count)] from a listing page state blob."""
    filters = (state.get("plp") or {}).get("filters") or []
    for f in filters:
        if (f.get("type") or "").lower() in ("brand", "brands"):
            return [(v.get("value") or v.get("displayName") or "", int(v.get("count") or 0))
                    for v in (f.get("values") or [])]
    return []


def parse_listing_cards(state: dict) -> list[dict]:
    """Return per-product cards: brand, name, MRP, discountedPrice, rating…"""
    products = (state.get("plp") or {}).get("products") or []
    out: list[dict] = []
    for p in products:
        out.append({
            "brand": p.get("brand") or "",
            "productName": p.get("productName") or "",
            "styleId": str(p.get("styleId") or p.get("id") or ""),
            "mrp": parse_inr(str(p.get("mrp") or "")),
            "sellingPrice": parse_inr(str(p.get("discountedPrice") or p.get("price") or "")),
            "rating": p.get("rating"),
            "ratingCount": p.get("ratingCount"),
            "url": f"{MYNTRA_BASE}/{p.get('landingPageUrl') or ''}",
            "sizes": ";".join(p.get("sizes") or []),
            "additionalInfo": p.get("additionalInfo") or "",
        })
    return out


# --- Runner ------------------------------------------------------------------
def scrape_silhouette(session, silhouette: str, max_pages: int = 8) -> tuple[list[tuple[str, int]], list[dict]]:
    """Return (brand_facets, listing_cards) for one silhouette across paths."""
    all_brands: dict[str, int] = {}
    all_cards: list[dict] = []
    for path in LISTING_PATHS.get(silhouette, []):
        for page in range(1, max_pages + 1):
            try:
                html, state = fetch_listing_page(session, path, page)
            except Exception:
                break
            if not state:
                break
            for name, cnt in parse_brand_facets(state):
                if name:
                    all_brands[name] = max(all_brands.get(name, 0), cnt)
            cards = parse_listing_cards(state)
            if not cards:
                break
            for c in cards:
                c["_silhouette"] = silhouette
                c["_path"] = path
                all_cards.append(c)
            polite_sleep()
    return sorted(all_brands.items(), key=lambda x: -x[1]), all_cards


def cards_to_rows(cards: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for c in cards:
        row = SkuRow(
            brand=c["brand"],
            product_name=c["productName"],
            style_id=c["styleId"],
            silhouette=c["_silhouette"],
            mrp=c["mrp"],
            selling_price=c["sellingPrice"],
            source="myntra",
            source_channel="scraper",
            url=c["url"],
            rating=c.get("rating"),
            rating_count=c.get("ratingCount"),
            sizes_listed=c.get("sizes", ""),
            badge_notes=c.get("additionalInfo", ""),
        ).finalize()
        rows.append(row)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--silhouettes", nargs="+", default=list(LISTING_PATHS.keys()))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--brand-facets-out", default=None)
    args = ap.parse_args()
    session = make_session()
    all_facets: dict[str, dict[str, int]] = {}
    for silhouette in args.silhouettes:
        facets, cards = scrape_silhouette(session, silhouette)
        all_facets[silhouette] = dict(facets)
        rows = cards_to_rows(cards)
        # Bucket rows by brand into per-brand CSVs.
        by_brand: dict[str, list[dict]] = {}
        for r in rows:
            by_brand.setdefault(r["brand"].lower(), []).append(r)
        for brand, brand_rows in by_brand.items():
            write_rows(Path(args.out_dir) / "data" / "skus" / f"{brand}.csv", brand_rows)
        write_rows(Path(args.out_dir) / "data" / "master_skus.csv", rows)
        log_progress(args.out_dir, f"myntra {silhouette}: {len(rows)} SKUs, {len(facets)} brand facets")
    if args.brand_facets_out:
        Path(args.brand_facets_out).write_text(json.dumps(all_facets, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
