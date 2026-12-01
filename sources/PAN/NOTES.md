# Panama (PAN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2023 (INEC Cuadros 26 and 37). The Afro-descendant question is separate from the Indigenous one; all 1,286,857 who answered yes are Afro here, including 'moreno' (207,830) and 'otro grupo afrodescendiente' (629,045): the owner may prefer to send those two to mestizo (audit 3 item 21). White people are not a separate row: they stay in the mestizo leaf and the white overlay (`taxonomy/overlays/latam_selfid.csv`, `white_share`) moves its cited share out (origin mix from `latam_white_origin.csv`).

Confidence: high.

## Sources

- INEC Panama, Censos de Poblacion y Vivienda 2023 (total 4,064,780): Cuadro 26 poblacion indigena por grupo (https://www.inec.gob.pa/archivos/P0705547520240206085242Cuadro%2026.pdf) and Cuadro 37 poblacion afrodescendiente por grupo (https://www.inec.gob.pa/archivos/P0705547520240206112934Cuadro%2037.pdf)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_pan | 51.91 | mix.mestizo_pan | 51.19 |
| seu.spanish | 15.28 | afd.afro_panamanian.unspecified | 30.98 |
| ind.ngabe | 7.41 | ind.ngabe | 10.94 |
| afd.afro_panamanian.unspecified | 6.45 | ind.guna | 2.76 |
| afd.afro_panamanian.colonial | 4.30 | ind.embera | 1.27 |
| afd.afro_panamanian.antillean | 3.58 | ind.other_isthmo_caribbean | 1.14 |

## Audit 5 (americas, 1 Dec 2026)

Adds the foreign-born (about 249,000 = 6.1% in the 2023 census; UN DESA 2024 origins: Venezuela, Colombia, China, United States, Nicaragua …); census shares scaled to the native-born. White (6.7%, CIA) listed explicitly so the white overlay does not take from immigrant leaves. Chinese-born residents now appear; descendants (estimates 50,000-300,000, no census category) are not added.

Confidence: medium.

### Sources

- INEC Panama, Censo 2023, population born abroad (preliminary, via Panama America)
- UN DESA International Migrant Stock 2024 (composition)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_pan | 44.49 | mix.mestizo_pan | 41.77 |
| afd.afro_panamanian.unspecified | 30.98 | afd.afro_panamanian.unspecified | 29.08 |
| ind.ngabe | 10.94 | ind.ngabe | 10.27 |
| seu.spanish | 6.70 | seu.white_pan | 6.29 |
| ind.guna | 2.76 | unk.foreign_unspecified | 6.13 |
| ind.embera | 1.27 | ind.guna | 2.59 |
| ind.other_isthmo_caribbean | 1.14 | ind.embera | 1.19 |
| ind.bugle | 0.60 | ind.other_isthmo_caribbean | 1.07 |
