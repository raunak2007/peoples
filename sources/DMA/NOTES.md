# Dominica (DMA) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2011: African 84.8%, mixed 8.7%, Kalinago 3.7%, white 1.3%, other and not stated 1.5% (CIA gives 84.5/9/3.7/other 1.6/unspecified 1.2). Adds Kalinago (Kalinago Territory) and Mixed; Black split into Haitian and other immigrants (UN DESA 2024) and Dominican (Dominica).

Confidence: medium.

### Sources

- Dominica Central Statistics Office, 2011 Population and Housing Census, table 5.1
- CIA World Factbook, Dominica (2011 census figures)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.dominica | 89.91 | afd.dominica | 78.84 |
| afd.haitian | 3.94 | mix.mixed_caribbean | 8.70 |
| nwe.english | 0.90 | afd.haitian | 3.74 |
| afd.antiguan | 0.50 | ind.kalinago | 3.70 |
| afd.saint_lucian | 0.45 | unk.no_response | 1.50 |
| sas.indo_caribbean | 0.35 | edn.white_west_indian | 1.30 |
| afd.barbadian | 0.24 | afd.antiguan | 0.61 |
| afd.jamaican | 0.23 | afd.saint_lucian | 0.38 |
