# Trinidad and Tobago (TTO) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2011 categories replace the model (mixed was 28.3% vs 22.8%). Mixed African/East Indian ("Dougla", 7.66%) gets a new leaf `mix.dougla` (taxonomy/proposed/americas_new_leaves.csv). Not stated (6.2%) -> `unk.no_response` (spread over the area mix). Post-census Venezuelans (UN DESA 2024) added, census shares scaled down.

Confidence: high.

### Sources

- CSO Trinidad and Tobago, 2011 Population and Housing Census Demographic Report (chart 1.10) (https://cso.gov.tt/)
- UN DESA International Migrant Stock 2024; INE Venezuela, XIV Censo 2011 cuadro 2.11

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| sas.indo_caribbean | 33.40 | sas.indo_caribbean | 34.65 |
| afd.afro_trinidadian | 31.92 | afd.afro_trinidadian | 33.44 |
| mix.mixed_tto | 28.33 | mix.mixed_tto | 14.81 |
| seu.spanish | 1.19 | mix.dougla | 7.48 |
| mix.moreno_ven | 0.94 | unk.no_response | 6.21 |
| afd.grenadian | 0.83 | mix.moreno_ven | 1.19 |
| afd.vincentian | 0.66 | edn.blanco_ven | 1.01 |
| nwe.english | 0.30 | edn.white_west_indian | 0.64 |
