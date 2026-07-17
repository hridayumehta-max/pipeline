"""Compile revenue_ladder.xlsx from the four W2b data CSVs.

Tab 1 ladder: latest-FY revenue per brand descending, multiple-of-Chupps
computed as =revenue/12.36 via in-sheet formula. Only rows with non-null
revenue enter the ladder (n stated in legend). Basis label carried per row.
"""
from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

DATA = Path(__file__).resolve().parent.parent / "data"
OUT = Path(__file__).resolve().parent.parent / "outputs"

HEADER_FILL = PatternFill("solid", fgColor="1F2937")
HEADER_FONT = Font(bold=True, color="FFFFFF")
CHUPPS_FILL = PatternFill("solid", fgColor="E9E6F7")
CHUPPS_REV = 12.36

# The ladder rows: (brand, fy, fy_basis, revenue, basis, yoy, profit_note,
#                   pairs_asp, pct_open, open_rel_rev, source_key)
# Built by hand from financials.csv latest-year revenue_ops rows to keep
# basis labels exact. Distributor and GMV rows flagged in the brand name.
LADDER = [
    ("Bata India", "FY25", "IN-FY", 3488.8, "audited", 0.3, "PAT 330.7 (+46%, flag: incl. exceptionals)", "", 45, 1570.0),
    ("Puma India (context anchor)", "CY24", "CY", 3274.0, "press", 10.0, "", "", "", ""),
    ("Adidas India (context anchor)", "CY24", "CY", 3114.0, "press", None, "", "", "", ""),
    ("Metro Brands (DISTRIBUTOR — Crocs channel)", "FY26", "IN-FY", 2864.0, "audited", 14.0, "PAT 415.9 (+17%)", "", "", ""),
    ("Relaxo (Bahamas/Flite/Sparx)", "FY25", "IN-FY", 2816.6, "audited", -4.3, "PAT 170.3 (-15%), margin 6.1%", "~19 cr pairs; ASP ~Rs 148", 80, 2253.0),
    ("Skechers India", "FY25", "IN-FY", 1970.0, "press", 10.7, "", "", 15, 296.0),
    ("Walkaroo (STALE FY22)", "FY22", "IN-FY", 1850.0, "press", 20.0, "", "", "", ""),
    ("Paragon", "FY24", "IN-FY", 1801.0, "rating_rationale", -3.2, "PBDIT margin below 10-11% historical", "", 85, 1531.0),
    ("Campus Activewear", "FY25", "IN-FY", 1593.0, "audited", 10.0, "PAT 121.2 (7.5%), EBITDA 16.1%", "24.9M pairs; ASP Rs 639", 10, 159.0),
    ("Nike India (context anchor)", "CY24", "CY", 1380.0, "press", None, "", "", "", ""),
    ("Roadster (GMV CLAIM — Myntra pvt label)", "FY24", "IN-FY", 850.0, "gmv_claim", None, "not entity revenue", "", "", ""),
    ("Aqualite", "FY25", "IN-FY", 801.0, "rating_rationale", None, "net worth 322.3; gearing 0.73x; FY23 was 922 (-13% over 2y)", "cap >4 lakh pairs/day", 90, 721.0),
    ("Liberty Shoes (FY26)", "FY26", "IN-FY", 740.0, "audited", None, "", "", "", ""),
    ("Crocs India", "FY25", "IN-FY", 558.0, "mca_press", -7.0, "PAT 16.2 (-37%)", "", 95, 530.0),
    ("Khadims", "FY25", "IN-FY", 418.0, "audited", None, "PAT 5.1 (flag: post-demerger base)", "", "", ""),
    ("Birkenstock India", "FY25", "IN-FY", 227.0, "press", 31.0, "", "", 100, 227.0),
    ("Neeman's", "FY25", "IN-FY", 105.0, "mca_press", 38.0, "LOSS 23 (narrowed 21%)", "", 35, 37.0),
    ("Yoho (FY24 actual)", "FY24", "IN-FY", 45.0, "press", None, "FY25 target Rs 110 cr = arr_claim, kept out of ladder", "", "", ""),
    ("Solethreads (BRIEFED FY23; exited Mar-26)", "FY23", "IN-FY", 25.0, "briefed", None, "run-rate claim at exit ~Rs 72 cr/yr (arr_claim)", "", "", ""),
    ("Chupps", "FY25", "IN-FY", 12.36, "audited", 129.0, "PAT 0.23 (1.8%)", "~1.1 lakh pairs (inferential); ASP ~Rs 1,100 briefed / Rs 800-900 W2-observed", 100, 12.4),
    ("Doctor Extra Soft (ENTITY — CONFLICT FLAG)", "FY24", "IN-FY", 2.19, "press", None, "conflicts w/ 92K Amazon ratings; entity likely fraction of brand GMV", "", 100, ""),
]


