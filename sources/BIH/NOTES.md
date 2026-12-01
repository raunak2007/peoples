# Bosnia and Herzegovina (BIH) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2013. 'Others' (mostly 'Bosnian'/'Bosnian and Herzegovinian' answers), undeclared and no answer (3.1%) -> `unk.no_response`.

Confidence: high.

## Sources

- Agency for Statistics of BiH, Census 2013, ethnicity, as tabulated in Wikipedia 'Demographics of Bosnia and Herzegovina'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| eeu.bosniak | 50.97 | eeu.bosniak | 50.11 |
| eeu.serb | 31.63 | eeu.serb | 30.78 |
| eeu.croat | 15.98 | eeu.croat | 15.43 |
| eeu.roma | 1.02 | unk.no_response | 3.13 |
| eeu.slovak | 0.09 | eeu.roma | 0.36 |
| eeu.montenegrin | 0.06 | eeu.yugoslav | 0.07 |

## Audit 5 (1 Dec 2026)

- Added `eeu.muslim_nationality` 0.343% (census 2013, book 2, table 2: Muslims 12,121), taken out of `unk.no_response` (now 2.78%).
- Not changed: 'Bosnian' (37,110) and 'Bosnian and Herzegovinian' (11,406) are national-identity answers, not ethnic groups; as before they are
  spread to the area's stated mix (D-033: national-identity-only answers take the unit's composition). Proposing a 'Bosnian (civic)' leaf was rejected (see docs/reports/audit_5/europe_resolution.csv).
- Source: Agency for Statistics of BiH, Census 2013, book 2, table 2 (https://www.popis.gov.ba/popis2013/doc/Knjiga2/K2_B_E.pdf#page=23). Confidence: high.
