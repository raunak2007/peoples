# Paraguay (PRY) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Indigenous census 2022 (140,039 in 19 peoples, per-people counts from Spanish Wikipedia's transcription of INE). Paĩ Tavyterã -> Kaiowá; Manjui -> Chorote; Chamacoco and Guaná -> other Chaco (Terena falls from 3.4% to 0). Non-Indigenous -> `mix.mestizo_pry`. White people are not a separate row: they stay in the mestizo leaf and the white overlay (`taxonomy/overlays/latam_selfid.csv`, `white_share`) moves its cited share out (origin mix from `latam_white_origin.csv`).

Confidence: high.

## Sources

- Non-Indigenous population (census asks no race question) -> mestizo leaf. White people are kept inside the mestizo leaf
- INE Paraguay, IV Censo Nacional de Poblacion y Viviendas para Pueblos Indigenas 2022: 140,039 Indigenous people in 19 peoples (UNICEF Paraguay, https://www.unicef.org/paraguay/doce-datos-sobre-la-poblacion-indigena-de-paraguay)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_pry | 48.39 | mix.mestizo_pry | 97.71 |
| seu.spanish | 45.29 | ind.guarani.mbya | 0.46 |
| ind.terena | 3.38 | ind.guarani.ava | 0.36 |
| ind.guarani.mbya | 0.35 | ind.nivacle | 0.29 |
| ind.guarani.ava | 0.29 | ind.guarani.kaiowa | 0.26 |
| mix.pardo_bra | 0.29 | ind.enlhet | 0.15 |

## Audit 5 (americas, 1 Dec 2026)

Adds immigrants (UN DESA 2024: 2.5%, Brazilians the largest group, then Argentines, Koreans, Japanese); white 20% listed explicitly so the overlay does not take from Brazilian/Argentine immigrant leaves. Mennonites not separated (no census figure found; deferred).

Confidence: medium.

### Sources

- UN DESA International Migrant Stock 2024 (composition)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_pry | 77.71 | mix.mestizo_pry | 75.74 |
| seu.spanish | 20.00 | seu.white_pry | 19.50 |
| ind.guarani.mbya | 0.46 | unk.foreign_unspecified | 2.53 |
| ind.guarani.ava | 0.36 | ind.guarani.mbya | 0.44 |
| ind.nivacle | 0.29 | ind.guarani.ava | 0.35 |
| ind.guarani.kaiowa | 0.26 | ind.nivacle | 0.28 |
| ind.enlhet | 0.15 | ind.guarani.kaiowa | 0.25 |
| ind.wichi | 0.15 | ind.enlhet | 0.15 |
