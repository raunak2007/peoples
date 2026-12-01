# Saint Martin (French part) (MAF) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Saint-Martin was 100% "Unknown". France collects no ethnic statistics: immigrant shares by birthplace are from the 2022 census (35% immigrants; Haiti 39%, Dominica 15%, Dominican Republic 11% of them); the native split (Saint-Martin Creole, metropolitan French, Guadeloupean) is a flagged estimate. Native Saint-Martinois are shown as `afd.sint_maartener` (rename to cover both sides proposed in americas_renames.csv).

Confidence: low.

### Sources

- INSEE, Recensement de la population 2022, Insee Analyses Guadeloupe no. 92 (Saint-Martin)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| unk.unspecified | 100.00 | afd.sint_maartener | 50.00 |
|  |  | afd.haitian | 13.65 |
|  |  | nwe.french_people | 12.00 |
|  |  | unk.no_response | 5.75 |
|  |  | afd.dominica | 5.25 |
|  |  | mix.mestizo_dom | 3.85 |
|  |  | afd.jamaican | 3.00 |
|  |  | afd.guadeloupean | 3.00 |
