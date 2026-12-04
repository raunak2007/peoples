# Philippines: census adapter (implementation report, 4 Dec 2026)

**Result.** The Philippines is now built from the PSA 2020 census ethnicity table by province and
highly urbanised city: 116 units instead of one national mix placed on GREG homelands. New files:
`sources/PHL/adapter.py`, `crosswalk.csv`, `source.yaml`, and a rewritten `NOTES.md` (the old text is
kept at the end). Also new: `taxonomy/proposed/phl_new_leaves.csv` (3 leaves) and the boundaries in
`data/raw/phl/bound/` (geoBoundaries ADM2/ADM3, simplified to 0.0003°, 9.6 MB). One build was run
(`flock … build PHL --jobs 1`): 1,163,086 dots, no errors, 97 s. Nothing was committed.

**For the lead to decide:** (1) all 31 PHL rows in `relocate_asia.csv` should be dropped. They still
move 2.2 M people, and those moves go against the census (section 5). (2) The 37 PHL rows in
`relocate_expats.csv` should probably go too. (3) Merge the 3 proposed leaves. No crosswalk change
is needed after the merge.

## 1. Source and units

- **Workbook** (owner download, `data/raw/phl/fine/psa2020_ethnicity.xlsx`, sha256 `10e2143a…`):
  - sheet `Table`: 289 ethnicities;
  - sheet `Country of Citizenship_w PH`: 256 countries.
  - Both sheets have the same 135 rows: Philippines, 17 regions, and 117 provinces or cities.
- **Checks.** Every row sums exactly to its household population. The provinces and cities sum
  exactly to their region rows and to the national 108,667,043. The adapter checks this on every
  run. Region and national rows are only used as checks, so nothing is counted twice.
- **Units (116).** Each geoBoundaries ADM3 polygon (1,647 in all, 2020) is assigned to its ADM2
  province by representative point. Then:
  - NCR: the 16 cities and Pateros, each from its ADM3 polygon. Manila is the union of its 14
    districts.
  - Other cities listed separately: 17 HUCs plus Isabela City, each from its ADM3 polygon. HUC
    names are matched within the expected province, so Bacolod City is not confused with Bacolod
    in Lanao del Norte.
  - Provinces: the union of their ADM3 polygons minus those cities, so nothing overlaps.
  - Cotabato City lies inside the census's Maguindanao row, and the unit follows the census.
  - The BARMM Special Geographic Area ("Interim Province", 215,348 people in 63 barangays) has no
    polygon. It is merged with Cotabato, whose 2020 polygons contain those barangays.
- **Grid.** No rescale group is used. The grid/census ratio is 1.07 in the median unit, which is
  2020 household population against the 2025 grid. Four units are off by more than 15%: San Juan
  1.52, Pateros 1.35, Malabon 1.16 and Muntinlupa 1.15. These are small NCR units where city
  boundaries and the grid disagree. 370k grid people outside every polygon went to the nearest
  unit; 1,729 got the national mix.
- **No municipal data.** PSA municipal ethnicity tables exist only for a few regions and are not in
  hand. Inside a unit, dots therefore follow the population grid.

## 2. Mapping (crosswalk.csv, 4,808 rows)

- **Default mapping.** `ETH|<label>` gives each ethnicity's mapping. Sub-groups go to existing
  leaves:
  - the Kalinga, Itneg, Manobo, Aeta/Agta/Dumagat, Mangyan, Sama and Tagbanua sub-groups;
  - Ayangan and Tuwali to Ifugao, Applai to Kankanaey;
  - Kolibugan to Subanen;
  - Tagakaulo to B'laan and Malaueg to Itawes, because those are alt names in groups.yaml;
  - Caviteño to Tagalog, and the Chavacano variants to Zamboangueño.
- **Unit-specific mapping.** `ETH|<label>@<unit>` overrides a mapping in one unit. This is where
  the table gained detail that national targets could not give:
  - **Other Local Ethnicity (834,719).** It is 87.6% of Aklan, so there it maps to
    **aun.aklanon** (575k people after scaling; before, the map had **0**). It is 22.9% of
    Zambales, so in Zambales and Olongapo it maps to **aun.sambal** (168k; before **0**). In Butuan
    it maps to aun.butuanon; everywhere else to unk.no_response.
  - **Bukidnon.** In Negros (59k) the name means the Negros highlanders, which get a proposed
    leaf. In Panay it means Panay Bukidnon. Everywhere else it is the Mindanao Bukidnon.
  - **Ata.** In Negros the Ata are Negritos (aun.aeta); elsewhere Ata Manobo.
  - **Batangan (72k).** Only 542 live in Mindoro, where the name means Taubuid Mangyan. The rest are
    spread over Cavite, NCR and Rizal, and are read as Batangueño Tagalogs (low confidence).
