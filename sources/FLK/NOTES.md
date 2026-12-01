# Falkland Islands (FLK) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

National identity (multiple answers, normalised to 97% + 3% other) replaces the model. Saint Helenians (~9-11%; the auditors read 8% and 10.9%) get a new leaf `mix.saint_helenian`; Filipinos and Zimbabweans added; Chileans split mestizo/white by Chile's LAPOP shares.

Confidence: medium.

### Sources

- Falkland Islands Government, Census 2021, national identity (multiple answers; normalised): Falkland Islander 52.3%, British 37.0%, St Helenian 10.9%, Filipino 5.6%, Chilean 4.8%, Zimbabwean 1.8% (Executive Council Paper 31/24, figure 10)
- Wikipedia "Demographics of the Falkland Islands" (cites the census)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| nwe.english | 35.84 | edn.falkland_islander | 45.13 |
| edn.falkland_islander | 35.77 | nwe.english | 31.93 |
| seu.spanish | 4.27 | mix.saint_helenian | 9.41 |
| nwe.scottish | 3.31 | aun.filipino_unspecified | 4.83 |
| mix.mestizo_chl | 3.16 | unk.no_response | 3.00 |
| nwe.welsh | 1.68 | mix.mestizo_chl | 2.28 |
| nwe.white_nir | 1.66 | seu.white_chl | 1.86 |
| afd.afro_caribbean | 1.11 | bnt.zimbabwean_unspecified | 1.55 |
