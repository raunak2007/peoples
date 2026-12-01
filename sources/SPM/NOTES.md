# Saint Pierre and Miquelon (SPM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Saint-Pierre and Miquelon is almost entirely French. The model applied France's and Canada's immigrant mixes to France- and Canada-born residents (Algerian Arab 4%, Punjabi 1.8% …).

Confidence: medium.

### Sources

- INSEE, Recensement 2022 (Saint-Pierre-et-Miquelon)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| nwe.french_people | 63.89 | nwe.french_people | 97.00 |
| nwe.english | 4.21 | edn.french_canadian | 1.50 |
| nwe.irish | 4.09 | nwe.english | 1.50 |
| mena.algerian_arab | 4.03 |  | 0.00 |
| nwe.german_people | 2.19 |  | 0.00 |
| seu.portuguese | 2.12 |  | 0.00 |
| mena.tunisian_arab | 1.97 |  | 0.00 |
| edn.french_canadian | 1.92 |  | 0.00 |
