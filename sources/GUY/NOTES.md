# Guyana (GUY) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2012 replaces the model, which had no Mixed (19.9%) and 28.9% Amerindian (Pemon 5.3% - a Venezuelan people) against 10.5%. Amerindian peoples split by approximate MRG proportions (Lokono, Makushi, Wapishana, Akawaio/Patamona, Warao, Carib); the census does not publish peoples. Post-census Venezuelans (UN DESA 2024 40,545, many of Guyanese descent) added; census shares scaled down. This also fixes Guyanese migrants abroad (Antigua, BVI, Sint Maarten).

Confidence: medium (Amerindian peoples low).

### Sources

- Bureau of Statistics Guyana, 2012 Population and Housing Census, Compendium 2, table 2.1 (via Wikipedia "Demographics of Guyana")
- Minority Rights Group International, World Directory of Minorities and Indigenous Peoples - Guyana (proportions of Amerindian peoples)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| sas.indo_caribbean | 37.45 | sas.indo_caribbean | 37.56 |
| afd.afro_guyanese | 27.35 | afd.afro_guyanese | 27.58 |
| ind.amerindian_guy | 9.83 | mix.mixed_guy | 18.75 |
| ind.makushi | 7.92 | ind.lokono | 2.82 |
| ind.wapishana | 5.82 | mix.moreno_ven | 2.54 |
| ind.pemon | 5.28 | edn.blanco_ven | 2.15 |
| seu.spanish | 2.16 | ind.kapon | 1.97 |
| mix.moreno_ven | 1.95 | ind.makushi | 1.78 |
