# Antigua and Barbuda (ATG) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2011 ethnicity replaces the homeland-map composition (Antiguan 68%, Indo-Caribbean 3.3% from Guyanese migrants split by Guyana's old mix). Census Black (87.3%) is split into immigrants from Black-majority islands (UN DESA 2024 stock x each origin's Black share; Guyanese only their Afro share) and Antiguan and Barbudan for the rest. Mixed (4.7%) -> `mix.mixed_caribbean`; East Indian 1.1% -> Indo-Caribbean; Hispanic by Hispanic origins in the UN stock; White -> `edn.white_west_indian`; Asian -> Chinese; Amerindian -> Amerindian (Guyana).

Confidence: medium.

### Sources

- Antigua and Barbuda Statistics Division, 2011 Census, ethnicity (UNSD return) (https://statistics.gov.ag/; UNSD Demographic Yearbook table 26)
- UN DESA International Migrant Stock 2024 (Our World in Data republication) for the origin split

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.antiguan | 68.40 | afd.antiguan | 71.61 |
| afd.dominica | 5.21 | mix.mixed_caribbean | 4.73 |
| afd.jamaican | 4.28 | afd.dominica | 4.64 |
| sas.indo_caribbean | 3.26 | afd.jamaican | 4.24 |
| afd.afro_guyanese | 2.12 | mix.mestizo_dom | 2.58 |
| nwe.english | 1.45 | afd.afro_guyanese | 2.20 |
| mix.mestizo_dom | 1.28 | edn.white_west_indian | 1.65 |
| mix.mixed_guy | 1.15 | afd.montserratian | 1.13 |
