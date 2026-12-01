# Tuvalu (TUV) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Same failure as Kiribati: the build filled 100% from the migrant mix (Pohnpeian 30%, iTaukei 18%, Tuvaluan 0; audit 4 item 15). Mixed Tuvaluan/I-Kiribati people are split half and half.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Tuvalu Central Statistics Division, Tuvalu 2022 Census of Population and Housing, Analytical report (March 2025), p. 11, ethnicity, as cited in Wikipedia 'Demographics of Tuvalu'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.pohnpeian | 25.70 | aun.tuvaluan | 97.00 |
| pma.itaukei | 18.14 | aun.i_kiribati | 2.00 |
| aun.nauruan | 15.91 | unk.foreign_unspecified | 1.00 |
| sas.indo_fijian | 13.81 |  |  |
| aun.kosraean | 8.47 |  |  |
| seu.spanish | 4.18 |  |  |
| aun.samoan | 2.10 |  |  |
| aun.rotuman | 2.09 |  |  |


## Audit 5 (1 Dec 2026)

Audit 5: the mixed Tuvaluan/I-Kiribati 4% is kept as a category (proposed leaf `mix.tuvaluan_i_kiribati`) instead of being split half and half; Tuvaluan/Other 1% -> `mix.unspecified`.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Tuvalu Central Statistics Division, 2022 Census report, section 3.2, Figure 6: https://stats.gov.tv/download/85/population-and-housing-census/1836/tuvalu_2022_census_report

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.tuvaluan | 97.00 | aun.tuvaluan | 94.00 |
| aun.i_kiribati | 2.00 | mix.tuvaluan_i_kiribati | 4.00 |
|  |  | mix.unspecified | 1.00 |
|  |  | unk.foreign_unspecified | 1.00 |
