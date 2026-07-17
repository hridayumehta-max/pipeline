"""Compile deliverables from master_skus.csv.

Produces:
  - outputs/comparison_matrix.xlsx (5 tabs: Product matchup / Ladders /
                                   Discount depth / Demand proxy / Sources)
  - outputs/price_ladders.csv
  - outputs/discount_tracker.csv

Anchor brand default = 'chupps'. Anchor products are selected as the top-N
Chupps SKUs by rating_count (marketplace signal) if present, else by MRP
spread across silhouettes to cover the range.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Optional

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ANCHOR_BLUEPRINT = [
    # (label, gender, silhouette, name_hints)
    ("Men's clog",                 "M", "clog",     ["men", "clog"]),
    ("Women's clog",               "W", "clog",     ["women", "clog"]),
    ("V-strap slider (unisex)",    "",  "vstrap",   ["v-strap", "vstrap"]),
    ("Classic slide",              "",  "slide",    ["slide", "slider"]),
    ("Flip-flop",                  "",  "flipflop", ["flip", "flop"]),
    ("Women's fashion sandal",     "W", "sandal",   ["women", "sandal"]),
    ("ERGO Charge comfort line",   "",  "clog",     ["ergo", "charge"]),
    ("Rahane recovery line",       "",  "recovery", ["rahane", "recovery"]),
    ("IPL merch — Mumbai Indians", "",  "slide",    ["mumbai", "mi ", "indians"]),
    ("IPL merch — Gujarat Titans", "",  "slide",    ["gujarat", "titans", "gt "]),
]

TIER_ORDER = ["mass", "mid", "mid-premium", "premium"]


def read_skus(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_brands(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def to_float(x) -> Optional[float]:
    try:
        return float(x) if x not in ("", None) else None
    except (TypeError, ValueError):
        return None


def to_int(x) -> Optional[int]:
    try:
        return int(float(x)) if x not in ("", None) else None
    except (TypeError, ValueError):
        return None


def pct(a: float, b: float) -> Optional[float]:
    if not b:
        return None
    return round(100.0 * (1 - a / b), 1)


# ---- Anchor selection -------------------------------------------------------
def _anchor_score(r: dict) -> tuple:
    """Rank key — lower is better. Prefer rows with both MRP and SP,
    then rows with just SP, then D2C over marketplace, then higher review count."""
    has_both = 0 if (to_float(r.get("mrp")) and to_float(r.get("selling_price"))) else 1
    has_sp = 0 if to_float(r.get("selling_price")) else 1
    is_d2c = 0 if r.get("source") == "d2c" else 1
    return (has_both, has_sp, is_d2c, -(to_int(r.get("rating_count")) or 0))


def select_anchors(anchor_brand: str, skus: list[dict]) -> list[dict]:
    """Pick one Chupps SKU per blueprint row. Falls back gracefully."""
    chupps = [r for r in skus if (r["brand"] or "").lower() == anchor_brand.lower()]
    picked: list[dict] = []
    for label, gender, silhouette, hints in ANCHOR_BLUEPRINT:
        # Tier 1: silhouette + gender + name-hint match
        tier1 = [
            r for r in chupps
            if (silhouette == "" or r["silhouette"] == silhouette)
            and (gender == "" or r["gender"] == gender or r["gender"] == "Unisex")
            and any(h.lower() in (r["product_name"] or "").lower() for h in hints)
        ]
        # Tier 2: silhouette + gender only (broader)
        tier2 = [
            r for r in chupps
            if (silhouette == "" or r["silhouette"] == silhouette)
            and (gender == "" or r["gender"] == gender or r["gender"] == "Unisex")
        ]
        # Tier 3: silhouette only
        tier3 = [
            r for r in chupps
            if silhouette == "" or r["silhouette"] == silhouette
        ]
        candidates = tier1 or tier2 or tier3
        if not candidates:
            continue
        candidates.sort(key=_anchor_score)
        pick = candidates[0].copy()
        pick["_anchor_label"] = label
        picked.append(pick)
    return picked


# ---- Matched competitor picks -----------------------------------------------
def match_competitor(anchor: dict, brand: str, brand_skus: list[dict]) -> Optional[dict]:
    """Nearest comparable SKU for `brand`, matched on silhouette + gender.

    Gender filter is soft: allow same-gender, Unisex, or blank; only fall back
    to any-gender if none of those exist for the target silhouette.
    """
    same_silhouette = [r for r in brand_skus if r["silhouette"] == anchor["silhouette"]]
    if not same_silhouette:
        return None
    ag = anchor.get("gender") or ""
    if ag:
        matched_g = [r for r in same_silhouette
                     if r["gender"] == ag or r["gender"] in ("Unisex", "")]
        candidates = matched_g or same_silhouette
    else:
        candidates = same_silhouette
    # Prefer rows with a selling_price; then closeness to anchor's SP.
    anchor_sp = to_float(anchor.get("selling_price")) or 0

    def _score(r: dict) -> tuple:
        has_sp = 0 if to_float(r.get("selling_price")) else 1
        sp = to_float(r.get("selling_price")) or 0
        return (has_sp, abs(sp - anchor_sp) if anchor_sp else -sp)
    candidates.sort(key=_score)
    return candidates[0]


# ---- Ladders ----------------------------------------------------------------
def compute_ladders(skus: list[dict]) -> list[dict]:
    grouped = defaultdict(list)
    for r in skus:
        sp = to_float(r["selling_price"])
        if sp is None:
            continue
        grouped[(r["brand"], r["silhouette"])].append(r)
    out = []
    for (brand, silhouette), rows in sorted(grouped.items()):
        prices = sorted(to_float(r["selling_price"]) for r in rows if to_float(r["selling_price"]))
        if not prices:
            continue
        discounts = [to_float(r["discount_pct"]) for r in rows if to_float(r["discount_pct"]) is not None]
        row = {
            "brand": brand,
            "silhouette": silhouette,
            "sku_count": len(rows),
            "min": prices[0],
            "p25": prices[len(prices) // 4] if len(prices) >= 4 else prices[0],
            "median": statistics.median(prices),
            "p75": prices[(3 * len(prices)) // 4] if len(prices) >= 4 else prices[-1],
            "max": prices[-1],
            "avg_discount_pct": round(statistics.mean(discounts), 1) if discounts else "",
        }
        out.append(row)
    return out


# ---- Discount tracker -------------------------------------------------------
def compute_discounts(skus: list[dict]) -> list[dict]:
    grouped = defaultdict(list)
    for r in skus:
        d = to_float(r["discount_pct"])
        if d is not None:
            grouped[(r["brand"], r["source"])].append(d)
    out = []
    for (brand, source), discs in sorted(grouped.items()):
        out.append({
            "brand": brand,
            "source": source,
            "sku_count": len(discs),
            "avg_discount_pct": round(statistics.mean(discs), 1),
            "max_discount_pct": round(max(discs), 1),
            "median_discount_pct": round(statistics.median(discs), 1),
        })
    return out


# ---- Excel writer -----------------------------------------------------------
CHUPPS_FILL = PatternFill("solid", fgColor="E9E6F7")
HEADER_FILL = PatternFill("solid", fgColor="1F2937")
HEADER_FONT = Font(bold=True, color="FFFFFF")


def build_workbook(anchors: list[dict], comp_brands: list[str], skus: list[dict],
                   ladders: list[dict], discounts: list[dict], anchor_brand: str) -> Workbook:
    wb = Workbook()

    # ---- Tab 1: Product matchup --------------------------------------------
    ws = wb.active
    ws.title = "Product matchup"
    header = ["Anchor product", "Silhouette", "Gender", anchor_brand] + comp_brands
    ws.append(header)
    for c in ws[1]:
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
    def _fmt(r: dict) -> str:
        sp = r.get("selling_price")
        mrp = r.get("mrp")
        name = (r.get("product_name") or "").strip()[:38]
        if to_float(sp) and to_float(mrp) and float(mrp) > float(sp):
            return f"{name}\n₹{int(float(sp))} (MRP ₹{int(float(mrp))})"
        if to_float(sp):
            return f"{name}\n₹{int(float(sp))}"
        return f"{name}\n(price VERIFY LIVE)"

    for a in anchors:
        row = [a.get("_anchor_label", a["product_name"]),
               a["silhouette"], a.get("gender", ""),
               _fmt(a)]
        for b in comp_brands:
            brand_skus = [r for r in skus if (r["brand"] or "").lower() == b.lower()]
            m = match_competitor(a, b, brand_skus)
            if m:
                row.append(_fmt(m))
            else:
                row.append("N/A — not offered")
        ws.append(row)
    _autosize(ws)
    # Highlight Chupps column.
    col = header.index(anchor_brand) + 1
    for r in range(2, ws.max_row + 1):
        ws.cell(row=r, column=col).fill = CHUPPS_FILL

    # ---- Tab 2: Price ladders ----------------------------------------------
    ws2 = wb.create_sheet("Price ladders")
    ws2.append(["Brand", "Silhouette", "SKU count",
                "Min ₹", "P25 ₹", "Median ₹", "P75 ₹", "Max ₹",
                "Avg discount %"])
    for c in ws2[1]:
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
    for l in ladders:
        ws2.append([l["brand"], l["silhouette"], l["sku_count"],
                    l["min"], l["p25"], l["median"], l["p75"], l["max"],
                    l["avg_discount_pct"]])
    _autosize(ws2)

    # ---- Tab 3: Discount depth ---------------------------------------------
    ws3 = wb.create_sheet("Discount depth")
    ws3.append(["Brand", "Source", "SKU count",
                "Avg discount %", "Median discount %", "Max discount %"])
    for c in ws3[1]:
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
    for d in discounts:
        ws3.append([d["brand"], d["source"], d["sku_count"],
                    d["avg_discount_pct"], d["median_discount_pct"], d["max_discount_pct"]])
    _autosize(ws3)

    # ---- Tab 4: Demand proxy ------------------------------------------------
    ws4 = wb.create_sheet("Demand proxy")
    ws4.append(["Brand", "Silhouette", "SKU count",
                "Total ratings (proxy)", "Avg rating",
                "Chupps rank (silhouette)"])
    for c in ws4[1]:
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
    grouped = defaultdict(list)
    for r in skus:
        grouped[(r["brand"], r["silhouette"])].append(r)
    silhouette_ranks: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for (brand, silhouette), rows in grouped.items():
        tot_ratings = sum(to_int(r.get("rating_count")) or 0 for r in rows)
        silhouette_ranks[silhouette].append((brand, tot_ratings))
    # Sort each silhouette by rating volume descending.
    for k in silhouette_ranks:
        silhouette_ranks[k].sort(key=lambda x: -x[1])

    def rank_of(brand: str, silhouette: str) -> str:
        rl = silhouette_ranks.get(silhouette, [])
        for i, (b, _) in enumerate(rl, start=1):
            if b.lower() == brand.lower():
                return f"{i} of {len(rl)}"
        return ""

    for (brand, silhouette), rows in sorted(grouped.items()):
        ratings = [to_float(r["rating"]) for r in rows if to_float(r["rating"])]
        tot_ratings = sum(to_int(r.get("rating_count")) or 0 for r in rows)
        ws4.append([brand, silhouette, len(rows), tot_ratings,
                    round(statistics.mean(ratings), 2) if ratings else "",
                    rank_of(anchor_brand, silhouette) if brand.lower() == anchor_brand.lower() else ""])
    _autosize(ws4)

    # ---- Tab 5: Sources -----------------------------------------------------
    ws5 = wb.create_sheet("Sources")
    ws5.append(["Brand", "Product name", "Source", "URL", "Captured at", "Must verify live"])
    for c in ws5[1]:
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
    for r in skus:
        ws5.append([r["brand"], r["product_name"], r["source"],
                    r["url"], r["capture_ts"], r.get("must_verify_live", "")])
    _autosize(ws5)

    return wb


def _autosize(ws) -> None:
    for col in ws.columns:
        max_len = 0
        letter = get_column_letter(col[0].column)
        for cell in col:
            v = str(cell.value or "")
            for line in v.splitlines():
                max_len = max(max_len, len(line))
        ws.column_dimensions[letter].width = min(max(12, max_len + 2), 60)
        for cell in col:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skus", required=True)
    ap.add_argument("--brands", required=True)
    ap.add_argument("--anchor-brand", default="chupps")
    ap.add_argument("--out-xlsx", required=True)
    ap.add_argument("--out-ladders", required=True)
    ap.add_argument("--out-discounts", required=True)
    args = ap.parse_args()

    skus = read_skus(args.skus)
    brands = read_brands(args.brands)
    comp_brands = [b["brand"] for b in brands
                   if b.get("direct_comp", "").lower() in ("y", "yes", "true")
                   and b["brand"].lower() != args.anchor_brand.lower()]

    anchors = select_anchors(args.anchor_brand, skus)
    ladders = compute_ladders(skus)
    discounts = compute_discounts(skus)

    Path(args.out_ladders).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out_ladders, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ladders[0].keys()) if ladders else
                          ["brand", "silhouette", "sku_count", "min", "p25", "median", "p75", "max", "avg_discount_pct"])
        w.writeheader()
        w.writerows(ladders)

    with open(args.out_discounts, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(discounts[0].keys()) if discounts else
                          ["brand", "source", "sku_count", "avg_discount_pct", "median_discount_pct", "max_discount_pct"])
        w.writeheader()
        w.writerows(discounts)

    wb = build_workbook(anchors, comp_brands, skus, ladders, discounts, args.anchor_brand)
    Path(args.out_xlsx).parent.mkdir(parents=True, exist_ok=True)
    wb.save(args.out_xlsx)

    print(f"Wrote {args.out_xlsx} ({len(anchors)} anchors × {len(comp_brands)} comps)")


if __name__ == "__main__":
    main()
