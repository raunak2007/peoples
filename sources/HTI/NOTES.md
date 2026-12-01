# Haiti (HTI) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Haiti has no census race question. The model plus the white overlay showed 537k "Spanish" (4.5%); now Black Haitian 95.6%, a new leaf `mix.mulatto_hti` (3%), and small French and Levantine minorities. latam_selfid.csv HTI white_share lowered to 0.004 so the white overlay no longer adds Spaniards. Haitian migrants abroad (Dominican Republic, Chile, Bahamas, Turks and Caicos, French Guiana) inherit this mix.

Confidence: low.

### Sources

- LAPOP Lab, AmericasBarometer 2026 merged file, Haiti, ETID weighted by wt (17 unweighted mulâtre responses)
- CIA World Factbook, Haiti, ethnic groups

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.haitian | 95.36 | afd.haitian | 95.60 |
| seu.spanish | 4.53 | mix.mulatto_hti | 3.00 |
| seu.italian_people | 0.01 | unk.no_response | 0.70 |
| mix.mestizo_dom | 0.01 | nwe.french_people | 0.40 |
| mix.puerto_rican | 0.01 | mena.lebanese.unspecified | 0.30 |
| mix.moreno_ven | 0.01 |  | 0.00 |
| nwe.german_people | 0.01 |  | 0.00 |
| mix.mestizo_col | 0.00 |  | 0.00 |
