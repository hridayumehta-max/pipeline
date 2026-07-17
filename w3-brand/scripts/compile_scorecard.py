"""Compile brand_scorecard.xlsx from the four W3 data CSVs.

Composite score legend (written into Tab 1):
  - avg_rating_weighted (35%): cross-platform average stars weighted by rating_count.
    Computed ONLY over rows with non-null stars AND counts; n shown.
  - rating_volume_log (25%): log10(total rating count) scaled to 0-10 across brands.
  - social_reach_log (20%): log10(Instagram followers) scaled 0-10.
  - policy_score (20%): return window/refund generosity, 0-10 rubric:
      +4 refund offered, +3 window>=14d, +2 window>=10d, +1 window>=7d,
      +3 exchange supported online, -2 complaint-board rating < 2.5/5.
  Components with no data for a brand are EXCLUDED and weights renormalized —
  never scored as zero. Ranks computed only over brands with a composite; n shown.
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs"

TIER1 = ["Chupps", "Neemans", "Crocs", "Skechers", "Yoho", "Solethreads", "Doctor Extra Soft"]

HEADER_FILL = PatternFill("solid", fgColor="1F2937")
HEADER_FONT = Font(bold=True, color="FFFFFF")
CHUPPS_FILL = PatternFill("solid", fgColor="E9E6F7")


def read(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fnum(x):
    try:
        return float(x) if x not in ("", None) else None
    except ValueError:
        return None


def weighted_rating(rows: list[dict], brand: str):
    """(weighted avg stars, total count, n_skus). Only rows with stars+count."""
    num = den = n = 0.0
    for r in rows:
        if r["brand"] != brand:
            continue
        stars, cnt = fnum(r.get("avg_stars")), fnum(r.get("rating_count"))
        if stars is not None and cnt:
            num += stars * cnt
            den += cnt
            n += 1
    return (num / den if den else None, den, int(n))


def total_volume(rows: list[dict], brand: str) -> float:
    return sum(fnum(r.get("rating_count")) or 0 for r in rows if r["brand"] == brand)


def policy_score(t: dict | None):
    if not t:
        return None
    # A trust row with neither window nor refund flag is a data gap, not a zero.
    if not (t.get("return_window_days") or "").strip() and not (t.get("refund_offered") or "").strip():
        return None
    s = 0.0
    window = fnum(t.get("return_window_days"))
    if (t.get("refund_offered") or "").strip() == "y":
        s += 4
    if window is not None:
        if window >= 14:
            s += 3
        elif window >= 10:
            s += 2
        elif window >= 7:
            s += 1
    rt = (t.get("return_type") or "")
    if "exchange" in rt or "replacement" in rt or rt == "return_and_exchange":
        s += 3
    cb = fnum(t.get("complaint_board_rating"))
    if cb is not None and cb < 2.5:
        s -= 2
    return max(0.0, min(10.0, s))


def scale_log(values: dict[str, float]) -> dict[str, float]:
    """log10-scale a dict of positive values to 0-10 across present brands."""
    logs = {b: math.log10(v) for b, v in values.items() if v and v > 0}
    if not logs:
        return {}
    lo, hi = min(logs.values()), max(logs.values())
    if hi == lo:
        return {b: 5.0 for b in logs}
    return {b: 10 * (v - lo) / (hi - lo) for b, v in logs.items()}


def main() -> None:
    census = read("ratings_census.csv")
    themes = read("review_themes.csv")
    presence = read("brand_presence.csv")
    trust = {r["brand"]: r for r in read("trust_signals.csv")}
    ig = {r["brand"]: fnum(r.get("instagram_followers")) for r in presence}

    rows_out = []
    vol_by_brand = {b: total_volume(census, b) for b in TIER1}
    vol_scaled = scale_log(vol_by_brand)
    ig_scaled = scale_log({b: v for b, v in ig.items() if b in TIER1 and v})

    for b in TIER1:
        avg, den, n_skus = weighted_rating(census, b)
        pol = policy_score(trust.get(b))
        comps, weights = [], []
        if avg is not None:
            comps.append(avg * 2)          # 0-10 scale (stars*2)
            weights.append(0.35)
        if b in vol_scaled:
            comps.append(vol_scaled[b])
            weights.append(0.25)
        if b in ig_scaled:
            comps.append(ig_scaled[b])
            weights.append(0.20)
        if pol is not None:
            comps.append(pol)
            weights.append(0.20)
        composite = (sum(c * w for c, w in zip(comps, weights)) / sum(weights)
                     if weights else None)
        neg = [t for t in themes if t["brand"] == b and t["polarity"] == "negative"]
        top_neg = neg[0]["theme"] if neg else ""
        pos = [t for t in themes if t["brand"] == b and t["polarity"] == "positive"]
        top_pos = pos[0]["theme"] if pos else ""
        rows_out.append({
            "brand": b,
            "composite": round(composite, 2) if composite is not None else None,
            "n_components": len(comps),
            "avg_rating_weighted": round(avg, 2) if avg else None,
            "rating_n_skus": n_skus,
            "total_rating_volume": int(vol_by_brand.get(b) or 0),
            "instagram_followers": int(ig[b]) if ig.get(b) else None,
            "policy_score": pol,
            "top_positive_theme": top_pos,
            "top_negative_theme": top_neg,
        })

    ranked = [r for r in rows_out if r["composite"] is not None]
    ranked.sort(key=lambda r: -r["composite"])
    for i, r in enumerate(ranked, 1):
        r["rank"] = f"{i} of {len(ranked)}"

    wb = Workbook()
    ws = wb.active
    ws.title = "Brand scorecard"
    ws.append(["LEGEND: composite = 35% weighted avg rating (stars*2) + 25% log-volume "
               "+ 20% log-IG-reach + 20% policy rubric. Missing components excluded, "
               "weights renormalized. All inputs websearch_snippet, must_verify_live=y. "
               "Engagement rate & search-interest: DATA GAP (blocked hosts)."])
    cols = ["brand", "rank", "composite", "n_components", "avg_rating_weighted",
            "rating_n_skus", "total_rating_volume", "instagram_followers",
            "policy_score", "top_positive_theme", "top_negative_theme"]
    ws.append(cols)
    for c in ws[2]:
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
    for r in rows_out:
        ws.append([r.get(c, "") for c in cols])
        if r["brand"] == "Chupps":
            for c in ws[ws.max_row]:
                c.fill = CHUPPS_FILL

    def dump_tab(title: str, rows: list[dict]):
        t = wb.create_sheet(title)
        if not rows:
            return
        hdr = list(rows[0].keys())
        t.append(hdr)
        for c in t[1]:
            c.fill = HEADER_FILL
            c.font = HEADER_FONT
        for r in rows:
            t.append([r.get(h, "") for h in hdr])
        for col in t.columns:
            letter = get_column_letter(col[0].column)
            width = max(len(str(c.value or "")) for c in col)
            t.column_dimensions[letter].width = min(max(10, width + 2), 55)
            for c in col:
                c.alignment = Alignment(vertical="top", wrap_text=True)

    dump_tab("Ratings census", census)
    dump_tab("Review themes", themes)
    dump_tab("Social & search", presence)
    dump_tab("Trust & service", read("trust_signals.csv"))
    sources = []
    for name in ("ratings_census.csv", "review_themes.csv", "brand_presence.csv", "trust_signals.csv"):
        for r in read(name):
            url_field = r.get("sku_url") or r.get("source_urls") or ""
            for u in str(url_field).split(";"):
                if u.strip():
                    sources.append({"file": name, "brand": r.get("brand", ""),
                                    "url": u.strip(),
                                    "captured_at": r.get("captured_at", ""),
                                    "must_verify_live": r.get("must_verify_live", "")})
    dump_tab("Sources", sources)

    OUT.mkdir(exist_ok=True)
    wb.save(OUT / "brand_scorecard.xlsx")
    print(f"Wrote {OUT/'brand_scorecard.xlsx'}")
    for r in ranked:
        print(f"  {r['rank']:>8}  {r['brand']:<20} composite={r['composite']} "
              f"(rating={r['avg_rating_weighted']} vol={r['total_rating_volume']} "
              f"IG={r['instagram_followers']} pol={r['policy_score']})")


if __name__ == "__main__":
    main()
