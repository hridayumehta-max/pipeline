"""Shared schema, output helpers, silhouette inference for W2 pricing scrapers.

Every scraper module returns rows conforming to `SKU_FIELDS`. `write_rows()`
appends idempotently by `(brand, style_id, source)` so partial runs are
safely resumable.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Iterable, Optional

# --- Canonical per-SKU schema ------------------------------------------------
SKU_FIELDS = [
    "brand", "product_name", "style_id",
    "silhouette", "gender",
    "mrp", "selling_price", "discount_pct",
    "source", "source_channel", "url",
    "rating", "rating_count", "sizes_listed",
    "material_claims", "badge_notes",
    "capture_ts", "must_verify_live", "notes",
]

SILHOUETTES = ("clog", "slide", "vstrap", "flipflop", "sandal", "floater", "recovery")
GENDERS = ("M", "W", "Kids", "Unisex")


# --- Silhouette inference ----------------------------------------------------
_SILHOUETTE_RULES = [
    ("recovery", re.compile(r"\brecovery|orthotic|arch\s*support\b", re.I)),
    ("clog", re.compile(r"\bclog|croc\s*style|classic\s*clog\b", re.I)),
    ("vstrap", re.compile(r"\bv[-\s]?strap|thong\s*sandal|kolhapuri\b", re.I)),
    ("floater", re.compile(r"\bfloater|sport\s*sandal|trekking\s*sandal|hiking\s*sandal\b", re.I)),
    ("flipflop", re.compile(r"\bflip[-\s]?flop|hawaii|hawaiian|slipper\b", re.I)),
    ("slide", re.compile(r"\bslide|slider|slid|pool\s*sandal\b", re.I)),
    ("sandal", re.compile(r"\bsandal\b", re.I)),
]


def infer_silhouette(text: str) -> Optional[str]:
    if not text:
        return None
    for label, rx in _SILHOUETTE_RULES:
        if rx.search(text):
            return label
    return None


_GENDER_RULES = [
    ("M", re.compile(r"\b(men|mens|men's|male)\b", re.I)),
    ("W", re.compile(r"\b(women|womens|women's|female|ladies)\b", re.I)),
    ("Kids", re.compile(r"\b(kids|boys|girls|children|kid's|junior)\b", re.I)),
    ("Unisex", re.compile(r"\bunisex\b", re.I)),
]


def infer_gender(text: str) -> Optional[str]:
    if not text:
        return None
    for label, rx in _GENDER_RULES:
        if rx.search(text):
            return label
    return None


# --- Row builder / writer ----------------------------------------------------
@dataclass
class SkuRow:
    brand: str
    product_name: str
    style_id: str = ""
    silhouette: str = ""
    gender: str = ""
    mrp: Optional[float] = None
    selling_price: Optional[float] = None
    discount_pct: Optional[float] = None
    source: str = ""
    source_channel: str = ""
    url: str = ""
    rating: Optional[float] = None
    rating_count: Optional[int] = None
    sizes_listed: str = ""
    material_claims: str = ""
    badge_notes: str = ""
    capture_ts: str = field(default_factory=lambda: dt.datetime.utcnow().isoformat(timespec="seconds") + "Z")
    must_verify_live: str = "n"
    notes: str = ""

    def finalize(self) -> dict:
        if self.mrp and self.selling_price and self.mrp > 0:
            self.discount_pct = round(100.0 * (1.0 - self.selling_price / self.mrp), 1)
        if not self.silhouette:
            self.silhouette = infer_silhouette(self.product_name) or ""
        if not self.gender:
            self.gender = infer_gender(self.product_name) or ""
        return {k: ("" if v is None else v) for k, v in asdict(self).items()}


def _key(row: dict) -> tuple:
    return (row["brand"].strip().lower(), str(row.get("style_id") or "").strip().lower(),
            row["source"].strip().lower(), row["url"].strip())


def write_rows(path: str | Path, rows: Iterable[dict]) -> int:
    """Append rows to a CSV, deduping by (brand, style_id, source, url)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    seen: set[tuple] = set()
    if path.exists():
        with path.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                seen.add(_key(r))
        mode, write_header = "a", False
    else:
        mode, write_header = "w", True
    n_new = 0
    with path.open(mode, newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SKU_FIELDS)
        if write_header:
            w.writeheader()
        for r in rows:
            k = _key(r)
            if k in seen:
                continue
            seen.add(k)
            w.writerow({fld: r.get(fld, "") for fld in SKU_FIELDS})
            n_new += 1
    return n_new


# --- Raw evidence dump -------------------------------------------------------
def dump_raw(base_dir: str | Path, source: str, brand: str, name: str, content: str | bytes) -> Path:
    p = Path(base_dir) / "data" / "raw" / source / brand.lower().replace(" ", "-")
    p.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.utcnow().strftime("%Y%m%dT%H%M%S")
    fp = p / f"{ts}-{name}"
    mode = "wb" if isinstance(content, bytes) else "w"
    with fp.open(mode, encoding=None if mode == "wb" else "utf-8") as f:
        f.write(content)
    return fp


# --- Progress log ------------------------------------------------------------
def log_progress(base_dir: str | Path, msg: str) -> None:
    p = Path(base_dir) / "logs" / "progress.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.utcnow().isoformat(timespec="seconds") + "Z"
    with p.open("a", encoding="utf-8") as f:
        f.write(f"- `{ts}` {msg}\n")


# --- HTTP polite session -----------------------------------------------------
UAS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
]


def make_session():
    import random
    import requests
    s = requests.Session()
    s.headers.update({
        "User-Agent": random.choice(UAS),
        "Accept-Language": "en-IN,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    })
    return s


def polite_sleep(min_s: float = 2.0, max_s: float = 5.0) -> None:
    import random
    time.sleep(random.uniform(min_s, max_s))


# --- Price parse helpers -----------------------------------------------------
_RUPEE_RX = re.compile(r"(?:₹|Rs\.?|INR)\s*([0-9,]+)")


def parse_inr(text: str) -> Optional[float]:
    if not text:
        return None
    m = _RUPEE_RX.search(str(text))
    if not m:
        m = re.search(r"([0-9]{2,6})", str(text).replace(",", ""))
    if not m:
        return None
    try:
        return float(m.group(1).replace(",", ""))
    except ValueError:
        return None
