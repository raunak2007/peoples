# Jamaica (JAM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2011 replaces the model, which gave 2% to "Other African diaspora of the Americas" (an EPR residual) and only 829 Indo-Jamaicans. Immigrants are inside the census categories (foreign-born under 1%).

Confidence: high.

### Sources

- Statistical Institute of Jamaica, Population and Housing Census 2011, ethnic origin (UNSD return) (https://data.un.org/ table 26)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.jamaican | 91.32 | afd.jamaican | 92.09 |
| mix.mixed_jam | 5.95 | mix.mixed_jam | 6.06 |
| afd.other | 1.98 | sas.indo_caribbean | 0.75 |
| nwe.english | 0.15 | unk.no_response | 0.74 |
| seu.spanish | 0.05 | eas.han.unspecified | 0.19 |
| nwe.german_people | 0.03 | edn.white_west_indian | 0.16 |
| nwe.irish | 0.03 |  | 0.00 |
| sas.indo_caribbean | 0.03 |  | 0.00 |
