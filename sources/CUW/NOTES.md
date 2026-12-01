# Curaçao (CUW) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Native-born Curaçaoans about 70% (census 2011: 75.4%) and foreign-born 30% with UN DESA 2024 origins (the UN total, 79,000 = 43%, is too high, so only its composition is used). Sephardi Jews are set by the Jewish overlay.

Confidence: medium.

### Sources

- CBS Curaçao, Census 2011 by country of birth (via CIA World Factbook: Curaçaoan 75.4%, Dutch 6%, Dominican 3.6%, Colombian 3% …)
- UN DESA International Migrant Stock 2024 (composition only)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.curacaoan | 59.55 | afd.curacaoan | 70.00 |
| seu.spanish | 7.89 | unk.foreign_unspecified | 30.00 |
| nwe.dutch_people | 6.12 |  | 0.00 |
| mix.moreno_ven | 5.22 |  | 0.00 |
| mix.mestizo_dom | 3.07 |  | 0.00 |
| mix.mestizo_col | 2.57 |  | 0.00 |
| afd.haitian | 2.22 |  | 0.00 |
| afd.afro_venezuelan | 1.59 |  | 0.00 |
