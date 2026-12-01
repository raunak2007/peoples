# Saint Kitts and Nevis (KNA) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2022: Black 88.0%, white 3.1%, East Indian 2.8%, Hispanic 2.5%, mixed 2.4%, Chinese 0.6%, other 0.6%. Black split into immigrants (UN DESA 2024) and Kittitian and Nevisian.

Confidence: medium.

### Sources

- Saint Kitts and Nevis Department of Statistics, 2022 Census, ethnicity (UNSD return)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.kittitian | 92.21 | afd.kittitian | 82.85 |
| sas.indo_caribbean | 0.99 | edn.white_west_indian | 3.10 |
| afd.virgin_islander | 0.78 | sas.indo_caribbean | 2.80 |
| afd.montserratian | 0.77 | mix.mestizo_dom | 2.50 |
| seu.spanish | 0.77 | mix.mixed_caribbean | 2.37 |
| afd.antiguan | 0.73 | afd.virgin_islander | 1.41 |
| afd.dominica | 0.65 | afd.montserratian | 0.84 |
| afd.afro_guyanese | 0.55 | afd.antiguan | 0.80 |
