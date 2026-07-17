"""Amazon.in scraper (buy-box price; third-party seller flagged).

Listing pages: /s?k={query}&i=shoes — extract product cards from HTML.
PDPs: extract price from #corePrice_desktop / #priceblock_ourprice /
      #apex_desktop, MRP from data-a-strike / span.a-price.a-text-price.

Amazon aggressively bot-checks — respect delays, rotate UA, expect blocks.
On block, log and switch to the next brand/query.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import quote_plus

from bs4 import BeautifulSoup  # type: ignore

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    SkuRow, dump_raw, log_progress, make_session, parse_inr,
    polite_sleep, write_rows,
)

AMAZON_BASE = "https://www.amazon.in"


def search(session, query: str, silhouette: str, max_pages: int = 3) -> list[dict]:
    out: list[dict] = []
    for page in range(1, max_pages + 1):
        url = f"{AMAZON_BASE}/s?k={quote_plus(query)}&i=shoes&page={page}"
        try:
            r = session.get(url, timeout=25)
        except Exception:
            break
        if r.status_code != 200 or "captcha" in r.text.lower()[:2000]:
            break
        soup = BeautifulSoup(r.text, "lxml")
        cards = soup.select("div[data-component-type='s-search-result']")
        if not cards:
            break
        for c in cards:
            asin = c.get("data-asin", "")
            title_el = c.select_one("h2 span")
            price_whole = c.select_one("span.a-price-whole")
            mrp_el = c.select_one("span.a-price.a-text-price span.a-offscreen")
            rating_el = c.select_one("span.a-icon-alt")
            reviews_el = c.select_one("span.a-size-base.s-underline-text")
            brand_el = c.select_one("h5 span, .a-row .a-size-base-plus")
            url_a = c.select_one("h2 a")
            out.append({
                "asin": asin,
                "title": (title_el.get_text(strip=True) if title_el else "") or "",
                "brand_guess": (brand_el.get_text(strip=True) if brand_el else ""),
                "selling_price": parse_inr(price_whole.get_text() if price_whole else ""),
                "mrp": parse_inr(mrp_el.get_text() if mrp_el else ""),
                "rating": _first_float(rating_el.get_text() if rating_el else ""),
                "rating_count": _first_int(reviews_el.get_text() if reviews_el else ""),
                "url": AMAZON_BASE + url_a["href"] if url_a and url_a.has_attr("href") else "",
                "silhouette": silhouette,
                "sponsored": "sponsored" in (c.get_text(" ") or "").lower(),
            })
        polite_sleep()
    return out


def _first_float(s: str) -> float | None:
    m = re.search(r"(\d+\.?\d*)", s or "")
    return float(m.group(1)) if m else None


def _first_int(s: str) -> int | None:
    m = re.search(r"([0-9,]+)", s or "")
    return int(m.group(1).replace(",", "")) if m else None


def cards_to_rows(brand: str, cards: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for c in cards:
        row = SkuRow(
            brand=brand,
            product_name=c["title"],
            style_id=c["asin"],
            silhouette=c["silhouette"],
            mrp=c.get("mrp") or c.get("selling_price"),
            selling_price=c.get("selling_price"),
            source="amazon",
            source_channel="scraper",
            url=c["url"],
            rating=c.get("rating"),
            rating_count=c.get("rating_count"),
            badge_notes="sponsored" if c.get("sponsored") else "",
        ).finalize()
        rows.append(row)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--brand", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--silhouettes", nargs="+",
                    default=["clog", "slide", "flipflop", "sandal"])
    args = ap.parse_args()
    session = make_session()
    total = 0
    for silhouette in args.silhouettes:
        cards = search(session, f"{args.brand} {silhouette}", silhouette)
        rows = cards_to_rows(args.brand, cards)
        out = Path(args.out_dir) / "data" / "skus" / f"{args.brand.lower()}.csv"
        write_rows(out, rows)
        write_rows(Path(args.out_dir) / "data" / "master_skus.csv", rows)
        log_progress(args.out_dir, f"amazon {args.brand} {silhouette}: {len(rows)} SKUs")
        total += len(rows)
    print(f"{args.brand}: {total} rows")


if __name__ == "__main__":
    main()
