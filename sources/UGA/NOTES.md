# Uganda (UGA) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- Replaces the 2014 census targets with the **2024 census** (UBOS Final Report Vol. 1, Table 3.2, Population by
  Tribe/Ethnicity 2014-2024, total 45,905,417; downloaded and read). The tribe table of the preliminary report
  was withdrawn in Oct 2024; this is the final report's table.
- Small tribes without a leaf (Aliba, Banyabindi, Banyara, Banyaruguru, Basongora, Batagwenda, Batuku, Chope,
  Gimara, Mening, Napore, Ngikutio, Nyangia, Reli, Shana, So/Tepeth, Vonoma, Mvuba) go to the nearest 'other'
  leaf (other Great Lakes Bantu, other Central Sudanic, other Nilotic). All are below 0.5% and all but
  Banyaruguru (53,027) and Batagwenda (60,296) below 50,000; those two are Nkore/Toro-related groups whose
  parent `bnt.great_lakes` cannot take a new leaf under the brief's rule (it holds the branch `bnt.luhya`).
- **Non-Ugandans** (1,020,865, 2.2%; mostly refugees in households) -> `unk.foreign_unspecified`, filled by origin
  from UN DESA 2024 (South Sudan 924k, DR Congo 637k, Sudan 142k, Rwanda, Somalia, Burundi, Eritrea ...). The
  South Sudan and DR Congo origin mixes are replaced in taxonomy/proposed/africa_overrides.csv (Equatorians +
  Nuer + Dinka; Ituri/North Kivu peoples). Not stated (404,006), unclassified (1,512,412: institutional and camp
  questionnaires without tribe) and 'others' (10,284) -> `unk.no_response`.
- UNHCR registered 1.80M refugees end-2024 (1.97M end-2025); the census put refugees at 1.8% of the population.
  The map follows the census total; the gap (UNHCR registrations vs census) is noted, not added.
- **Indians**: 39,000 (India MEA, Jan 2025: 9,000 PIO + 30,000 NRI) as Gujarati/Punjabi (70/30, judgement), taken
  out of Non-Ugandans; they were absent.

Confidence: high for tribes (census 2024); medium for refugees.

## Sources

- UBOS, NPHC 2024 Final Report Vol. 1, Table 3.2: https://www.ubos.org/wp-content/uploads/2024/12/National-Population-and-Housing-Census-2024-Final-Report-Volume-1-Main.pdf#page=63
- UN DESA International Migrant Stock 2024
- UNHCR Refugee Data Finder API (Uganda, 2024-2025)
- India MEA, Population of Overseas Indians, Jan 2025: https://www.mea.gov.in/Images/CPV/1508-12-02-2026-en.pdf

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| bnt.baganda | 16.27 | bnt.baganda | 15.33 |
| bnt.banyankole | 9.42 | bnt.banyankole | 9.15 |
| bnt.basoga | 8.67 | bnt.basoga | 8.07 |
| bnt.bakiga | 7.00 | nsa.teso | 6.85 |
| nsa.teso | 6.93 | bnt.bakiga | 6.42 |
| nsa.lango | 6.24 | nsa.lango | 5.89 |
| bnt.bagisu | 4.82 | bnt.bagisu | 4.57 |
| nsa.acholi | 4.31 | nsa.acholi | 4.23 |
| nsa.lugbara | 3.23 | unk.no_response | 4.20 |
| bnt.banyoro | 2.83 | bnt.banyoro | 2.68 |
