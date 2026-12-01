# Sri Lanka (LKA) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model. Shares sum to 1,
so groups not listed get no one.

Audit 5 (1 Dec 2026): moved from Census 2012 to **Census 2024** (DCS, Table 6.1.8, 21,781,800):
Sinhalese 74.12%, Sri Lanka Tamil 12.31%, Sri Lanka Moor 10.47%, Indian Tamil/Malaiyaga Thamilar
2.76% (was 4.14% from 2012), Burgher 0.15%, Malay 0.12%, Chetty, Bharatha 0.01% each, and Veddas
1,373 (counted separately again; replaces the 0.02% estimate). "Other" 9,160 → `unk.no_response`.

Placement of the Vedda inside the country (divisional returns) would need a region-level model; not done.

Confidence: high.

## Sources

- Department of Census and Statistics Sri Lanka, Census of Population and Housing 2024, final report,
  Table 6.1.8, https://www.statistics.gov.lk/Resource/en/Population/CPH_2024/CPH2024_Final_Eng.pdf
- Earlier version: Census 2012 (Statistical Abstract table 2.11).

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| sas.sinhalese | 75.02 | sas.sinhalese | 74.12 |
| dsa.sri_lankan_tamil | 11.18 | dsa.sri_lankan_tamil | 12.31 |
| dsa.sri_lankan_moor | 9.21 | dsa.sri_lankan_moor | 10.48 |
| dsa.malaiyaha_tamil | 4.15 | dsa.malaiyaha_tamil | 2.76 |
| aun.malay | 0.20 | mix.burgher | 0.15 |
| mix.burgher | 0.18 | aun.malay | 0.12 |
| dsa.sri_lankan_chetty | 0.03 | unk.no_response | 0.04 |
| dsa.vedda | 0.02 | dsa.sri_lankan_chetty | 0.01 |
| dsa.bharatha | 0.01 | dsa.vedda | 0.01 |
|  |  | dsa.bharatha | 0.01 |
