# Chile (CHL) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2024 replaces EPR 2021 sizes: Indigenous peoples (11.4%: Mapuche 8.8, Aymara 1.0, Diaguita 0.8, others 0.8 split by 2017 counts), Chango (11,795) and Afro-descendants (13,791), and the foreign-born (8.7%, UN DESA origins). White (LAPOP 47.5%) is listed as `seu.white_chl` so the white overlay no longer takes 55% of every mixed leaf, which had removed most Venezuelan, Peruvian, Colombian and Bolivian immigrants. Quechua and Aymara counts include immigrants, so Bolivian and Peruvian migrants get a mix without Indigenous groups (americas_overrides.csv).

Confidence: high (census), medium (white/mestizo).

### Sources

- INE Chile, Censo de Poblacion y Vivienda 2024 (18,480,432; pueblos originarios release June 2025: Mapuche 1,623,073, Aymara 178,637, Diaguita 153,231; all Indigenous about 2,105,863 = 11.4%) (https://censo2024.ine.gob.cl/)
- INE Chile, Censo 2024, Reporte de participacion intercultural (tables 2 and 19)
- INE Chile, Censo 2017, pueblos originarios
- LAPOP AmericasBarometer 2026 (white share)
- UN DESA International Migrant Stock 2024 (composition)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| seu.spanish | 47.03 | seu.white_chl | 45.50 |
| mix.mestizo_chl | 36.82 | mix.mestizo_chl | 34.33 |
| ind.mapuche | 9.15 | ind.mapuche | 8.78 |
| ind.aymara | 1.43 | unk.foreign_unspecified | 8.70 |
| afd.haitian | 0.88 | ind.aymara | 0.97 |
| ind.quechua | 0.79 | ind.diaguita | 0.83 |
| ind.diaguita | 0.70 | ind.quechua | 0.20 |
| mix.moreno_ven | 0.41 | ind.atacameno | 0.18 |
