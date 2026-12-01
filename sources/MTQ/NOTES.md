# Martinique (MTQ) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Adds residents born in the neighbouring island (6,741, INSEE 2023) as `afd.guadeloupean` (birthplace as a first-generation proxy), taken from `afd.martinican`.

Confidence: medium (rest of the file: flagged estimates).

### Sources

- INSEE, Recensement de la population 2023, Insee Analyses Martinique 86

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.martinican | 85.00 | afd.martinican | 83.07 |
| nwe.french_people | 6.00 | nwe.french_people | 6.00 |
| sas.indo_caribbean | 5.00 | sas.indo_caribbean | 5.00 |
| afd.haitian | 1.00 | afd.guadeloupean | 1.93 |
| afd.saint_lucian | 1.00 | afd.haitian | 1.00 |
| eas.han.unspecified | 1.00 | afd.saint_lucian | 1.00 |
| mena.lebanese.unspecified | 1.00 | mena.lebanese.unspecified | 1.00 |
|  |  | eas.han.unspecified | 1.00 |
