# Seychelles (SYC) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Replaces the homeland map's 90% 'French' (GREG polygon 'French' resolved by the `_any_country` fallback; audit 4 item 14). There is no ethnic census table. Creoles are the large majority (CIA). NBS reports the Indian community at 9.0% in 2022; about 5.5 points of that are Indian nationals (UN stock 6,735 India-born), which come in through the `unk.foreign_unspecified` row, so Indo-Seychellois citizens get 3.5%, split Tamil/Gujarati (estimate). Chinese and Franco-Seychellois 1% each (estimates).

Confidence: low-medium. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- CIA World Factbook, Seychelles
- National Bureau of Statistics Seychelles 2022
- UN DESA International Migrant Stock 2024

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| nwe.french_people | 90.37 | mix.seychellois | 84.00 |
| sas.hindi | 1.42 | unk.foreign_unspecified | 10.50 |
| sas.bengali | 0.57 | dsa.tamil | 2.00 |
| eas.han.unspecified | 0.41 | sas.gujarati | 1.50 |
| sas.marathi | 0.37 | eas.han.unspecified | 1.00 |
| sas.sinhalese | 0.35 | nwe.french_people | 1.00 |
| dsa.telugu | 0.34 |  |  |
| sas.indo_mauritian | 0.30 |  |  |
