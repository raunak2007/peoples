# Cocos (Keeling) Islands (CCK) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: the homeland map left the territory 'Unknown'. Shares estimated from ABS 2021 QuickStats (multi-response ancestry, Malay at home 61.2%, Islam 65.6%).

Confidence: low. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- ABS 2021 Census QuickStats, POA6799 (Cocos (Keeling) Islands): https://www.abs.gov.au/census/find-census-data/quickstats/2021/POA6799

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| unk.unspecified | 100.00 | aun.malay | 48.00 |
|  |  | aun.javanese | 15.00 |
|  |  | edn.australian | 15.00 |
|  |  | nwe.english | 12.00 |
|  |  | unk.no_response | 4.00 |
|  |  | nwe.scottish | 3.00 |
|  |  | nwe.irish | 3.00 |
