# Serbia (SRB) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2022 (RZS), excluding Kosovo. Unknown (4.8%, administrative records), undeclared (2.0%), regional, other and unlisted small groups (Goranci, Muslims, Russians…) -> `unk.no_response` (8.0%). Bunjevci 11,104 from the RZS release (not in the Wikipedia table).

Confidence: high.

## Sources

- RZS Serbia, Census 2022, population by ethnicity (https://popis2022.stat.gov.rs/), as tabulated in Wikipedia 'Demographics of Serbia'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| eeu.serb | 82.43 | eeu.serb | 80.64 |
| eeu.bosniak | 4.51 | unk.no_response | 8.01 |
| eeu.croat | 4.49 | eeu.hungarian_people | 2.77 |
| eeu.hungarian_people | 3.45 | eeu.bosniak | 2.31 |
| seu.albanian_people | 0.99 | eeu.roma | 1.98 |
| eeu.montenegrin | 0.87 | seu.albanian_people | 0.93 |
