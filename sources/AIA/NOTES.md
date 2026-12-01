# Anguilla (AIA) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2011 ethnicity: Black 85.3%, Hispanic 4.9%, mixed 3.8%, white 3.2%, East Indian 1.0%, other 1.5%, unspecified 0.3%. Black split into immigrants by island of origin (UN DESA 2024 x origin Black share) and Anguillian.

Confidence: medium.

### Sources

- Anguilla Statistics Department, 2011 Census (as given in CIA World Factbook; mixed 509 = 3.8% also in UNICEF 2017 p.17)
- UN DESA International Migrant Stock 2024 for the origin split

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.anguillian | 70.21 | afd.anguillian | 71.63 |
| afd.kittitian | 6.46 | afd.kittitian | 5.82 |
| afd.jamaican | 3.19 | mix.mestizo_dom | 4.90 |
| mix.mestizo_dom | 2.97 | mix.mixed_caribbean | 3.80 |
| nwe.english | 2.77 | edn.white_west_indian | 3.20 |
| afd.montserratian | 1.66 | afd.jamaican | 3.12 |
| sas.indo_caribbean | 1.24 | afd.virgin_islander | 2.12 |
| afd.virgin_islander | 1.14 | unk.no_response | 1.80 |
