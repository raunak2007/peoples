# Mongolia (MNG) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2020 (NSO). Khamnigan -> `tms.evenk` (Evenk falls from 10.9% to 0.01%); Tsaatan -> `tms.tuvan`; Sartuul, Eljigin, Chantuu, Kharchin, Chahar -> `tms.mongol.other`; foreign nationals as Russian/Han/Korean. Ööld have no 2020 figure in the table used (1,576 people unaccounted, added to `tms.mongol.other`).

Confidence: high.

## Sources

- National Statistics Office of Mongolia, Population and Housing Census 2020 (1212.mn), as tabulated in Wikipedia 'Demographics of Mongolia'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| tms.mongol.khalkh | 72.48 | tms.mongol.khalkh | 83.79 |
| tms.evenk | 10.93 | tms.kazakh | 3.81 |
| tms.kazakh | 3.98 | tms.mongol.dorvod | 2.64 |
| tms.mongol.dorvod | 2.42 | tms.mongol.bayad | 2.01 |
| tms.mongol.bayad | 1.89 | tms.buryat | 1.38 |
| tms.buryat | 1.50 | tms.mongol.zakhchin | 1.18 |
