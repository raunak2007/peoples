# Mauritius (MUS) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file (EPR 2021 sizes before). Mauritius has not asked ethnicity since 1972. Natives are set to
  Afrobarometer R9/R10 self-identification (Hindu, Muslim, Tamil, Telugu and Marathi answers -> Indo-Mauritian).
- **Sino-Mauritians** 0.23 -> 1.0% (survey 0.86-1.10%; the 1972 census had about 2.9%, cited by audit 5 but not
  re-checked). They use `eas.han.hakka` (mostly Hakka) instead of `eas.han.unspecified`.
- Franco-Mauritian kept at 2.0% (survey 0.53% from 7 respondents; likely under-covered).
- UN DESA migrants (2.2%: Indian and Bangladeshi workers, Chinese, Malagasy, French) via `unk.foreign_unspecified`.

Confidence: medium.

## Sources

- Afrobarometer merged data R9 and R10
- Statistics Mauritius, 1972 Housing and Population Census vol. I table 3 (as cited by audit 5)
- UN DESA International Migrant Stock 2024

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| sas.indo_mauritian | 68.54 | sas.indo_mauritian | 71.31 |
| mix.mauritian_creole | 27.21 | mix.mauritian_creole | 23.53 |
| edn.franco_mauritian | 2.02 | unk.foreign_unspecified | 2.17 |
| sas.bengali | 0.74 | edn.franco_mauritian | 2.00 |
| eas.han.unspecified | 0.23 | eas.han.hakka | 0.99 |
