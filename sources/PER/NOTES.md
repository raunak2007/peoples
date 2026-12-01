# Peru (PER) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2017, ethnic self-identification of people 12+, applied to all ages. White -> `edn.blanco_per`. 'Native Amazonian' + 'other Indigenous' -> `ind.other_amazonian` (Matsés, Murui, Bora fall to 0 from 2.1/1.2/0.7%). Other and don't know (4.4%) -> `unk.no_response`. Post-census immigrants (Venezuelans, ~5%) as `unk.foreign_unspecified`, with the census shares scaled to 95%.

Confidence: high.

## Sources

- INEI, Censos Nacionales 2017, autoidentificacion etnica (population 12+, 23,196,391
- Post-census immigrants: UN DESA International Migrant Stock 2024, 1.60M Venezuela-born (1.74M Latin America-born) in Peru, ~5% of residents, nearly all arrived after the 2017 census

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_per | 56.95 | mix.mestizo_per | 57.19 |
| ind.quechua | 21.07 | ind.quechua | 21.20 |
| seu.spanish | 7.84 | edn.blanco_per | 5.60 |
| afd.afro_peruvian | 3.41 | unk.foreign_unspecified | 5.00 |
| ind.aymara | 2.36 | unk.no_response | 4.20 |
| ind.matses | 2.13 | afd.afro_peruvian | 3.39 |

## Audit 5 (americas, 1 Dec 2026)

The 2025 census (all ages: mestizo 61.8, Quechua 17.2, white 9.0, Afro-Peruvian 6.0, Aymara 2.0, other Indigenous 1.6, other 2.1, unknown 0.4) replaces the 2017 census of people 12+. Quechua falls from 22.3% to 17.2% and Afro-Peruvian rises from 3.6% to 6.0%. Immigrants kept at 5% as before.

Confidence: high.

### Sources

- Ministerio de Cultura / INEI, Censos Nacionales 2025 (XIII de Poblacion), Identificacion etnica en el Peru, p. 2 (https://infocultura.cultura.pe/sites/default/files/item/item1_1/file/2026-11/Identificacion%20etnica%20en%20el%20Per%C3%BA.pdf)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_per | 59.16 | mix.mestizo_per | 58.71 |
| ind.quechua | 22.72 | ind.quechua | 16.30 |
| seu.spanish | 7.76 | edn.blanco_per | 8.50 |
| afd.afro_peruvian | 3.58 | afd.afro_peruvian | 5.74 |
| ind.aymara | 2.45 | unk.foreign_unspecified | 5.00 |
| mix.moreno_ven | 1.85 | unk.no_response | 2.19 |
| ind.other_amazonian | 0.62 | ind.aymara | 1.90 |
| afd.afro_venezuelan | 0.56 | ind.other_amazonian | 0.78 |
