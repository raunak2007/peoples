# Bolivia (BOL) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2024: 38.7% (4,302,484) identify with an Indigenous or Afro-Bolivian people; Quechua and Aymara counts published; Afro >25,000. The other peoples are not yet published per people, so their 9.3% is split by the 2012 census shares (Chiquitano 1.27, Guaraní 0.85, others 2.48) and 'others' by the previous model. People with no Indigenous/Afro identity -> `mix.mestizo_bol` (owner rule). White people are not a separate row: they stay in the mestizo leaf and the white overlay (`taxonomy/overlays/latam_selfid.csv`, `white_share`) moves its cited share out (origin mix from `latam_white_origin.csv`).

Confidence: high.

## Sources

- INE Bolivia, Censo de Poblacion y Vivienda 2024: 4,302,484 (38.7%) self-identify with a nacion o pueblo indigena originario campesino or Afro-Bolivian
- Censo 2024: 'mas de 25.000' Afro-Bolivians (eju.tv, Jun 2026), of 11,365,333

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_bol | 31.75 | mix.mestizo_bol | 61.30 |
| ind.quechua | 30.58 | ind.quechua | 14.81 |
| ind.aymara | 24.65 | ind.aymara | 14.35 |
| seu.spanish | 9.21 | ind.chiquitano | 2.57 |
| ind.chiquitano | 1.33 | ind.mojeno | 1.90 |
| ind.guarani.chiriguano | 0.53 | ind.guarani.chiriguano | 1.72 |

## Audit 5 (americas, 1 Dec 2026)

The 2024 census table by people (INE cuadro 3.09.09.06, published per department/municipality) replaces the 2012 shares used for lowland peoples. The earlier file gave the whole non-Quechua/Aymara remainder (9.3%) to lowland leaves; it is mostly the 544,984 "otras declaraciones" (generic campesino/originario answers), now `unk.no_response` (spread over each area's mix). Andean nations under the 50,000/0.5% threshold for a leaf (Chichas 29,561, Qhara Qhara 20,323, Kallawaya 15,384 …) -> `ind.other_andean`; Tsimane' 22,343 and other small lowland peoples -> `ind.other_amazonian`. White 5% (CIA) listed explicitly as `seu.white_bol`.

Confidence: high.

### Sources

- INE Bolivia, Censo de Poblacion y Vivienda 2024, cuadro 3.09.09.06, poblacion que declara autoidentificacion segun listado referencial de nacion pueblo indigena originario campesino y afroboliviano (https://nimbus.ine.gob.bo/index.php/s/ADWHk8B7ZFWKxqP)
- CIA World Factbook, Bolivia (white 5%)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_bol | 56.30 | mix.mestizo_bol | 57.14 |
| ind.quechua | 14.81 | ind.quechua | 14.51 |
| ind.aymara | 14.35 | ind.aymara | 14.06 |
| seu.spanish | 5.00 | seu.white_bol | 5.00 |
| ind.chiquitano | 2.57 | unk.no_response | 4.85 |
| ind.mojeno | 1.90 | ind.guarani.chiriguano | 0.91 |
| ind.guarani.chiriguano | 1.72 | ind.other_andean | 0.90 |
| ind.other_amazonian | 0.85 | ind.chiquitano | 0.87 |
