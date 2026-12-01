# Aruba (ABW) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Native-born Arubans 62% (census 2010: 66%) and foreign-born 38%, whose origins come from the UN DESA 2024 stock (the UN total for Aruba, 71,000, is too high, so only its composition is used). The model had Arubans at 34%.

Confidence: medium.

### Sources

- CBS Aruba, Population and Housing Census 2010 (via CIA World Factbook, Aruba: Aruban 66%, Colombian 9.1%, Dutch 4.3%, Dominican 4.1%, Venezuelan 3.2% …)
- UN DESA International Migrant Stock 2024 (composition only)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.aruban | 34.36 | mix.aruban | 62.00 |
| seu.spanish | 15.14 | unk.foreign_unspecified | 38.00 |
| mix.moreno_ven | 9.11 |  | 0.00 |
| mix.mestizo_col | 8.53 |  | 0.00 |
| nwe.dutch_people | 5.25 |  | 0.00 |
| mix.mestizo_dom | 3.82 |  | 0.00 |
| afd.haitian | 2.99 |  | 0.00 |
| afd.afro_venezuelan | 2.79 |  | 0.00 |
