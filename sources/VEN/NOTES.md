# Venezuela (VEN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2011: Indigenous 2.7% (Wayuu 413,437; others split by the previous model); non-Indigenous by autorreconocimiento. White -> `edn.blanco_ven`. Afro falls from 12.0% to 3.5%.

Confidence: high.

## Sources

- INE Venezuela, XIV Censo Nacional de Poblacion y Vivienda 2011: Indigenous 724,592 of 27,227,930 (2.7%)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| seu.spanish | 43.16 | mix.moreno_ven | 50.23 |
| mix.moreno_ven | 39.29 | edn.blanco_ven | 42.44 |
| afd.afro_venezuelan | 11.95 | afd.afro_venezuelan | 3.50 |
| mix.mestizo_col | 1.66 | ind.wayuu | 1.52 |
| ind.wayuu | 1.50 | unk.no_response | 1.17 |
| ind.other_amazonian | 0.27 | ind.other_amazonian | 0.32 |

## Audit 5 (americas, 1 Dec 2026)

Adds the foreign-born (4.4%, UN DESA 2024; census 2011: 4.2%, mostly Colombians), census shares scaled to the native-born. Venezuelan emigrants abroad take Venezuela's census mix without Indigenous groups and foreigners where americas_overrides.csv says so.

Confidence: medium.

### Sources

- INE Venezuela, XIV Censo 2011 (born abroad 1,156,578)
- UN DESA International Migrant Stock 2024 (composition)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.moreno_ven | 49.96 | mix.moreno_ven | 48.00 |
| seu.spanish | 43.59 | edn.blanco_ven | 40.56 |
| afd.afro_venezuelan | 3.58 | unk.foreign_unspecified | 4.44 |
| ind.wayuu | 1.60 | afd.afro_venezuelan | 3.35 |
| ind.other_amazonian | 0.35 | ind.wayuu | 1.45 |
| ind.warao | 0.23 | unk.no_response | 1.12 |
| ind.kalina | 0.17 | ind.other_amazonian | 0.31 |
| ind.pemon | 0.14 | ind.warao | 0.20 |
