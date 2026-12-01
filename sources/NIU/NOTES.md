# Niue (NIU) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: 2022 census Tables 3.1-3.2. Part Niuean uses the proposed leaf `mix.part_niuean`.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Niue Statistics Office, 2022 Census report, Tables 3.1-3.2: https://niuestatistics.nu/download/35/census/2793/2022-niue-census-of-population-and-housing-report.pdf

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.niuean | 55.71 | aun.niuean | 68.41 |
| nwe.english | 8.93 | mix.part_niuean | 5.31 |
|  |  | aun.tongan | 4.92 |
|  |  | aun.samoan | 4.86 |
|  |  | unk.other_unspecified | 4.48 |
|  |  | aun.tuvaluan | 4.35 |
|  |  | pma.itaukei | 4.03 |
|  |  | aun.filipino_unspecified | 1.73 |
