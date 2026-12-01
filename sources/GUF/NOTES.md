# French Guiana (GUF) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

France collects no ethnic statistics. Maroons (Ndyuka, Saamaka, Aluku, Pamaka) from Richard Price's 2018 count (99,200 = 35%), replacing 1.9% "Maroon, unspecified"; immigrant origins from UN DESA 2024 birthplace (Surinamese migrants are counted in Price's Maroon totals, so the model's Indo-Caribbean/Javanese from Suriname's national mix are gone); Hmong from a parliamentary report; Amerindians ~10,000 (estimate); Creoles the remainder (~29%).

Confidence: low.

### Sources

- Richard Price, "Maroons in Guyane: Getting the Numbers Right", New West Indian Guide 92 (2018), table 1
- Assemblée nationale, rapport d'information no. 1502 (2023), p. 97 (Hmong)
- UN DESA International Migrant Stock 2024
- INSEE, recensement 2010 (foreign nationals: Surinamese 13.8%, Haitian 8.8%, Brazilian 8.7%) via Wikipedia "Demographics of French Guiana"

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.guianese_creole | 58.34 | afd.guianese_creole | 29.93 |
| afd.haitian | 7.84 | afd.ndyuka | 16.69 |
| nwe.french_people | 7.39 | afd.saamaka | 12.61 |
| mix.pardo_bra | 4.39 | nwe.french_people | 8.31 |
| sas.indo_caribbean | 3.17 | afd.haitian | 7.80 |
| afd.surinamese_creole | 3.05 | mix.pardo_bra | 5.46 |
| seu.portuguese | 2.65 | afd.aluku | 3.48 |
| afd.maroon_unspecified | 1.92 | edn.branco_bra | 2.73 |
