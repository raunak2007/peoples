# Turks and Caicos Islands (TCA) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2012 race (Black 87.6, white 7.9, mixed 2.5, East Indian 1.3) with Black split by citizenship: Haitian 34.7% (2012 census, secondary), Jamaican 6.34% (2024 official), Bahamian (UN DESA), Turks and Caicos Islander the rest (~46%; Belongers 38.9% by citizenship, plus Black non-Belongers of other origins).

Confidence: low.

### Sources

- Turks and Caicos Islands, 2012 Census (CIA World Factbook: black 87.6%, white 7.9%, mixed 2.5%, East Indian 1.3%, other 0.7%)
- Turks and Caicos Islands Census 2012 by citizenship (as reported by visittci.com; final report not found)
- TCI Citizenship and Naturalisation Department, Overseas Territories Citizenship Newsletter, November 2024
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.turks_caicos | 52.37 | afd.turks_caicos | 45.90 |
| afd.haitian | 37.98 | afd.haitian | 34.70 |
| mix.mestizo_dom | 2.80 | edn.white_west_indian | 7.90 |
| nwe.english | 1.32 | afd.jamaican | 6.34 |
| seu.spanish | 0.92 | mix.mestizo_dom | 1.50 |
| afd.afro_dominican | 0.69 | sas.indo_caribbean | 1.30 |
| afd.bahamian | 0.58 | mix.mixed_caribbean | 1.00 |
| nwe.german_people | 0.43 | unk.no_response | 0.70 |
