# United States Virgin Islands (VIR) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2020 replaces the model, which split US-mainland-born residents by the whole US mix (2.5% "Mexican"). Hispanic origins first (Puerto Rican 8.9%, Mexican 0.56%, other Hispanic 8.9% assumed Dominican); the non-Hispanic remainder by race (Some other race taken as Hispanic; other races scaled by the non-Hispanic share). Black split into Caribbean-born immigrants (UN DESA 2024) and Virgin Islander.

Confidence: medium.

### Sources

- US Census Bureau, 2020 Census of the US Virgin Islands, demographic profile (87,146 residents): Black alone 71.4%, White 13.3%, Asian 1.0%, AIAN 0.4%, NHPI 0.1%, Some other race 6.3%, Two or more 7.5%; Hispanic 18.4% (census.gov press releases 2022/2024; Wikipedia "Demographics of the United States Virgin Islands")
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.virgin_islander | 36.21 | afd.virgin_islander | 36.45 |
| afd.kittitian | 8.09 | edn.white_west_indian | 11.58 |
| afd.dominica | 6.83 | mix.mestizo_dom | 8.94 |
| afd.saint_lucian | 4.16 | mix.puerto_rican | 8.90 |
| afd.antiguan | 3.98 | afd.kittitian | 7.15 |
| mix.puerto_rican | 3.98 | mix.mixed_caribbean | 6.53 |
| mix.mestizo_dom | 3.72 | afd.dominica | 5.54 |
| nwe.english | 3.53 | afd.antiguan | 4.62 |
