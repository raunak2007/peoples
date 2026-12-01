# Kosovo (XKX) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Census 2024 replaces EPR sizes (Albanian 86.6%, Serb 7.8%). Serbs partly boycotted the census; the official series includes estimates for the four northern municipalities (Serb 3.31%). Other estimates of Serbs range from 2.3% (enumerated only) to about 5% (OSCE, about 80,000) and 6–7% (older estimates); the census figure is used, as the brief prefers the census. Placement still follows the homeland map (Serbs in the north and in enclaves).

Confidence: medium (Serb count disputed).

## Sources

- Kosovo Agency of Statistics, final results of the 2024 Census of Population, Households and Housing, including estimates for the four northern municipalities (1,602,515), ethnicity (https://kryeministri.rks-gov.net/en/news/the-first-final-results-from-the-census-of-population-households-and-housing-in-kosovo-are-presented/)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| seu.albanian_people | 86.60 | seu.albanian_people | 90.86 |
| eeu.serb | 7.80 | eeu.serb | 3.31 |
| eeu.bosniak | 1.50 | eeu.bosniak | 1.69 |
| iac.turkish | 1.00 | iac.turkish | 1.21 |
| eeu.ashkali | 0.98 | eeu.ashkali | 1.01 |
| eeu.balkan_egyptian | 0.73 | eeu.balkan_egyptian | 0.66 |
| eeu.gorani | 0.58 | eeu.gorani | 0.57 |
| eeu.roma | 0.57 | eeu.roma | 0.54 |
| eeu.montenegrin | 0.21 | unk.other_unspecified | 0.14 |
| eeu.croat | 0.03 |  |  |
