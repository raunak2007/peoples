# Luxembourg (LUX) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

STATEC nationality on 1 January 2026 replaces the homeland-map model, which showed 23% Walloons (a GREG polygon crossing the border) and only 27% Luxembourgers (audit 4 item 9). Nationality is used as the ethnic proxy: Luxembourg nationals (53.4%) include naturalised people and dual citizens, many of Portuguese, Italian or other origin, so the Luxembourger share is an upper bound for 'ethnic Luxembourgers'. The 24 listed nationalities are taken as published; 'Other' (50,053, 7.2%) is split by UN DESA 2024 birthplace stock among the remaining origins (estimate). Brazilians are split by the IBGE 2022 colour shares. No `unk.foreign_unspecified` row, so the build adds no extra UN migrants.

Confidence: medium-high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- STATEC, population by detailed nationality, 1 January 2026 (total 690,959), as tabulated in Wikipedia 'Demographics of Luxembourg' (https://statistiques.public.lu/)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| nwe.luxembourger | 26.52 | nwe.luxembourger | 53.39 |
| nwe.walloon | 23.23 | seu.portuguese | 12.77 |
| seu.portuguese | 12.25 | nwe.french_people | 7.13 |
| nwe.french_people | 6.54 | seu.italian_people | 3.69 |
| seu.italian_people | 3.36 | nwe.belgian | 2.64 |
| nwe.belgian | 3.25 | nwe.german_people | 1.75 |
| nwe.german_people | 2.58 | seu.spanish | 1.49 |
| seu.spanish | 1.41 | eeu.romanian | 1.00 |
