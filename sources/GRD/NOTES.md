# Grenada (GRD) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2021 (preliminary): African 85.4%, mixed 10.1%, East Indian 1.4%, white 0.9%, Indigenous 0.2%, other 0.4%, not stated 1.6%. (2011: African 82.4, mixed 13.3, East Indian 2.2.) Black split into immigrants (UN DESA 2024) and Grenadian.

Confidence: medium.

### Sources

- Grenada Central Statistical Office, 2021 Census preliminary results, table 16 (non-institutional residents)
- CIA World Factbook, Grenada (2011 census)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.grenadian | 95.78 | afd.grenadian | 83.59 |
| sas.indo_caribbean | 0.81 | mix.mixed_caribbean | 10.10 |
| afd.afro_trinidadian | 0.65 | unk.no_response | 2.00 |
| mix.mixed_tto | 0.52 | sas.indo_caribbean | 1.40 |
| afd.vincentian | 0.36 | edn.white_west_indian | 0.90 |
| seu.spanish | 0.25 | afd.afro_trinidadian | 0.68 |
| afd.virgin_islander | 0.22 | afd.virgin_islander | 0.41 |
| afd.saint_lucian | 0.17 | afd.vincentian | 0.27 |
