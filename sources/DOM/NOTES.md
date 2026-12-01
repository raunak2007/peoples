# Dominican Republic (DOM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2022 colour categories replace the CIA-based model (indio/mestizo 58.7%, Afro-Dominican 14.6%). Moreno and mulato (29.9%) get a new leaf `mix.moreno_dom` (taxonomy/proposed/americas_new_leaves.csv). Haitian-origin residents (7.1%, ENI-2017) are taken out of negro and moreno/mulato in proportion; Venezuelans (UN DESA 2024) out of indio/mestizo. Census figures are for ages 12+, applied to all ages. Where "moreno" belongs (mixed or Black) is contested; it is shown under Mestizo and mixed.

Confidence: medium.

### Sources

- ONE, X Censo Nacional de Poblacion y Vivienda 2022, vol. III cuadro 12 (population 12+, colour/features): indio 34.2, moreno 26.1, blanco 18.7, mestizo 7.7, negro 7.5, mulato 3.8, asiatico 0.3, otro 0.3, NS/NR 1.4 (Wikipedia "2022 Dominican Republic census" cites it)
- ONE, ENI-2017 (Segunda Encuesta Nacional de Inmigrantes)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_dom | 58.74 | mix.mestizo_dom | 40.82 |
| seu.spanish | 18.46 | mix.moreno_dom | 24.22 |
| afd.afro_dominican | 14.58 | edn.blanco_dom | 18.70 |
| afd.haitian | 7.13 | afd.haitian | 7.10 |
| mix.moreno_ven | 0.42 | afd.afro_dominican | 6.08 |
| afd.afro_venezuelan | 0.14 | unk.no_response | 1.70 |
| seu.italian_people | 0.05 | mix.moreno_ven | 0.57 |
| eas.han.unspecified | 0.04 | edn.blanco_ven | 0.48 |
