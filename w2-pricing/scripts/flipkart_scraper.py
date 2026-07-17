"""Flipkart scraper.

Listing pages: /search?q={query}&sid=osp — HTML cards.
PDPs: preloaded-state JSON in `<script>window.__PRELOADED_STATE__=...`.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote_plus

from bs4 import BeautifulSoup  # type: ignore

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    SkuRow, log_progress, make_session, parse_inr, polite_sleep, write_rows,
)

FLIPKART_BASE = "https://www.flipkart.com"


def search(session, query: str, silhouette: str, max_pages: int = 3) -> list[dict]:
    out: list[dict] = []
    for page in range(1, max_pages + 1):
        url = f"{FLIPKART_BASE}/search?q={quote_plus(query)}&sid=osp&page={page}"
        try:
            r = session.get(url, timeout=25)
        except Exception:
            break
        if r.status_code != 200:
            break
        soup = BeautifulSoup(r.text, "lxml")
        # Flipkart card classes change; use two selectors.
        cards = soup.select("div[data-id]") or soup.select("._1AtVbE")
        if not cards:
            break
        for c in cards:
            title_el = c.select_one("a.IRpwTa, div._4rR01T, a.s1Q9rs")
            price_el = c.select_one("div._30jeq3")
            mrp_el = c.select_one("div._3I9_wc")
            disc_el = c.select_one("div._3Ay6Sb, div.VGWI6T")
            rating_el = c.select_one("div._3LWZlK")
            reviews_el = c.select_one("span._2_R_DZ, span._13vcmD")
            a = c.select_one("a")
            url_href = FLIPKART_BASE + a["href"] if a and a.has_attr("href") else ""
            out.append({
                "id": c.get("data-id", ""),
                "title": title_el.get_text(strip=True) if title_el else "",
                "selling_price": parse_inr(price_el.get_text() if price_el else ""),
                "mrp": parse_inr(mrp_el.get_text() if mrp_el else ""),
                "rating": _first_float(rating_el.get_text() if rating_el else ""),
                "rating_count": _first_int(reviews_el.get_text() if reviews_el else ""),
                "url": url_href,
                "silhouette": silhouette,
                "badge": disc_el.get_text(strip=True) if disc_el else "",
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
            style_id=c["id"],
            silhouette=c["silhouette"],
            mrp=c.get("mrp") or c.get("selling_price"),
            selling_price=c.get("selling_price"),
            source="flipkart",
            source_channel="scraper",
            url=c["url"],
            rating=c.get("rating"),
            rating_count=c.get("rating_count"),
            badge_notes=c.get("badge", ""),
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
    for s in args.silhouettes:
        cards = search(session, f"{args.brand} {s}", s)
        rows = cards_to_rows(args.brand, cards)
        out = Path(args.out_dir) / "data" / "skus" / f"{args.brand.lower()}.csv"
        write_rows(out, rows)
        write_rows(Path(args.out_dir) / "data" / "master_skus.csv", rows)
        log_progress(args.out_dir, f"flipkart {args.brand} {s}: {len(rows)} SKUs")


if __name__ == "__main__":
    main()
