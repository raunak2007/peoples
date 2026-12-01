# Saint Lucia (LCA) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2010: Black 85.3%, mixed 10.9%, East Indian 2.2%, other/unspecified 1.7% (white 0.1% from LAPOP is taken out of other). Black split into immigrants (UN DESA 2024) and Saint Lucian.

Confidence: medium.

### Sources

- Saint Lucia Central Statistics Office, 2010 Population and Housing Census (as reproduced by UNICEF, Situation Analysis of Children in Saint Lucia p. 27, and CIA World Factbook)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.saint_lucian | 95.89 | afd.saint_lucian | 84.04 |
| sas.indo_caribbean | 0.55 | mix.mixed_caribbean | 10.90 |
| nwe.english | 0.38 | sas.indo_caribbean | 2.20 |
| afd.afro_guyanese | 0.32 | unk.no_response | 1.50 |
| afd.jamaican | 0.19 | afd.afro_guyanese | 0.33 |
| afd.barbadian | 0.19 | afd.barbadian | 0.20 |
| mix.mixed_guy | 0.17 | afd.jamaican | 0.18 |
| afd.vincentian | 0.17 | afd.vincentian | 0.13 |
