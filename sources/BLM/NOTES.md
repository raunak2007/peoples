# Saint Barthélemy (BLM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Saint-Barthélemy was 100% "Unknown" (no ethnic census). Flagged estimate: mostly French (local families and metropolitan French), Portuguese about 30% per IEDOM (range 10-30%).

Confidence: low.

### Sources

- IEDOM, Rapport annuel économique Saint-Barthélemy 2022, p. 26
- INSEE, recensement de la population (10,660 residents)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| unk.unspecified | 100.00 | nwe.french_people | 62.00 |
|  |  | seu.portuguese | 30.00 |
|  |  | unk.no_response | 5.00 |
|  |  | afd.guadeloupean | 3.00 |
