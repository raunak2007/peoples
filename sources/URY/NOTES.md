# Uruguay (URY) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Principal ancestry (2011 census, exclusive answers) replaces the EPR/overlay model: adds Indigenous descent (2.4%, no own leaf: `ind.unspecified`); Afro-Uruguayan becomes 4.6% (principal ancestry; 8.1% in 2011 and 10.6% in 2023 name it as any ancestry). Immigrants from UN DESA 2024.

Confidence: high.

### Sources

- INE Uruguay, Censo 2011, ascendencia principal (Cabella, Nathan and Tenenbaum 2013, Atlas sociodemografico, cuadro 1): blanca 90.7, afro o negra 4.8, indigena 2.4, asiatica 0.2, otra 0.2, ninguna principal 1.7
- INE Uruguay, Censo 2023, Anuario estadistico nacional 2025 table 2.1.4 (any ancestry: white 88.0, Afro 10.6, Indigenous 6.4)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| seu.italian_people | 47.69 | edn.blanco_ury | 86.66 |
| seu.spanish | 42.19 | afd.afro_uruguayan | 4.59 |
| afd.afro_uruguayan | 7.46 | unk.foreign_unspecified | 4.45 |
| mix.mestizo_arg | 0.52 | ind.unspecified | 2.29 |
| mix.moreno_ven | 0.47 | unk.no_response | 1.82 |
| mena.ashkenazi | 0.41 | eas.han.unspecified | 0.19 |
| mix.pardo_bra | 0.26 |  | 0.00 |
| seu.portuguese | 0.18 |  | 0.00 |
