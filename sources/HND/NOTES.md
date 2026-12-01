# Honduras (HND) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2013 shares as given in Wikipedia (citing NDI 2017): Garífuna 43,111 from the census; the rest of 'Black' -> English-speaking Black (`afd.bay_islander`); 'other Indigenous' split by 2001 census counts. Census 'White' 7.87% is kept inside the mestizo leaf and separated by the overlay (latam_selfid HND revised to 0.0787). White people are not a separate row: they stay in the mestizo leaf and the white overlay (`taxonomy/overlays/latam_selfid.csv`, `white_share`) moves its cited share out (origin mix from `latam_white_origin.csv`).

Confidence: medium.

## Sources

- INE Honduras, XVII Censo de Poblacion 2013, as given in Wikipedia 'Demographics of Honduras' (citing NDI 2017, Derechos Humanos - El Caso de Honduras): Mestizo 82.9, White 7.87, Indigenous 7.25 (Lenca 5.46, Miskito 0.96, Ch'orti' 0.40, other 0.43), Black 1.39, other 0.24

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_hnd | 60.92 | mix.mestizo_hnd | 91.09 |
| seu.spanish | 30.15 | ind.lenca | 5.48 |
| ind.lenca | 5.11 | ind.miskitu | 0.96 |
| afd.garifuna | 1.40 | afd.bay_islander | 0.87 |
| ind.miskitu | 1.10 | afd.garifuna | 0.52 |
| ind.chorti | 0.44 | ind.chorti | 0.40 |

## Audit 5 (americas, 1 Dec 2026)

Bay Islander Creole was the whole race-question "Black" 1.39% less Garifuna (96k, more than the Bay Islands population). Now the census people count for English-speaking Blacks (12,337 = 0.15%); the other 0.72% (Black by race, no Afro people declared) goes to mestizo.

Confidence: medium.

### Sources

- INE Honduras, XVII Censo de Poblacion y Vivienda 2013, Tomo grupos poblacionales (Negro de habla inglesa 12,337; Garifuna 43,111)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_hnd | 83.40 | mix.mestizo_hnd | 91.81 |
| seu.spanish | 7.87 | ind.lenca | 5.48 |
| ind.lenca | 5.51 | ind.miskitu | 0.96 |
| ind.miskitu | 0.97 | afd.garifuna | 0.52 |
| afd.bay_islander | 0.88 | ind.chorti | 0.40 |
| afd.garifuna | 0.52 | ind.tolupan | 0.26 |
| ind.chorti | 0.40 | unk.no_response | 0.24 |
| ind.tolupan | 0.26 | afd.bay_islander | 0.15 |
