# Bonaire, Sint Eustatius and Saba (BES) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Population register by country of birth replaces the single "Afro-Curaçaoan" leaf (100%). Birthplace is a first-generation proxy: island-born residents (29.5%) get a new leaf `afd.caribbean_netherlands` (Bonairean, Statian and Saban; taxonomy/proposed/americas_new_leaves.csv); immigrants their origin's main group. Children of immigrants born on the islands count as island-born.

Confidence: medium.

### Sources

- Statistics Netherlands (CBS), StatLine 85902ENG, Caribbean Netherlands population by country of birth, 1 January 2026 (total 33,229) (https://opendata.cbs.nl/ODataApi/odata/85902ENG)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.curacaoan | 100.00 | afd.caribbean_netherlands | 29.53 |
|  |  | afd.curacaoan | 14.46 |
|  |  | nwe.dutch_people | 14.45 |
|  |  | mix.mestizo_dom | 7.56 |
|  |  | mix.mestizo_col | 5.33 |
|  |  | mix.moreno_ven | 4.14 |
|  |  | edn.american | 3.37 |
|  |  | unk.no_response | 3.19 |
