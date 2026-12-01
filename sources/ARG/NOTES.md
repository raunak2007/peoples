# Argentina (ARG) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2022 Indigenous peoples (1,306,730) and Afro-descendants (302,936) and foreign-born (4.2%) replace the EPR/homeland-map model, which put 183k Kawésqar (census: 10), 55k Chorote (3,238), 18k Terena (none) in Argentina and under-counted Guaraní, Diaguita and Wichí. The remainder is `edn.argentine`, split into White Argentine and Mestizo (Argentina) by the settler rule (D-039/D-041). Peoples under 10,000 and unspecified -> `ind.unspecified`. Quechua and Aymara counts include immigrants, so Bolivian and Peruvian migrants get a mix without Indigenous groups (taxonomy/proposed/americas_overrides.csv).

Confidence: high.

### Sources

- INDEC, Censo Nacional de Poblacion, Hogares y Viviendas 2022, poblacion indigena o descendiente de pueblos indigenas u originarios (1,306,730 = 2.9% of residents in private households), grafico 8 / pueblo table (as tabulated in Wikipedia "Indigenous peoples in Argentina" and audit 5)
- INDEC, Censo 2022, poblacion afrodescendiente (302,936)
- INDEC, Censo 2022, poblacion nacida en el extranjero (1,933,463)
- UN DESA International Migrant Stock 2024 (composition)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_arg | 40.77 | edn.argentine | 92.28 |
| seu.italian_people | 26.96 | unk.foreign_unspecified | 4.20 |
| seu.spanish | 19.56 | ind.unspecified | 1.01 |
| eeu.unspecified | 2.90 | afd.afro_argentine | 0.66 |
| nwe.french_people | 2.54 | ind.mapuche | 0.35 |
| nwe.german_people | 0.83 | ind.guarani.unspecified | 0.30 |
| nwe.british_unspecified | 0.69 | ind.diaguita | 0.20 |
| mix.mestizo_pry | 0.55 | ind.qom | 0.18 |
