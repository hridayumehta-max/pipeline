"""Shopify /products.json scraper.

Most Indian D2C footwear brands use Shopify. `/products.json` returns the full
catalog with variants, prices, compare_at_prices — the cleanest source for
MRP vs selling-price. Pagination via `?limit=250&page=N`.

Usage:
    python scripts/shopify_scraper.py --brand chupps --domain chupps.com \\
        --out-dir /home/user/pipeline/w2-pricing
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    SkuRow, dump_raw, log_progress, make_session, parse_inr,
    polite_sleep, write_rows,
)


def fetch_products(session, domain: str, max_pages: int = 20) -> list[dict]:
    """Paginate through /products.json until an empty page or max_pages."""
    products: list[dict] = []
    for page in range(1, max_pages + 1):
        url = f"https://{domain}/products.json?limit=250&page={page}"
        r = session.get(url, timeout=20)
        if r.status_code != 200:
            break
        try:
            data = r.json()
        except json.JSONDecodeError:
            break
        chunk = data.get("products", [])
        if not chunk:
            break
        products.extend(chunk)
        polite_sleep()
        if len(chunk) < 250:
            break
    return products


def to_rows(brand: str, domain: str, products: list[dict]) -> list[dict]:
    rows: list[dict] = []
    for p in products:
        title = p.get("title", "")
        handle = p.get("handle", "")
        product_url = f"https://{domain}/products/{handle}"
        tags = ",".join(p.get("tags", []))
        vendor = p.get("vendor", "")
        product_type = p.get("product_type", "")
        for v in p.get("variants", []):
            sp = parse_inr(v.get("price"))
            mrp = parse_inr(v.get("compare_at_price")) or sp
            row = SkuRow(
                brand=brand,
                product_name=title + (f" — {v.get('title')}" if v.get('title') and v['title'] != "Default Title" else ""),
                style_id=str(v.get("sku") or v.get("id") or ""),
                mrp=mrp,
                selling_price=sp,
                source="d2c",
                source_channel="products_json",
                url=product_url,
                sizes_listed=v.get("title", "") if v.get("title") != "Default Title" else "",
                material_claims=", ".join(x for x in [vendor, product_type] if x),
                badge_notes=tags[:200],
            ).finalize()
            rows.append(row)
    return rows


def run(brand: str, domain: str, out_dir: str, max_pages: int = 20) -> int:
    session = make_session()
    try:
        products = fetch_products(session, domain, max_pages=max_pages)
    except Exception as e:
        log_progress(out_dir, f"shopify {brand} {domain} FAILED: {e}")
        return 0
    if products:
        dump_raw(out_dir, "shopify", brand, "products.json",
                 json.dumps({"products": products}, ensure_ascii=False, indent=2))
    rows = to_rows(brand, domain, products)
    out_csv = Path(out_dir) / "data" / "skus" / f"{brand.lower()}.csv"
    n_new = write_rows(out_csv, rows)
    master = Path(out_dir) / "data" / "master_skus.csv"
    write_rows(master, rows)
    log_progress(out_dir, f"shopify {brand} {domain}: {len(products)} products, {len(rows)} SKUs ({n_new} new)")
    return n_new


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--brand", required=True)
    ap.add_argument("--domain", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--max-pages", type=int, default=20)
    args = ap.parse_args()
    n = run(args.brand, args.domain, args.out_dir, args.max_pages)
    print(f"{args.brand}: {n} new SKUs")


if __name__ == "__main__":
    main()
