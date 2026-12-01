# Montserrat (MSR) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2011: African/Black 86.2%, mixed 4.8%, Hispanic 3.0%, white 2.7%, East Indian 1.6%, other 1.7%. The 2023 census gives mixed 5.4% (auditor; full table not found), within range. Black split into immigrants (UN DESA 2024) and Montserratian.

Confidence: medium.

### Sources

- Montserrat Statistics Department, 2011 Census (as given in CIA World Factbook)
- Statistics Department Montserrat, 2023 Census, population by ethnicity (mixed 5.4%, per audit 5)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.montserratian | 73.76 | afd.montserratian | 73.70 |
| afd.dominica | 6.74 | afd.dominica | 6.04 |
| sas.indo_caribbean | 2.65 | mix.mixed_caribbean | 4.80 |
| afd.kittitian | 2.60 | mix.mestizo_dom | 3.00 |
| nwe.english | 2.29 | edn.white_west_indian | 2.70 |
| afd.antiguan | 1.95 | afd.kittitian | 2.44 |
| afd.afro_guyanese | 1.65 | afd.antiguan | 2.36 |
| mix.mixed_guy | 0.90 | unk.no_response | 1.70 |
