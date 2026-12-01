# Greenland (GRL) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Adds Filipinos (now the largest foreign nationality after Danes; 697 born in the Philippines in 2023, 1,110 nationals per the Philippine Embassy in 2025) and Thais.

Confidence: medium.

### Sources

- Statistics Greenland, population by place of birth (697 Philippines-born, 2023, as reported by Polar Journal)
- Philippine Embassy London / MWO, consular outreach in Nuuk (June 2025): 1,110 Filipinos
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| ind.inuit | 90.03 | ind.inuit | 88.50 |
| nwe.danish | 7.27 | nwe.danish | 8.00 |
| nwe.faroese | 0.43 | aun.filipino_unspecified | 1.50 |
| nwe.icelandic | 0.23 | unk.foreign_unspecified | 0.90 |
| eeu.polish | 0.17 | nwe.faroese | 0.50 |
| nwe.german_people | 0.16 | msea.thai | 0.30 |
| nwe.swedish | 0.16 | nwe.icelandic | 0.30 |
| nwe.norwegian | 0.13 |  | 0.00 |
