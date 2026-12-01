# Palau (PLW) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

The build filled 100% from the migrant mix (Tagalog 18%, Palauan 0%; audit 4 item 15). The 2020 census ethnic shares fix it. The Asian 21.7% is split by UN birthplace stock (mostly Filipino), Filipinos resolve through the Philippines' mix.

Confidence: medium-high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Republic of Palau 2020 Census of Population and Housing, ethnicity (2020 est. as reported by the CIA World Factbook / Wikipedia 'Demographics of Palau')

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.tagalog | 17.52 | aun.palauan | 73.00 |
| aun.bisaya | 8.92 | aun.filipino_unspecified | 17.64 |
| eas.han.unspecified | 8.45 | eas.han.unspecified | 2.84 |
| aun.ilocano | 7.80 | aun.carolinian | 2.00 |
| aun.pohnpeian | 6.89 | aun.other_micronesian | 1.40 |
| aun.cebuano | 6.63 | edn.white_usa | 1.20 |
| aun.hiligaynon | 4.17 | eas.japanese | 0.83 |
| aun.bikol | 4.01 | aun.chamorro | 0.70 |


## Audit 5 (1 Dec 2026)

Audit 5: 2020 census Table 10 shares replace the 2015 ones mislabelled 2020 (Palauan 70.60%, Asian 26.46% split by UN stock, Carolinian 1.25%).

Confidence: medium (table read from the audit report; matches CIA 2020). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Palau Office of Planning and Statistics, 2020 Census of Population and Housing, Table 10 (figures as reported by audit 5): https://www.palaugov.pw/wp-content/uploads/2022/09/2020-Census-of-Population-and-Housing.pdf
- CIA World Factbook, Palau (2020 est.: Palauan 70.6%, Asian 26.5%)
- UN DESA International Migrant Stock 2024 (Asian split)

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.palauan | 72.43 | aun.palauan | 70.60 |
| aun.tagalog | 5.15 | aun.filipino_unspecified | 21.51 |
| eas.han.unspecified | 2.82 | eas.han.unspecified | 3.46 |
| aun.cebuano | 2.29 | aun.carolinian | 1.25 |
| aun.carolinian | 1.99 | eas.japanese | 1.01 |
| aun.kapampangan | 1.72 | edn.white_usa | 0.85 |
| aun.other_micronesian | 1.39 | eas.korean_people | 0.49 |
| aun.bikol | 1.15 | aun.other_micronesian | 0.42 |
