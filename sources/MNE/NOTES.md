# Montenegro (MNE) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2023 (MONSTAT). Muslims by nationality -> `eeu.muslim_nationality`; Russians 2.1% (post-2022 arrivals counted by the census). Others and undeclared (5.7%) -> `unk.no_response`.

Confidence: high.

## Sources

- MONSTAT, Census 2023, ethnicity, as tabulated in Wikipedia 'Demographics of Montenegro'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| eeu.montenegrin | 41.23 | eeu.montenegrin | 41.12 |
| eeu.serb | 29.44 | eeu.serb | 32.93 |
| eeu.bosniak | 10.83 | eeu.bosniak | 9.45 |
| seu.albanian_people | 5.06 | unk.no_response | 5.72 |
| eeu.croat | 4.00 | seu.albanian_people | 4.97 |
| eeu.muslim_nationality | 3.07 | eeu.russian | 2.06 |
