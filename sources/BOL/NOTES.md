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
