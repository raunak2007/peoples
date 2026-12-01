# Cayman Islands (CYM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

ESO Labour Force Survey 2020 ethnic groups replace the model. Native Caymanians (mostly mixed) get a new leaf `mix.caymanian` (taxonomy/proposed/americas_new_leaves.csv). Black split into Jamaicans (UN DESA 2024) and other Black; Asian into Filipino and Indian by UN DESA 2024 birthplace. (The survey's Filipino 8% / Indian 3% are nationality shares, larger than Asian 8.1%.)

Confidence: medium.

### Sources

- Cayman Islands Economics and Statistics Office, Labour Force Survey Fall 2020 (ethnic group: mixed 41.3, white 24.1, black 23.9, Asian 8.1, other 2.6; nationality: Caymanian 53.6, Jamaican 20, Filipino 8, British 4, Indian 3) (https://www.eso.ky/)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.afro_caribbean | 29.00 | mix.caymanian | 37.33 |
| mix.mixed_caribbean | 28.91 | edn.white_west_indian | 24.10 |
| afd.jamaican | 15.74 | afd.jamaican | 15.44 |
| nwe.english | 3.54 | afd.afro_caribbean | 8.46 |
| seu.spanish | 2.41 | aun.filipino_unspecified | 6.19 |
| mix.mestizo_hnd | 1.85 | mix.mestizo_hnd | 2.97 |
| nwe.irish | 1.16 | unk.no_response | 2.60 |
| nwe.german_people | 1.02 | sas.indian_unspecified | 1.91 |
