"""Ajio scraper.

Ajio uses Next.js — PDPs embed `__NEXT_DATA__` with product state (price,
compare_at, rating, seller). Listing pages carry facet counts.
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
    SkuRow, dump_raw, log_progress, make_session, parse_inr,
    polite_sleep, write_rows,
)

AJIO_BASE = "https://www.ajio.com"


def _extract_next_data(html: str) -> dict:
    soup = BeautifulSoup(html, "lxml")
    tag = soup.find("script", id="__NEXT_DATA__")
    if not tag or not tag.string:
        return {}
    try:
        return json.loads(tag.string)
    except json.JSONDecodeError:
        return {}


def search(session, query: str, silhouette: str, max_pages: int = 3) -> list[dict]:
    out: list[dict] = []
    for page in range(0, max_pages):
        url = f"{AJIO_BASE}/search/?text={quote_plus(query)}&curPage={page}"
        try:
            r = session.get(url, timeout=25)
        except Exception:
            break
        if r.status_code != 200:
            break
        data = _extract_next_data(r.text)
        # Ajio's search state lives under props.pageProps.searchDetails.products
        results = (((data.get("props") or {}).get("pageProps") or {})
                   .get("searchDetails") or {}).get("products") or []
        if not results:
            break
        for p in results:
            price = p.get("price") or {}
            out.append({
                "brand": p.get("brandName") or p.get("brand") or "",
                "title": p.get("name") or "",
                "code": p.get("code") or "",
                "selling_price": parse_inr(str(price.get("value") or "")),
                "mrp": parse_inr(str(p.get("wasPriceData", {}).get("value") or price.get("value") or "")),
                "rating": p.get("averageRating"),
                "rating_count": p.get("ratingCount"),
                "url": AJIO_BASE + (p.get("url") or ""),
                "silhouette": silhouette,
            })
        polite_sleep()
    return out


def cards_to_rows(cards: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for c in cards:
        row = SkuRow(
            brand=c["brand"],
            product_name=c["title"],
            style_id=c["code"],
            silhouette=c["silhouette"],
            mrp=c.get("mrp"),
            selling_price=c.get("selling_price"),
            source="ajio",
            source_channel="scraper",
            url=c["url"],
            rating=c.get("rating"),
            rating_count=c.get("rating_count"),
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
    for s in args.silhouettes:
        cards = search(session, f"{args.brand} {s}", s)
        rows = cards_to_rows(cards)
        out = Path(args.out_dir) / "data" / "skus" / f"{args.brand.lower()}.csv"
        write_rows(out, rows)
        write_rows(Path(args.out_dir) / "data" / "master_skus.csv", rows)
        log_progress(args.out_dir, f"ajio {args.brand} {s}: {len(rows)} SKUs")
        total += len(rows)
    print(f"{args.brand}: {total} rows")


if __name__ == "__main__":
    main()
