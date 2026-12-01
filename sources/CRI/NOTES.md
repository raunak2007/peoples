# Costa Rica (CRI) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2011. 'Blanco o mestizo' is one category (`mix.mestizo_cri`); the white overlay (LAPOP 0.38, unchanged) separates whites. Foreign-born 8.97% (mostly Nicaraguan) as `unk.foreign_unspecified`, census shares scaled to the native-born. Mulato 6.7% vs Afro 1.1% now follow the census (fixes audit 3 item 27).

Confidence: high.

## Sources

- INEC Costa Rica, X Censo Nacional de Poblacion 2011 (total 4,301,712), etnia/raza and pueblo indigena, as tabulated in Wikipedia 'Demographics of Costa Rica' (CEPAL: https://celade.cepal.org/censosinfo/manuales/CR_IndicProvinciales_2011.pdf)
- Censo 2011: 385,899 foreign-born (8.97%

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_cri | 46.90 | mix.mestizo_cri | 76.14 |
| seu.spanish | 37.45 | unk.foreign_unspecified | 8.97 |
| afd.afro_costa_rican | 6.18 | mix.mulato_cri | 6.12 |
| mix.mestizo_nic | 3.16 | unk.no_response | 5.42 |
| ind.cabecar | 0.67 | afd.afro_costa_rican | 0.96 |
| afd.nicaraguan_creole | 0.67 | ind.other_isthmo_caribbean | 0.73 |

## Audit 5 (americas, 1 Dec 2026)

White (LAPOP 38%) is now a target row (`seu.white_cri` 36% + white immigrants), taken out of "blanco o mestizo". The white overlay had taken 38% of every mixed leaf, cutting mulato from the census 6.1% to 3.95% and Nicaraguan immigrants from 6.7-8.2% to 3.7%. Rename of `mix.mestizo_cri` to "Mestizo (Costa Rica)" proposed (americas_renames.csv).

Confidence: medium.

### Sources

- LAPOP AmericasBarometer 2026, Costa Rica, ETID

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_cri | 49.59 | mix.mestizo_cri | 40.14 |
| seu.spanish | 37.56 | seu.white_cri | 36.00 |
| mix.mulato_cri | 3.95 | unk.foreign_unspecified | 8.97 |
| mix.mestizo_nic | 2.56 | mix.mulato_cri | 6.12 |
| afd.afro_costa_rican | 1.05 | unk.no_response | 5.42 |
| ind.other_isthmo_caribbean | 0.84 | afd.afro_costa_rican | 0.96 |
| afd.nicaraguan_creole | 0.52 | ind.other_isthmo_caribbean | 0.73 |
| ind.bribri | 0.44 | ind.bribri | 0.39 |
