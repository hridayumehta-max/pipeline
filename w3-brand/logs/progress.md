# W3 brand quality — progress log

Chronological, timestamped. Read this first on any restart.

## Network posture (checked 2026-07-17T10:05Z, within first 10 min per brief)

Direct HTTPS blocked at proxy CONNECT layer (403) for **all** target hosts:
amazon.in, flipkart.com, meesho.com, chupps.com, instagram.com,
trends.google.com, mouthshut.com, consumercomplaints.in, trustpilot.com,
youtube.com. Identical posture to W2 run (which also confirmed WebFetch 403
on the same hosts). **WebSearch snippets are the only data channel.**
Consequence: every numeric row this run produces is tagged
`source_channel=websearch_snippet`, `must_verify_live=y`. Google Trends
numeric series is unobtainable → logged as gap; substituting third-party
coverage counts.

## Timeline

- `2026-07-17T10:05Z` scaffold: w3-brand/{data,outputs,scripts,logs} created. Task list #7–#12 registered.
- `2026-07-17T10:05Z` network posture logged (above). Falling back to WebSearch per operating rule 3.
- `2026-07-17T10:06Z` brand seed: reusing w2-pricing/data/brands.csv (78 brands). Tier-1 workup: Chupps, Neemans, Crocs, Skechers(Foamies), Yoho, Solethreads, Doctor Extra Soft. Tier-2: Kraasa, Bersache, Roadster, HRX, Bahamas/Relaxo, Sparx, Campus, ADDA, Freetoes, NoStrain.
- `2026-07-17T10:12Z` Phase 1 census: 43 rows written to data/ratings_census.csv across 14 brands × 6 platforms. Headline asymmetry: Crocs Baya 4.2★/22,377 (Amazon.in); Doctor Extra Soft 4.0★/59.5K + 4.0★/27.1K + 4.2★/5.9K with 100–500+/mo "bought" badges; HRX clogs 3.9★/2,003 w/ full star dist; Neemans Cushers 3.5★/366; Solethreads top Myntra SKU 392 reviews; vs **Chupps best-found SKU = MI slider 4.3★/37 (Flipkart)**. Chupps Meesho: storefront ~69 products / ~2,824 aggregate ratings (brief-verified), per-SKU averages LOW (3.03, 2.25 observed). Amazon.in Chupps listings mostly zero/near-zero reviews per snippet.
- `2026-07-17T10:12Z` GAP: Myntra per-SKU rating counts for Chupps not exposed in snippets (Myntra renders ratings client-side). Star distributions only for HRX. Velocity computable nowhere except Amazon "bought past month" badges (DES only). All rows must_verify_live=y except Meesho aggregate (briefed as live-verified).
- `2026-07-17T10:20Z` Phase 2 themes: 40 coded rows → data/review_themes.csv. Chupps codable fragments ~18 (TARGET ≥100 NOT MET via snippets — logged). Comps covered via Amazon aggregate mention-rollups: DES comfort 2450/372 (87% pos, n=2822), DES quality 2547/542, Neemans quality 26/8 + durability neg, Yoho Eclipse quality 113/112 (50/50), Crocs comfort/durability strongly pos. ERGO-Charge: zero independent validation found (brand copy only). Rahane recovery line: zero reviews (Apr-2026 launch). Meesho stars 2.25–3.03 vs Flipkart 4.1–4.3 → cross-channel quality flag.
- `2026-07-17T10:25Z` Phase 3 presence: data/brand_presence.csv. IG: Crocs India 654K / Neemans 550K / Campus 207K / Yoho 111K / Bersache 83K / Solethreads 48K / **Chupps 23K** / Kraasa 15K / DES 3.8K. Chupps earned media last 12mo ≈ 8 articles, all funding-driven. Google Trends: BLOCKED — gap. Tracxn shows $6.2M/13 rounds vs Screen's $2.6M — reconcile in W1/W6. Chupps IG has "100th store" campaign reel — route claim to W4.
- `2026-07-17T10:28Z` Phase 4 trust: data/trust_signals.csv. Chupps 14d return+refund = most generous in set; NO complaint-board presence found. Neemans: MouthShut 1.78/5, exchange-only no-refund, service-failure complaints. Skechers: no online exchange. Crocs: 10d, 20-22 business day refunds. Own-site curation flags: Chupps (only-positives widget vs Meesho 2.25–3.03), Neemans (Judge.me vs 3.5 Amazon).
- `2026-07-17T10:35Z` Phase 5: compile_scorecard.py written+run → outputs/brand_scorecard.xlsx (6 tabs). Composite ranks (n=7, weights in legend): Crocs 8.03 / Chupps 6.68 / DES 6.64 / Skechers 5.37 / Solethreads 5.04 / Neemans 4.90 / Yoho 3.56. INTEGRITY NOTE: Chupps' rank-2 rests on n=49 Flipkart ratings + policy score; Meesho low-star observations excluded from weighted avg because counts missing. Memo drafted: outputs/W3_findings_memo.md. H1 MIXED / H2 INSUFFICIENT / H3 REFUTED-directional / H4 MIXED / H5 INSUFFICIENT.

## Gaps for live re-verification (priority order)
1. Meesho full storefront census (69 SKUs, per-SKU stars+counts+review text)
2. Chupps ≥100-review corpus across Flipkart/Amazon/Myntra
3. Myntra per-SKU rating counts (client-side rendered)
4. Google Trends 24-mo India 5-brand series (H4 search leg)
5. IG engagement rates last-10 posts, Tier-1
6. Skechers India social; DES returns policy