def read(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def style_header(ws, row=1):
    for c in ws[row]:
        c.fill = HEADER_FILL
        c.font = HEADER_FONT


def autosize(ws):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        width = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[letter].width = min(max(10, width + 2), 60)
        for c in col:
            c.alignment = Alignment(vertical="top", wrap_text=True)


def main() -> None:
    wb = Workbook()

    # Tab 1 — ladder
    ws = wb.active
    ws.title = "The ladder"
    ws.append([f"LEGEND: n={len(LADDER)} rows with non-null revenue. basis: audited (exchange/AR) > "
               "rating_rationale (CRISIL/CARE/Infomerics) > mca_press (Entrackr-class filing coverage) > "
               "press > gmv_claim/arr_claim (company claims — NOT revenue) > briefed (deal-room, unverified). "
               "multiple_of_chupps = revenue / 12.36 (Chupps FY25 audited, Tracxn-triangulated to 10-50cr band). "
               "ALL rows websearch_snippet-sourced, must_verify=y. CY rows must not be growth-compared to IN-FY rows."])
    hdr = ["brand", "fy", "fy_basis", "revenue_rs_cr", "basis", "yoy_growth_pct",
           "profitability_note", "pairs_and_asp", "pct_open_footwear",
           "open_footwear_relevant_rev_rs_cr", "multiple_of_chupps"]
    ws.append(hdr)
    style_header(ws, 2)
    for i, row in enumerate(LADDER, start=3):
        ws.append(list(row) + [None])
        ws.cell(row=i, column=11).value = f"=ROUND(D{i}/{CHUPPS_REV},1)"
        ws.cell(row=i, column=11).number_format = "0.0"
        if row[0] == "Chupps":
            for c in ws[i]:
                c.fill = CHUPPS_FILL
    autosize(ws)

    # Tab 2 — time series (long format from financials.csv)
    ws2 = wb.create_sheet("Time series")
    fin = read("financials.csv")
    hdr2 = ["brand", "fy", "fy_basis", "metric", "value_rs_cr", "growth_yoy_pct", "basis", "parse_risk", "source_url"]
    ws2.append(hdr2)
    style_header(ws2)
    for r in fin:
        ws2.append([r["brand"], r["fy"], r["fy_basis"], r["metric"],
                    float(r["value_rs_cr"]) if r["value_rs_cr"] else None,
                    float(r["growth_yoy_pct"]) if r["growth_yoy_pct"] else None,
                    r["basis"], r["parse_risk"], r["source_url"]])
    autosize(ws2)

    # Tab 3 — growth vs scale scatter data
    ws3 = wb.create_sheet("Growth vs scale")
    ws3.append(["brand", "latest_revenue_rs_cr", "yoy_growth_pct", "profitable_flag", "note"])
    style_header(ws3)
    scatter = [
        ("Bata India", 3488.8, 0.3, "y", "flat, cash-rich incumbent"),
        ("Relaxo", 2816.6, -4.3, "y", "declining mass bellwether"),
        ("Skechers India", 1970.0, 10.7, "unknown", "growth at premium"),
        ("Paragon", 1801.0, -3.2, "y", "stagnant mass"),
        ("Campus", 1593.0, 10.0, "y", "growing mid sneakers"),
        ("Aqualite", 801.0, -6.7, "y", "2-yr avg decline (922->801)"),
        ("Crocs India", 558.0, -7.0, "y", "declining premium anchor"),
        ("Birkenstock India", 227.0, 31.0, "unknown", "fast premium entrant"),
        ("Neeman's", 105.0, 38.0, "n", "scale with losses (-23 cr)"),
        ("Yoho", 45.0, None, "unknown", "FY24 actual; FY25 target 110 (claim)"),
        ("Solethreads", 25.0, None, "n", "exited to individual Mar-26"),
        ("Chupps", 12.36, 129.0, "y", "profit without scale (PAT 0.23 cr)"),
    ]
    for row in scatter:
        ws3.append(list(row))
    autosize(ws3)

    # Tab 4 — funding & marks
    ws4 = wb.create_sheet("Funding & marks")
    fm = read("funding_marks.csv")
    hdr4 = list(fm[0].keys())
    ws4.append(hdr4)
    style_header(ws4)
    for r in fm:
        ws4.append([r.get(h, "") for h in hdr4])
    autosize(ws4)

    # Tab 5 — sources
    ws5 = wb.create_sheet("Sources")
    ws5.append(["file", "brand", "url", "basis/source_type", "parse_risk", "captured_at"])
    style_header(ws5)
    for name in ("entity_map.csv", "financials.csv", "volume_asp.csv", "funding_marks.csv"):
        for r in read(name):
            ws5.append([name, r.get("brand", ""), r.get("source_url", ""),
                        r.get("basis", r.get("source_type", "")),
                        r.get("parse_risk", ""), r.get("captured_at", "")])
    autosize(ws5)

    OUT.mkdir(exist_ok=True)
    wb.save(OUT / "revenue_ladder.xlsx")
    print(f"Wrote {OUT/'revenue_ladder.xlsx'} — ladder n={len(LADDER)}")


if __name__ == "__main__":
    main()
