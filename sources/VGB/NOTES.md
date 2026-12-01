# British Virgin Islands (VGB) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2010: African/Black 76.3%, Hispanic 5.5%, white 5.4%, mixed 5.3%, East Indian 2.1%, other (Asian, Syrian-Lebanese …) 5.4%. Black split into immigrants (Vincentian, Jamaican, Guyanese, Dominican, Kittitian … UN DESA 2024 x origin Black share) and Virgin Islander.

Confidence: medium.

### Sources

- Virgin Islands 2010 Population and Housing Census, ethnicity (UNSD return; CIA World Factbook)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.virgin_islander | 47.31 | afd.virgin_islander | 50.32 |
| afd.vincentian | 6.99 | afd.jamaican | 5.66 |
| afd.jamaican | 5.82 | afd.vincentian | 5.65 |
| afd.dominica | 4.14 | edn.white_west_indian | 5.40 |
| afd.kittitian | 4.13 | unk.no_response | 5.40 |
| sas.indo_caribbean | 3.59 | mix.mixed_caribbean | 5.31 |
| mix.mestizo_dom | 3.37 | mix.mestizo_dom | 4.21 |
| nwe.english | 2.92 | afd.kittitian | 3.87 |
