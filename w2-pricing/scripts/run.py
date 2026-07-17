"""Orchestrator — reads data/brands.csv and runs the scrape stack per brand.

Idempotent by (brand, style_id, source, url) — safe to interrupt and resume.
Skips brand×source combinations that already appear in logs/progress.md
with a success line.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shopify_scraper
import amazon_scraper
import ajio_scraper
import flipkart_scraper
import myntra_scraper
from common import log_progress


SOURCE_MODULES = {
    "d2c":      lambda brand, domain, out: shopify_scraper.run(brand, domain, out),
    "amazon":   lambda brand, domain, out: _amz(brand, out),
    "ajio":     lambda brand, domain, out: _ajio(brand, out),
    "flipkart": lambda brand, domain, out: _fk(brand, out),
    # Myntra runs per-silhouette rather than per-brand — driven separately.
}


def _amz(brand: str, out: str) -> None:
    import subprocess
    subprocess.run([sys.executable, str(Path(__file__).parent / "amazon_scraper.py"),
                    "--brand", brand, "--out-dir", out], check=False)


def _ajio(brand: str, out: str) -> None:
    import subprocess
    subprocess.run([sys.executable, str(Path(__file__).parent / "ajio_scraper.py"),
                    "--brand", brand, "--out-dir", out], check=False)


def _fk(brand: str, out: str) -> None:
    import subprocess
    subprocess.run([sys.executable, str(Path(__file__).parent / "flipkart_scraper.py"),
                    "--brand", brand, "--out-dir", out], check=False)


def read_brands(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_progress(path: str) -> set[str]:
    """Return the set of brand+source lines already completed."""
    done: set[str] = set()
    p = Path(path)
    if not p.exists():
        return done
    for line in p.read_text(encoding="utf-8").splitlines():
        for tag in ("shopify", "myntra", "amazon", "ajio", "flipkart"):
            if tag in line and "SKUs" in line and "FAILED" not in line:
                done.add(line.split(f"{tag} ", 1)[-1].split(":")[0].strip().lower() + f":{tag}")
    return done


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--brands", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--checkpoint", default=None)
    ap.add_argument("--only", nargs="+", default=None,
                    help="Only run these brand names")
    args = ap.parse_args()

    brands = read_brands(args.brands)
    done = read_progress(args.checkpoint) if args.checkpoint else set()

    # Phase M — Myntra by silhouette (sweeps facets + cards across all brands).
    import subprocess
    subprocess.run([sys.executable, str(Path(__file__).parent / "myntra_scraper.py"),
                    "--out-dir", args.out_dir,
                    "--brand-facets-out", str(Path(args.out_dir) / "data" / "raw" / "myntra" / "brand-facets.json")],
                   check=False)

    for b in brands:
        if b.get("direct_comp", "").lower() not in ("y", "yes", "true"):
            continue
        brand = b["brand"]
        if args.only and brand.lower() not in [x.lower() for x in args.only]:
            continue
        d2c_domain = (b.get("d2c_site_url") or "").replace("https://", "").replace("http://", "").rstrip("/")
        # D2C
        if d2c_domain and b.get("shopify", "").lower() in ("y", "yes", "true"):
            if f"{brand.lower()}:shopify" not in done:
                try:
                    shopify_scraper.run(brand, d2c_domain, args.out_dir)
                except Exception as e:
                    log_progress(args.out_dir, f"shopify {brand}: FAILED {e}")
        # Marketplaces
        for source in ("amazon", "ajio", "flipkart"):
            if f"{brand.lower()}:{source}" in done:
                continue
            try:
                SOURCE_MODULES[source](brand, d2c_domain, args.out_dir)
            except Exception as e:
                log_progress(args.out_dir, f"{source} {brand}: FAILED {e}")


if __name__ == "__main__":
    main()