- **Foreign groups.** `CIT|<ISO3>` gives each country's origin mix (pipeline.origin.origin_mix, as
  ESP does for birthplaces). It is used three ways:
  - Named foreign ethnicities (American, Indian, Korean …) take their country's mix.
  - *Chinese* (102,577): up to each unit's PRC, Hong Kong and Macao citizens (24,760 in all) take
    those countries' mixes. The rest are Chinese Filipinos and go to eas.han.unspecified, because I
    found no cited Hokkien/Cantonese split.
  - *Other Foreign Ethnicity* (25,129) is split by the unit's foreign citizens of countries
    without their own ethnicity column.
- **Coding slips.** *Swiss* has 13,777 people but only 1,304 Swiss citizens, scattered over rural
  provinces, so it goes to unk.no_response. Citizenship columns for Åland (7,345), American Samoa
  (2,726), BIOT and other uninhabited territories are not used.
- **Proposed leaves** (`taxonomy/proposed/phl_new_leaves.csv`; groups of 20,000 or more with no
  leaf). Until they are merged, `FALLBACK` in the adapter sends them to existing leaves.

  | Proposed leaf | People | Where | Parent | Fallback now |
  |---|---|---|---|---|
  | aun.negros_bukidnon | 84,177 | Bukidnon in Negros, Magahat, Ituman, Karolano | aun.philippine_highland | aun.other_philippine_highland |
  | aun.yogad | 35,777 | Isabela | aun.philippine_highland | aun.gaddang |
  | aun.kamigin | 23,649 | 20% of Camiguin | aun.philippine_lowland | aun.other_philippine_highland |

- **Not proposed, because an existing leaf covers them:** Agta-Tabangnon (92,571, aun.aeta),
  Dibabawon (43,351, Manobo), Ata (Ata Manobo is an alt name), Jama Mapun (alt name of Sama-Bajau),
  Kolibugan, Palawani and Guiangan.
- **Open questions:**
  - Tagakaulo (152,604) speaks a Kalagan language but is filed under B'laan in groups.yaml.
  - Indians in the Philippines (23,464) are mostly Sindhi and Punjabi, but they take India's
    national mix (28% Hindi). A cited PHL–IND diaspora override would fix this.

## 3. National totals (data/stats/PHL.json, before → after)

| Group | PSA 2020 (census %) | Before % | After % |
|---|---|---|---|
| Tagalog | 26.54 | 26.56 | 26.60 |
| Bisaya/Binisaya | 14.29 | 14.43 | 14.31 |
| Ilocano | 8.05 | 8.11 | 8.05 |
| Cebuano | 7.99 | 8.02 | 8.00 |
| Hiligaynon | 7.92 | 7.95 | 7.94 |
| Bikol | 6.52 | 6.56 | 6.52 |
| Waray | 3.78 | 3.80 | 3.78 |
| Kapampangan | 2.95 | 2.97 | 2.95 |
| Maguindanao | 1.86 | 1.88 | 1.86 |
| Pangasinan | 1.85 | 1.87 | 1.86 |
| Maranao | 1.66 | 1.68 | 1.65 |
| Tausug | 1.49 | 1.51 | 1.48 |
| Aklanon | (in "other local") | 0 | 0.49 |
| Sambal | (in "other local") | 0 | 0.15 |
| Han (unspecified) | 0.09 Chinese | 0.14 | 0.08 (+0.03 PRC mix) |

- **Large groups.** The national shares were already right, because national_targets came from the
  same census through the World Bank report. Every large group is within 0.1 point of the census.
- **The brief's "Cebuano ~14%"** is the census's *Bisaya/Binisaya* category. Cebuano proper is 8.0%.
- **Foreign-origin people** fell from 315k to 272k. The modelled build raised groups to a UN DESA
  floor, which adapter countries do not get. The minorities overlay still raises Koreans to 52,700
  and Japanese to 13,300 (cited 2024–25 counts).

## 4. Province patterns (dots before → after; census = the table)

