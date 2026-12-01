# Albania (ALB) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2023 (INSTAT). 'Data not available' (5.6%), not declared and other/mixed -> `unk.no_response`. Serbs-Montenegrins split 584/511. Greeks fall from 9.5% to 0.98%.

Confidence: high.

## Sources

- INSTAT, Albania Population and Housing Census 2023 (28 Jun 2024, p.75), as tabulated in Wikipedia 'Demographics of Albania'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| seu.albanian_people | 87.76 | seu.albanian_people | 91.04 |
| seu.greek_people | 9.50 | unk.no_response | 6.40 |
| eeu.macedonian | 2.16 | seu.greek_people | 0.98 |
| seu.italian_people | 0.30 | eeu.balkan_egyptian | 0.52 |
| iac.turkish | 0.06 | eeu.roma | 0.41 |
| nwe.german_people | 0.03 | eeu.bulgarian | 0.29 |
