# Bahamas (BHS) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2010 race: Black 90.6%, White 4.7%, Black and White 2.1%, other 1.9%, not stated 0.7%. Black split into Haitians and other Caribbean immigrants (UN DESA 2024 x origin Black share) and Bahamian. White Bahamians -> `edn.white_west_indian` (British/Loyalist descent; settler mix).

Confidence: medium.

### Sources

- Bahamas Department of Statistics, 2010 Census of Population and Housing (first release, figures 6.0-6.1; also CIA World Factbook)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.bahamian | 77.87 | afd.bahamian | 80.61 |
| afd.haitian | 8.76 | afd.haitian | 7.45 |
| nwe.english | 3.41 | edn.white_west_indian | 4.70 |
| afd.jamaican | 2.14 | unk.no_response | 2.60 |
| nwe.irish | 0.90 | mix.mixed_caribbean | 2.10 |
| nwe.scottish | 0.73 | afd.jamaican | 1.95 |
| nwe.german_people | 0.52 | afd.turks_caicos | 0.38 |
| seu.portuguese | 0.43 | afd.afro_guyanese | 0.11 |
