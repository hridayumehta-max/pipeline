# W2b competitive scale — progress log

## Network posture (2026-07-17T10:50Z, within first 10 min)

Direct HTTPS to financial-data hosts tested at start; see line below for
results. W2/W3 established that all Indian commerce/social hosts 403 at the
proxy CONNECT layer and WebSearch snippets are the reliable channel. This
workstream is desk research and is designed to survive on WebSearch alone.

## Timeline

- `2026-07-17T10:50Z` scaffold: w2b-scale/{data,outputs,scripts,logs} created. Tasks #13–#16 registered. Reference numbers from brief all tagged source_type=briefed pending independent re-verification (NO EXEMPTIONS rule 4).
- `2026-07-17T10:51Z` posture result: 7/7 financial-data hosts (BSE, NSE, Tofler, Entrackr, Inc42, ICRA, CRISIL) → CONNECT 403. WebSearch-only, as expected. Every numeric row will carry source_channel=websearch_snippet, must_verify=y.
- `2026-07-17T10:56Z` Phase 1+2: entity_map.csv (27 rows) + financials.csv (44 rows). Key re-verifications vs brief: Crocs India FY25 = Rs 558 cr (-7%) PAT 16.2 cr — briefed band upgraded to point estimate; Neemans FY25 Rs 105 cr ops / -23 cr confirmed (mca_press) + full FY23/FY24 series; Chupps Tracxn Rs 10-50 cr band + 122% CAGR triangulates audited 12.36; Relaxo 2,816.6 (-4.3%); Bata 3,488.8; Campus 1,593 + 24.9M pairs ASP 639; Skechers India 1,970 (FY25, press); Aqualite 801 (Infomerics, from 922 FY23); Paragon 1,801 (CARE); Birkenstock India 227 (+31%); Khadims 418 (938-cr Q4 snippet REJECTED as parse artifact); Liberty FY26 740; Puma/Adidas/Nike CY24 anchors 3,274/3,114/1,380.
- `2026-07-17T10:57Z` Traps handled: Bahamas/Flite/Sparx = Relaxo brands, no split found (logged in volume_asp); Roadster/HRX = Myntra labels, GMV claim only (Rs ~850 cr, gmv_claim); DES entity Rs 2.19 cr vs 92K ratings = UNRESOLVED CONFLICT (headline anomaly); easyspirit.com collision avoided. Yoho "Shark Tank alum" (pod folklore) NOT confirmed — flagged.
- `2026-07-17T11:00Z` Phase 3: volume_asp.csv (11 rows). Relaxo ~19 cr pairs verified band → ASP ~148 → open-footwear-relevant ~Rs 2,253 cr. Campus 24.9M pairs/639 ASP audited. Open-relevant column computed with labeled catalog-share proxies.
- `2026-07-17T11:02Z` Phase 4: funding_marks.csv (12 rows). Neemans Rs 439 cr post-money CONFIRMED independently (Series B2 Rs 35.5 cr @ Rs 6,465/sh, 4.2x). Chupps funding conflict: Tracxn $6.2M/13 rounds/88 investors vs Screen $2.6M — flagged for PAS-3 reconciliation. Solethreads exit terms undisclosed. DES constructed GMV floor: 1,000 units/mo × Rs 650 × 12 = Rs 0.78 cr/yr from 3 listings (floor only; conflict unresolved).
- `2026-07-17T11:05Z` Phase 5: compile_ladder.py → outputs/revenue_ladder.xlsx (5 tabs, ladder n=21, multiple-of-Chupps as in-sheet formulas). Memo: outputs/W2b_findings_memo.md. H1 SUPPORTED / H2 REFUTED-directional / H3 SUPPORTED+INSUFFICIENT(FY26) / H4 SUPPORTED / H5 INSUFFICIENT (DES conflict).

## Paid-database items before IC (priority)
1. DES Tofler (resolve 2.19 cr vs 92K-ratings conflict)  2. Chupps PAS-3 history ($2.6M vs $6.2M)  3. Neemans entity+FY25  4. Crocs India FY25 filing direct  5. Solethreads transfer terms  6. Yoho FY25 actuals  7. VKC/Walkaroo current  8. Liberty FY25 FY; Skechers confirmation