| Unit | Group | Census % | Before % | After % |
|---|---|---|---|---|
| Ilocos Norte | Ilocano | 93.8 | 92.5 | 93.9 |
| La Union | Ilocano | 82.1 | 85.0 | 82.2 |
| Isabela | Ilocano | 63.4 | 53.1 | 63.4 |
| Pangasinan | Pangasinan | 49.3 | 34.9 | 49.5 |
| Cebu (province) | Cebuano | 97.4 | 65.6 | 96.3 |
| Cebu (province) | Bisaya | 1.0 | 19.6 | 1.0 |
| Lanao del Sur | Maranao | 93.3 | 62.3 | 93.7 |
| Sulu | Tausug | 87.8 | 74.5 | 87.9 |
| Maguindanao + Cotabato City | Maguindanao | 66.1 | 39.1 | 64.8 |
| Pampanga | Kapampangan | 79.8 | 60.5 | 79.7 |
| Benguet | Kankanaey | 46.5 | 15.5 | 47.8 |
| Aklan | Aklanon | (87.6 other local) | 0 | 84.8 |
| Davao City | Bisaya | 61.6 | 54.9 | 62.7 |
| Manila | Tagalog | 52.8 | 69.8 | 53.6 |
| Bohol | Boholano | 91.1 | 73.1 | **82.8** |
| Negros Occidental | Hiligaynon | 84.1 | 46.8 | **78.1** |

- **Most units match the census.** The census answer differs most from the old model in two places.
  In Cebu, people answer *Cebuano*, not Bisaya. In Negros Oriental (91%), Davao and Leyte, the
  answer is *Bisaya*.
- **The bold rows are still off.** That gap comes from the relocate rows (section 5), not from the
  adapter: before overlays, the stage counts match the census.
- **Chinese and foreigners in Manila and Makati** (people shown as dots):
  - **Manila:** foreign-origin people went from 12,100 to 39,700. Han unspecified rose from 4,500
    to 24,500, and Chinese are 1.3% + 0.3% (census Chinese 1.64%: 30,116, Binondo/Tondo).
  - **San Juan:** Chinese went from 0.05% to 3.7% (census 3.8%; Greenhills).
  - **Makati:** foreign-origin people went from 4,400 to 9,200, mostly Chinese 2,100, Koreans
    1,400, Indians, Japanese and Americans. The census has 1,546 Indians and 1,097 Indian
    citizens.
  - **Quezon City:** from 13,700 to 24,200.
  - **Taguig/BGC:** fell from 6,600 to 3,700. The census counts only 797 foreign citizens in
    Taguig's household population; the remaining foreigners there are Koreans and Japanese added
    by the minorities overlay.
  - **Angeles:** Americans 1,074 and Koreans 1,062 (census), plus the Korean overlay.

## 5. Overlay rows that the census makes redundant (listed, not deleted)

**`taxonomy/overlays/relocate_asia.csv`, all 31 PHL rows: recommend dropping.** They were written so
that a national mix would land in the right regions. Now the census already places every group by
province, and a relocate row can only either:

- do nothing (the census already has the wanted share inside the circle), or
- move people *against* the census.

The 65 km circle around Cebu, for example, takes in western Bohol and eastern Negros. "Negros
Oriental 9% of all Cebuano" pulls 537k Cebuano into a province whose people answered *Bisaya*.
In this build the rows moved 909k Hiligaynon, 574k Cebuano, 221k Waray, 132k Karay-a, 100k
Boholano, 79k Surigaonon, 79k Zamboangueño and 29k Masbateño. As a result:

- Bohol Boholano: 91.1 (census) → 82.8, and Bohol Cebuano 2.1 → 12.9;
- Negros Oriental Bisaya: 91.0 → 75.3;
- Negros Occidental Hiligaynon: 84.0 → 78.1;
- Antique Karay-a: 82.8 → 72.2;
- South Cotabato Hiligaynon: 49.8 → 56.3;
- Zamboanga City Zamboangueño: 37.7 → 43.4.

In the table, "census in place" is the share of the group's national census count inside the
row's circle, before overlays. "Would move" is the shortfall the row asks for.

