# Nauru (NRU) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Census 2021 ethnicity replaces the homeland map plus UN stock (which added Iranians, Azerbaijanis and Sri Lankans from the closed refugee centre).

Confidence: high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Nauru Bureau of Statistics, 2021 Population and Housing Census (11,680), ethnicity, as tabulated in Wikipedia 'Demographics of Nauru'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.nauruan | 86.15 | aun.nauruan | 92.08 |
| aun.pohnpeian | 2.39 | aun.i_kiribati | 2.35 |
| eas.han.unspecified | 2.35 | pma.itaukei | 2.17 |
| iac.persian_people | 1.75 | unk.foreign_unspecified | 1.39 |
| sas.sinhalese | 0.98 | edn.australian | 1.18 |
| pma.itaukei | 0.93 | aun.tuvaluan | 0.68 |
| iac.azerbaijani | 0.81 | eas.han.unspecified | 0.14 |
| pma.solomon_islander | 0.68 |  |  |


## Audit 5 (1 Dec 2026)

Audit 5: rebuilt from the 2021 census Person Table 1 (the earlier Wikipedia figures differed: Fijian 254 vs 153, other 162 vs 24). 'Australian' (18) is shown as English so no stray Australian-mix leaf (Croat) appears. No UN stock is added.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Nauru Bureau of Statistics, 2021 Census Person Tables, Table 1: https://stats.gov.nr/download/49/2021/358/person-tables-1-36.pdf

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.nauruan | 92.49 | aun.nauruan | 94.57 |
| aun.i_kiribati | 2.36 | aun.i_kiribati | 2.23 |
| pma.itaukei | 2.27 | pma.itaukei | 1.31 |
| eeu.croat | 0.84 | aun.tuvaluan | 0.58 |
|  |  | pma.solomon_islander | 0.36 |
|  |  | unk.other_unspecified | 0.21 |
|  |  | aun.tongan | 0.16 |
|  |  | nwe.english | 0.15 |
