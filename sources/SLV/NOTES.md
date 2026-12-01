# El Salvador (SLV) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2024: 68,148 Indigenous (by people) and 25,690 Afro-descendants. Indigenous falls from 9.9% to 1.1%. 'Don't know' and 'other' Indigenous -> `ind.central_american_indigenous_unspecified`. White 12.7% is from the 2007 census via the overlay (latam_selfid SLV revised). White people are not a separate row: they stay in the mestizo leaf and the white overlay (`taxonomy/overlays/latam_selfid.csv`, `white_share`) moves its cited share out (origin mix from `latam_white_origin.csv`).

Confidence: high.

## Sources

- BCR El Salvador, VII Censo de Poblacion 2024 (total 6,029,976): 68,148 Indigenous (Nahua-Pipil 43.2%, Lenca 20.4%, Kakawira 9.2%, Maya Ch'orti' 5.9%, Maya Poqomam 3.2%, don't know 12.6%, other 5.0%) and 25,690 Afro-descendants (El Diario de Hoy 2026, https://www.eldiariodehoy.com/noticias/nacionales/el-salvador-registra-68148-indigenas-una-cifra-marcada-por-el-rezago-social-global/88805/2026/)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_slv | 65.15 | mix.mestizo_slv | 98.44 |
| seu.spanish | 24.43 | ind.pipil | 0.49 |
| ind.lenca | 3.98 | afd.afro_salvadoran | 0.43 |
| ind.pipil | 2.98 | ind.lenca | 0.23 |
| ind.central_american_indigenous_unspecified | 1.99 | ind.central_american_indigenous_unspecified | 0.20 |
| ind.cacaopera_matagalpa | 0.99 | ind.cacaopera_matagalpa | 0.10 |
