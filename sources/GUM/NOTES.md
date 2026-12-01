# Guam (GUM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Replaces the homeland map plus UN stock, which had Filipinos at ~15%, European ancestries 21.6% (US settler mixes applied to 20k US-born) and Chuukese 0 (audit 4 item 18). Single ethnic groups are taken from the 2020 census. The 15,441 multiracial people are split by how much each group's 'alone or in combination' count exceeds its 'alone' count (estimate). White goes to `edn.white_usa` (resolved to European ancestries).

Confidence: high (single groups), low (multiracial split). Rows marked 'estimate' in `source` are not from a published table.

## Sources

- US Census Bureau, 2020 Census for Guam, ethnic origin or race (153,836), Guam Bureau of Statistics and Plans, Guam Statistical Yearbook 2021, as reproduced in Guam State Epidemiological Profile 2021, Table 7 (https://gbhwc.guam.gov/sites/default/files/2021_Epi_Profile_full_20230918.pdf)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.chamorro | 33.76 | aun.chamorro | 36.93 |
| nwe.english | 6.75 | aun.filipino_unspecified | 32.23 |
| aun.tagalog | 5.62 | edn.white_usa | 8.02 |
| nwe.irish | 5.06 | aun.chuukese | 6.68 |
| aun.pohnpeian | 4.82 | eas.korean_people | 2.23 |
| nwe.german_people | 4.27 | unk.other_unspecified | 2.23 |
| aun.ilocano | 2.98 | aun.other_micronesian | 2.22 |
| aun.bisaya | 2.88 | eas.han.unspecified | 1.45 |


## Audit 5 (1 Dec 2026)

Audit 5: 'Two or more ethnic origins or races' 15,441 is kept as `mix.unspecified` instead of the estimated split. Han on the map (2.6% vs 1.45% target) was inflated by the multiracial 'other' share and by the Philippine export mix (EPR Han 1.5%), both fixed; 'Other Asian 1,600' still resolves to the Asian groups.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- US Census Bureau, 2020 Census for Guam, Guam Statistical Yearbook 2021 as reproduced in Guam State Epidemiological Profile 2021, Table 7: https://gbhwc.guam.gov/sites/default/files/2021_Epi_Profile_full_20230918.pdf

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.chamorro | 38.03 | aun.chamorro | 32.82 |
| aun.tagalog | 8.72 | aun.filipino_unspecified | 29.12 |
| aun.chuukese | 6.97 | mix.unspecified | 10.04 |
| aun.bisaya | 5.04 | edn.white_usa | 6.82 |
| nwe.english | 4.24 | aun.chuukese | 6.68 |
| aun.ilocano | 3.09 | eas.korean_people | 2.23 |
| eas.korean_people | 3.00 | aun.other_micronesian | 2.22 |
| eas.han.unspecified | 2.57 | eas.han.unspecified | 1.45 |
