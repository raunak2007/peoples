# Guatemala (GTM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2018 (INE). Maya 41.7% by linguistic community: K'iche' 27.1, Q'eqchi' 22.1, Kaqchikel 17.2, Mam 13.6 (INE Compendio de pueblos 2018); other Maya 19.7% split by the previous model. Extranjero 0.24% -> `unk.foreign_unspecified`. White people are not a separate row: they stay in the mestizo leaf and the white overlay (`taxonomy/overlays/latam_selfid.csv`, `white_share`) moves its cited share out (origin mix from `latam_white_origin.csv`).

Confidence: high.

## Sources

- INE Guatemala, XII Censo Nacional de Poblacion 2018, pueblo de pertenencia: Ladino 56.0, Maya 41.7, Xinka 1.77, Afrodescendiente 0.19, Garifuna 0.13, extranjero 0.24 (censopoblacion.gt
- INE Guatemala, Compendio estadistico de pueblos 2018: Maya by comunidad linguistica K'iche' 27.1%, Q'eqchi' 22.1%, Kaqchikel 17.2%, Mam 13.6%, Tektiteko/Mopan/Uspanteko 0.1% each

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.ladino_gtm | 44.24 | mix.ladino_gtm | 55.98 |
| ind.kiche | 13.84 | ind.kiche | 11.30 |
| ind.qeqchi | 9.74 | ind.qeqchi | 9.21 |
| ind.kaqchikel | 8.71 | ind.kaqchikel | 7.17 |
| ind.mam | 7.17 | ind.mam | 5.67 |
| seu.spanish | 3.66 | ind.qanjobal | 1.82 |

## Audit 5 (americas, 1 Dec 2026)

Awakateko, Chalchiteko and Sakapulteko (leaves exist) and Sipakapense (no leaf; 17,373 -> `ind.other_mesoamerican`) take their census counts; the total is taken from the five equal "previous model" blocks (Akateko, Chuj, Popti', Poqomam, Ch'orti'). The other Maya communities still need the full census table (Ch'orti', Poqomchi', Q'anjob'al, Achi, Popti'; audit 5 deferred).

Confidence: medium.

### Sources

- INE Guatemala, Censo 2018, Compendio estadistico, section 1.4, poblacion maya por comunidad linguistica

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.ladino_gtm | 52.37 | mix.ladino_gtm | 55.98 |
| ind.kiche | 11.30 | ind.kiche | 11.30 |
| ind.qeqchi | 9.21 | ind.qeqchi | 9.21 |
| ind.kaqchikel | 7.17 | ind.kaqchikel | 7.17 |
| ind.mam | 5.67 | ind.mam | 5.67 |
| seu.spanish | 3.67 | ind.qanjobal | 1.82 |
| ind.qanjobal | 1.82 | ind.xinka | 1.77 |
| ind.xinka | 1.77 | ind.achi | 1.37 |
