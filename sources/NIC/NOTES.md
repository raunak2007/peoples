# Nicaragua (NIC) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

No census race data (2005 census: 8.6% in Indigenous peoples/ethnic communities). CIA shares. Black 9% split Creole/Garífuna by the previous model; Amerindian 5% split by approximate 2005 census counts per people (not re-verified; low confidence). White people are not a separate row: they stay in the mestizo leaf and the white overlay (`taxonomy/overlays/latam_selfid.csv`, `white_share`) moves its cited share out (origin mix from `latam_white_origin.csv`).

Confidence: low-medium.

## Sources

- CIA World Factbook, Nicaragua: 'Mestizo 69%, White 17%, Black 9%, Amerindian 5%' (via Wikipedia 'Demographics of Nicaragua'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_nic | 60.00 | mix.mestizo_nic | 86.00 |
| seu.spanish | 25.74 | afd.nicaraguan_creole | 7.65 |
| afd.nicaraguan_creole | 7.61 | ind.miskitu | 2.66 |
| ind.miskitu | 3.48 | afd.garifuna | 1.35 |
| afd.garifuna | 1.34 | ind.chorotega | 1.01 |
| ind.other_isthmo_caribbean | 1.29 | ind.sutiava | 0.44 |

## Audit 5 (americas, 1 Dec 2026)

Census 2005 peoples replace the CIA split of "Black 9%" between Creole (7.65%, 532k) and Garifuna (1.35%): the census counts 19,890 Creoles (0.39%) and 3,271 Garifuna (0.06%). Adds Mestizo de la Costa Caribe (112,253, 2.2%; leaf `mix.mestizo_costa_caribe`). The census has no race question, so Afro-Nicaraguans who declared no community are inside mestizo. White 17% (CIA, as before) is listed explicitly. "Otro"/"no sabe" answers to the people question (about 1.6%) stay in mestizo. Fixes Nicaraguan migrants abroad (Costa Rica's 27k "Nicaraguan Creole").

Confidence: high (peoples), low (white/mestizo split).

### Sources

- INIDE Nicaragua, VIII Censo de Poblacion y IV de Vivienda 2005, Resumen Censal, tabla 1.13 (pueblo indigena o comunidad etnica; https://www.inide.gob.ni/docu/censos2005/ResumenCensal/Resumen2.pdf)
- CIA World Factbook, Nicaragua (White 17%)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_nic | 69.00 | mix.mestizo_nic | 75.94 |
| seu.spanish | 17.00 | seu.white_nic | 17.00 |
| afd.nicaraguan_creole | 7.65 | ind.miskitu | 2.35 |
| ind.miskitu | 2.66 | mix.mestizo_costa_caribe | 2.18 |
| afd.garifuna | 1.35 | ind.chorotega | 0.89 |
| ind.chorotega | 1.01 | ind.sutiava | 0.39 |
| ind.sutiava | 0.44 | afd.nicaraguan_creole | 0.39 |
| ind.cacaopera_matagalpa | 0.34 | ind.cacaopera_matagalpa | 0.30 |
