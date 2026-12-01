# Nauru (NRU) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Census 2021 ethnicity replaces the homeland map plus UN stock (which added Iranians, Azerbaijanis and Sri Lankans from the closed refugee centre).

Confidence: high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Nauru Bureau of Statistics, 2021 Population and Housing Census (11,680), ethnicity, as tabulated in Wikipedia 'Demographics of Nauru'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.nauruan | 86.15 | aun.nauruan | 92.08 |
| aun.pohnpeian | 2.39 | aun.i_kiribati | 2.35 |
| eas.han.unspecified | 2.35 | pma.itaukei | 2.17 |
| iac.persian_people | 1.75 | unk.foreign_unspecified | 1.39 |
| sas.sinhalese | 0.98 | edn.australian | 1.18 |
| pma.itaukei | 0.93 | aun.tuvaluan | 0.68 |
| iac.azerbaijani | 0.81 | eas.han.unspecified | 0.14 |
| pma.solomon_islander | 0.68 |  |  |
