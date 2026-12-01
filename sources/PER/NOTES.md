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
