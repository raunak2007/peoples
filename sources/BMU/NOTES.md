# Bermuda (BMU) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2016 race: Black 52.3%, White 30.5%, mixed 9.1%, Asian 4.1%, other/not stated 4.0%. Black Bermudian no longer holds every Bermuda-born person. White Bermudians (English and Portuguese-Azorean descent; the census asks no ancestry) -> `edn.white_west_indian` (fixed settler mix incl. Portuguese). Asian split by UN DESA 2024 Philippines- and India-born.

Confidence: high.

### Sources

- Bermuda Department of Statistics, 2016 Population and Housing Census, race table 1 (https://www.gov.bm/; Wikipedia "Demographics of Bermuda" cites it)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.bermudian | 72.64 | afd.bermudian | 49.74 |
| nwe.english | 5.53 | edn.white_west_indian | 30.50 |
| afd.jamaican | 2.44 | mix.mixed_caribbean | 9.06 |
| seu.portuguese | 2.40 | unk.no_response | 4.06 |
| seu.spanish | 1.86 | aun.filipino_unspecified | 2.82 |
| nwe.irish | 1.55 | afd.jamaican | 2.41 |
| nwe.german_people | 1.23 | sas.indian_unspecified | 0.90 |
| nwe.scottish | 0.91 | eas.han.unspecified | 0.38 |
