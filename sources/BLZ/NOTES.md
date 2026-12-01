# Belize (BLZ) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Census 2022 replaces EPR/homeland shares (no East Indians, Mennonites only as 1.7% German; audit 4 item 22). Hispanic immigrants are taken out of 'Mestizo/Hispanic' by UN birthplace stock so that Guatemalans, Salvadorans, Hondurans and Mexicans keep their own leaves (estimate). Mennonites go to `nwe.german_people` (no Mennonite leaf).

Confidence: high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Statistical Institute of Belize, Population and Housing Census 2022 (397,483), ethnic group, as tabulated in Wikipedia 'Demographics of Belize'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_blz | 44.48 | mix.mestizo_blz | 40.63 |
| afd.belizean_kriol | 22.52 | afd.belizean_kriol | 25.19 |
| ind.qeqchi | 6.60 | ind.qeqchi | 6.60 |
| afd.garifuna | 5.37 | mix.ladino_gtm | 4.47 |
| mix.ladino_gtm | 3.14 | ind.mopan | 4.01 |
| ind.mopan | 2.95 | afd.garifuna | 3.99 |
| seu.spanish | 1.99 | nwe.german_people | 3.84 |
| mix.mestizo_slv | 1.74 | mix.mestizo_slv | 2.79 |

## Audit 5 (americas, 1 Dec 2026)

Mennonites (a census ethnic group, 3.84%) move from German to the proposed leaf `nwe.mennonite`. East Indian stays at the 2022 census 1.5% (the 3.9% quoted by audit 5 is the 2010 census).

Confidence: high.

### Sources

- Statistical Institute of Belize, 2022 Population and Housing Census, Key Findings Report, ethnicity table

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_blz | 41.12 | mix.mestizo_blz | 40.63 |
| afd.belizean_kriol | 25.50 | afd.belizean_kriol | 25.19 |
| ind.qeqchi | 6.72 | ind.qeqchi | 6.60 |
| mix.ladino_gtm | 4.51 | mix.ladino_gtm | 4.47 |
| ind.mopan | 4.08 | ind.mopan | 4.01 |
| nwe.german_people | 4.03 | afd.garifuna | 3.99 |
| afd.garifuna | 4.01 | nwe.mennonite | 3.84 |
| mix.mestizo_slv | 2.78 | mix.mestizo_slv | 2.79 |
