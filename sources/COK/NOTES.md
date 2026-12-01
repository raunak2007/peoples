# Cook Islands (COK) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: Census 2021 Table 1.08 replaces the homeland map plus New Zealand's settler mix for NZ-born residents. Part Cook Islands Māori uses the proposed leaf `mix.part_cook_islands_maori`.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Cook Islands Statistics Office, Census 2021 report, Table 1.08: https://stats.gov.ck/download/83/census-2021/1497/2021-census-report-with-tables-and-questionnaire.pdf

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.cook_islands_maori | 68.52 | aun.cook_islands_maori | 77.42 |
| nwe.english | 8.16 | mix.part_cook_islands_maori | 8.31 |
| aun.maori | 3.68 | pma.itaukei | 3.58 |
| nwe.scottish | 3.31 | aun.filipino_unspecified | 2.93 |
| pma.itaukei | 2.86 | unk.other_unspecified | 1.85 |
| nwe.irish | 2.64 | aun.other_polynesian | 1.79 |
| sas.indo_fijian | 1.64 | aun.maori | 1.68 |
| eas.han.unspecified | 1.55 | edn.nz_european | 1.68 |
