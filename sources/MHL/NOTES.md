# Marshall Islands (MHL) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Already about right on the map (Marshallese 91.9%); the targets stop the migrant mix (English, German, Irish, Mexican from the US-born) from being scaled up.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- RMI Economic Policy, Planning and Statistics Office, Census 2011 ethnicity as reported by the CIA World Factbook (Marshallese 92.1%, mixed Marshallese 5.9%, other 2%)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.marshallese | 92.31 | aun.marshallese | 98.00 |
| eas.han.unspecified | 0.97 | unk.foreign_unspecified | 2.00 |
| aun.pohnpeian | 0.68 |  |  |
| nwe.english | 0.65 |  |  |
| nwe.german_people | 0.53 |  |  |
| mix.mestizo_mex | 0.48 |  |  |
| nwe.irish | 0.43 |  |  |
| aun.tagalog | 0.40 |  |  |