| Group | Place (radius) | Row share | Census in place | Would move |
|---|---|---|---|---|
| aun.ilocano | Ilocos Norte (45 km) | 0.063 | 0.067 | 0 |
| aun.ilocano | Ilocos Sur (40 km) | 0.068 | 0.061 | 65,886 |
| aun.ilocano | La Union (25 km) | 0.069 | 0.047 | 204,557 |
| aun.ilocano | Pangasinan (east and west) (45 km) | 0.100 | 0.159 | 0 |
| aun.ilocano | Isabela (60 km) | 0.130 | 0.128 | 21,546 |
| aun.ilocano | Cagayan (50 km) | 0.090 | 0.080 | 96,902 |
| aun.ilocano | Nueva Vizcaya and Quirino (35 km) | 0.040 | 0.031 | 82,267 |
| aun.bikol | Camarines Sur (50 km) | 0.256 | 0.283 | 0 |
| aun.bikol | Albay (35 km) | 0.170 | 0.207 | 0 |
| aun.bikol | Sorsogon (35 km) | 0.085 | 0.100 | 0 |
| aun.bikol | Camarines Norte (30 km) | 0.080 | 0.066 | 103,486 |
| aun.bikol | Catanduanes (30 km) | 0.029 | 0.033 | 0 |
| aun.hiligaynon | Iloilo and Guimaras (55 km) | 0.280 | 0.352 | 0 |
| aun.hiligaynon | Negros Occidental (50 km) | 0.244 | 0.224 | 180,706 |
| aun.hiligaynon | South Cotabato and General Santos (45 km) | 0.100 | 0.076 | 225,139 |
| aun.hiligaynon | Cotabato province (Kidapawan, Midsayap) (45 km) | 0.070 | 0.054 | 145,971 |
| aun.cebuano | Cebu (65 km) | 0.470 | 0.465 | 44,889 |
| aun.cebuano | Negros Oriental (45 km) | 0.090 | 0.032 | 537,477 |
| aun.waray | Samar (Catbalogan, Calbayog) (55 km) | 0.162 | 0.172 | 0 |
| aun.waray | Northern Samar (40 km) | 0.100 | 0.112 | 0 |
| aun.waray | Eastern Samar (45 km) | 0.051 | 0.059 | 0 |
| aun.waray | Northern and eastern Leyte (Tacloban) (40 km) | 0.214 | 0.164 | 219,194 |
| aun.tausug | Sulu (55 km) | 0.441 | 0.486 | 0 |
| aun.maguindanao | Maguindanao and Cotabato City (45 km) | 0.550 | 0.568 | 0 |
| aun.maranao | Lanao del Sur and Marawi (45 km) | 0.550 | 0.688 | 0 |
| aun.boholano | Bohol (45 km) | 0.541 | 0.591 | 0 |
| aun.masbateno | Masbate (55 km) | 0.750 | 0.711 | 30,892 |
| aun.capiznon | Capiz (35 km) | 0.700 | 0.913 | 0 |
| aun.karay_a | Antique (45 km) | 0.514 | 0.398 | 76,279 |
| aun.surigaonon | Surigao del Norte and del Sur (60 km) | 0.700 | 0.572 | 80,582 |
| aun.zamboangueno | Zamboanga City (25 km) | 0.750 | 0.609 | 80,152 |

The rows with "0" are redundant. The others contradict the census: a circle around a provincial
capital is not the province, and the census province share is the better figure. The relocate step
runs per group, so the zero rows still count towards their group's total want; drop them all.

**`taxonomy/overlays/relocate_expats.csv`, 37 PHL rows: recommend dropping, lower certainty.**

- **Western and African American rows.** The rows for nwe.english, nwe.german_people, nwe.irish
  and afd.african_american (8 places each) spread a UN DESA stock towards expat hubs. These groups
  now come from census units (American, British, German … by province and city). The rows moved
  4,801 English, 3,309 Germans, 1,446 Irish and 930 African Americans into circles, away from where
  the census puts them, for example retirees in Negros Oriental and Cavite.
- **Korean and Japanese rows.** eas.korean_people (7 rows) and eas.japanese (5 rows) also move
  census-placed people. The Japanese rows moved 4,861, including Nikkei descendants in Davao.
- **Keep the minorities rows.** `minorities_expats.csv` (12 PHL rows: Korean 52,700, Japanese
  13,300, raise only) adds post-census residents in the same hubs, which is a different job.
  These rows should stay.

**Unchanged and still relevant:** `european_minorities.csv` (PHL Germans/British, raise only) and
`jewish_countries.csv` (200, placed). The UN DESA floor in `second_generation` no longer applies to
PHL as an adapter country, so foreign-born totals come from the census (2020) plus the
minorities rows.

## 6. Limits

- The census is the 2020 household population; institutional people are excluded. Counts are
  scaled to the 2025 grid per unit.
- Units are about 1 M people. Inside a province the mix is uniform. For example, Bukidnon's
  Higaonon uplands and lowland settlers share one mix. Municipal tables for CAR, MIMAROPA and Bicol
  would fix this where they exist (PSA regional releases, blocked to scripts).
- **Low-confidence calls:** Batangan read as Tagalog, the Swiss coding slip, and Diangan, Langilan
  and other small scattered categories.
- The CIT mixes are written into crosswalk.csv from today's builds of the origin countries.
  Re-running `python3 sources/PHL/adapter.py --crosswalk` refreshes them.
- `dots validate` reports the three proposed ids as unknown in crosswalk.csv until they are merged.
  The build itself uses the fallbacks.
