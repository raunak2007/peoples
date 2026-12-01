# Norfolk Island (NFK) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: the whole island was Pitcairn/Norfolk Islander. Shares estimated from ABS 2021 QuickStats (ancestry up to two per person, birthplace).

Confidence: low. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- ABS 2021 Census QuickStats, SAL90004 (Norfolk Island): https://www.abs.gov.au/census/find-census-data/quickstats/2021/SAL90004

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| mix.pitcairn_norfolk | 100.00 | mix.pitcairn_norfolk | 32.00 |
|  |  | nwe.english | 22.00 |
|  |  | edn.australian | 20.00 |
|  |  | nwe.scottish | 7.00 |
|  |  | edn.nz_european | 6.00 |
|  |  | nwe.irish | 5.00 |
|  |  | unk.no_response | 4.90 |
|  |  | aun.filipino_unspecified | 1.60 |
