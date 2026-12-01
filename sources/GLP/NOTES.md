# Guadeloupe (GLP) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Adds residents born in the neighbouring island (6,827, INSEE 2023) as `afd.martinican` (birthplace as a first-generation proxy), taken from `afd.guadeloupean`.

Confidence: medium (rest of the file: flagged estimates).

### Sources

- INSEE, Recensement de la population 2023, Insee Analyses Guadeloupe 95

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.guadeloupean | 80.00 | afd.guadeloupean | 78.20 |
| sas.indo_caribbean | 8.00 | sas.indo_caribbean | 8.00 |
| nwe.french_people | 7.00 | nwe.french_people | 7.00 |
| afd.haitian | 3.00 | afd.haitian | 3.00 |
| afd.dominica | 1.00 | afd.martinican | 1.80 |
| mena.lebanese.unspecified | 1.00 | afd.dominica | 1.00 |
|  |  | mena.lebanese.unspecified | 1.00 |
