# Belgium (BEL): origin groups inside cities, implementation

Date: 3 December 2026. Implementer: Claude. Builds on the city-detail audit (`audit.md` section 3.15, rank 15), which found Statbel's own files behind a captcha and left Belgium on the 1 km grid with one national country split.

## 1. Summary

- **What was missing.** The 1 km grid placed people born in another EU state and people born outside the EU. Each group was then split into countries with one national table. Every Belgian city therefore had the same mix of origins, and each origin group was spread about 45 / 27 / 28 % over Flanders, Brussels and Wallonia: Dutch, Italians and Turks alike.
- **What is used now.** The same Statbel register data, reached through official regional portals:
  - **Flanders** (Provincies in Cijfers): birth nationality by **statistical sector** (9,845 sectors). It has 14 origin groups plus the 50 largest countries, and 218 countries by commune, as of 1 Jan 2026.
  - **Brussels** (IBSA): birth nationality by commune for 70 countries (2026). The Monitoring des quartiers adds 9 current-nationality groups by **statistical sector** (724 sectors, 2025).
  - **Boundaries**: Statbel sector polygons, taken from the Flemish geo service.
- **What the adapter does now.**
  - It keeps the 2021 census counts: born in Belgium, in another EU state, outside the EU.
  - It splits each commune's foreign-born into countries by IPF, so the national Eurostat totals by country of birth are kept exactly.
  - In Flanders and Brussels it places each country's people on sectors with `pipeline.finesplit.disaggregate`.
  - Wallonia stays on 1 km cells, with a Walloon country split instead of the national one.
- **Result.** Origins now sit in the right region and neighbourhood:
  - The Dutch are 88 % in Flanders, Italians 64 % in Wallonia and Moroccans 40 % in Brussels.
  - Ghent's Turks and Bulgarians sit around Dampoort, Sluizeken-Tolhuis and the Brugse Poort.
  - Moroccans sit in Molenbeek, Anderlecht, Kiel and Borgerhout; EU expats in Ixelles, Etterbeek, Saint-Gilles and the European Quarter.
  - Before the overlays, the Antwerp sector distribution of each origin matches Antwerp's own city table at r = 0.97–1.00.
- **National totals.** The main groups are within ±1 % of the previous build: Moroccan +0.7, Italian −0.3, French +0.6, Turkish −0.7, German −0.4, Romanian +0.2 and Polish −0.7 %. The larger changes are explained in section 4.1. Most come from refreshed origin mixes, which are not part of this change. People born in the USSR, Yugoslavia and Czechoslovakia are now counted under their successor states; before, they were spread over every other origin.

## 2. Sources found

| Route tried | Result | Used |
|---|---|---|
| statbel.fgov.be direct file links (`/sites/default/files/files/opendata/...`) | The captcha (F5 TSPD) also covers file URLs | no |
| data.gov.be | Same captcha | no |
| Statbel **beSTAT API** (`bestat.statbel.fgov.be/bestat/api/views/`) | Answers with JSON, CSV or XLSX, but only for the published standard views: Belgium, regions and provinces, Belgian / EU / non-EU nationality. A custom view needs an account. | no (too coarse) |
| **Provincies in Cijfers** (`provincies.incijfers.be`, ABF Swing viewer 7) | The viewer's JSON API builds any table from a permalink-style request (`POST viewer/api/workspace/<ws>/presentationfromurl` with `{"var","geolevel"}`; cube dimensions are chosen with `dimension/selectall` or `dimension/toggle`). It covers all Flemish municipalities at **statistical-sector** level and has birth nationality, origin (*herkomst*, which includes the parents' nationality) and current nationality: 14 groups by sector and 218 countries by commune (cube `kubus1117_gnatdetail_zreg`). A country × sector table is refused above about 90 k cells, so the 50 largest origins were fetched in batches of 8. Brussels shows "?". | **yes** |
| Gent in cijfers (`gent.incijfers.be`) | Same Swing platform and the same Provincies in Cijfers series. Ghent's own series add no country detail. | via Provincies |
| **Antwerp Stad in Cijfers** (`stadincijfers.antwerpen.be`) | The host sends an incomplete TLS chain. It works once the issuer's intermediate (GEANT TLS RSA 1, from the certificate's AIA URL) is added to the CA bundle; verification stays on. Cube `basecube2` gives **321 buurten (= sectors) × 189 origin countries**, *herkomst* including parents, 2026. | validation only (Provincies covers Antwerp) |
| **IBSA** `1.3_population_nationalites_20260826.xlsx` | Table 1.3.2.4 gives birth nationality by Brussels commune and by region (Flanders, Wallonia, Belgium), 70 named countries + "other" per continent, 1 Jan 2026. | **yes** (Brussels communes, Walloon row) |
| **IBSA Monitoring des quartiers** (`monitoringdesquartiers.brussels`, same TLS fix; data from `geodata.perspective.brussels/api/geodata/mdq/dataset/<id>`) | Nationality groups (EU-14, French, EU-13, Turkey, North Africa, sub-Saharan Africa, Latin America, other OECD, other) as % by **statistical sector (724)**, quartier (145) and commune, 2025. Density per sector; sector polygons via `ref/S`. "Rest of Europe" has no 2025 sector series. Nationality at birth and origin are not available by sector. | **yes** |
| Flemish **Gemeente-Stadsmonitor** / Statistiek Vlaanderen | "Bevolking naar herkomst" by commune, but only as Power BI or Datawrapper charts. The same data are in Provincies in Cijfers. | no |
| Wallonia: IWEPS **WalStat** (`opendata.iweps.be/api/data/...`, CC0) | Commune level only: non-Belgians, European and EU-27 nationals. The infra-communal "quartiers" have no nationality series. | no (coarser than the grid) |
| Liège, Charleroi city portals | Nothing found by origin below the commune | no |
| **Statbel sector boundaries** | `geo.api.vlaanderen.be/StatistischeSectoren` (OGC API Features / WFS) serves **all of Belgium**: 20,781 sectors, 565 communes (2025 mergers), Statbel vintage. | **yes** |

Downloads are in `data/raw/bel/city/` (36 MB; SHA-256 values are in `sources/BEL/source.yaml`). `sources/BEL/fetch_city.py` re-fetches them.

- `statbel_sectors.gpkg`: all sectors, EPSG:31370, simplified to 3 m. 31 MB.
- `flanders/`, 1.9 MB:
  - `gnat14_statsec_2026.csv`, `gnat14_gemeente_2026.csv`: 14 birth-nationality groups and population, by sector and by commune.
  - `gnat_detail_gemeente_2026.csv`: 218 countries by commune.
  - `gnat_top50_statsec_2026.csv.gz`: 50 countries by sector.
  - `herkomst14_statsec_2026.csv.gz`: origin incl. parents, 14 groups; not used, kept for a later second-generation step.
- `ibsa/`, 2.7 MB: the xlsx, `mdq_ref_S.geojson` (724 sector polygons), and `mdq_S2025/*.json` (9 nationality shares + density by sector).
- `antwerpen/stadincijfers_basecube2_herkomst_buurt_2026.csv.gz` (70 KB): validation only.

## 3. What is implemented (`sources/BEL/adapter.py`)

1. **Counts (unchanged source).** Eurostat Census 2021 1 km grid gives NAT, EU_OTH and OTH per cell. Cells under 50 people take their 10 km cell's shares, as before. The cells are cut by the 565 communes and shared out by area.
2. **Country of birth by commune (IPF).** The rows are the 285 Flemish communes, the 19 Brussels communes and Wallonia as one row; each row's EU-born and non-EU-born total comes from the grid. The columns are the Eurostat migr_pop3ctb 2021 counts by country of birth (205 origins), so national totals are exact. The seed is each row's birth-nationality mix:
   - Flanders: Provincies in Cijfers, 218 countries.
   - Brussels: IBSA, with "other" per continent spread over the unlisted countries by their national counts.
   - Wallonia: the IBSA Walloon row.
   - Every seed is blended 2 % with the national mix, so any origin can occur anywhere.
   - The IPF converges to within 0.3 people per row.
3. **Former states.** Eurostat EX_SU (58,063), EX_YU (44,792) and CZ_SK (7,819) are now origins in their own right, as `SUN`, `YUG` and `CSK`. Each takes its successor states' mixes, weighted by Belgium's 2021 country-of-birth counts for those states. Before, these 111 k people were dropped from the weights and so spread over all other origins.
4. **Placement in Flanders and Brussels** (`pipeline.finesplit.disaggregate`, `quantum=1`). Each (commune, origin) count is split over the commune's sectors in proportion to the fine table, using the first category in its chain that has people in the commune:
   - Flanders, an origin: `c:<ISO3>` (the 50 largest) → `g:<group>` (14 groups) → population.
   - Flanders, born in Belgium: `g:NAT`, defined as population − 0.8 × people with a foreign birth nationality. In Belgium about 2.4 M foreign-born stand against about 3.0 M people with a foreign birth nationality, hence 0.8. Belgian birth nationality alone left too few Belgium-born in immigrant neighbourhoods for the second-generation overlay to convert.
   - Brussels: `g:<MdQ group>`: EU-14 (without France), FR, EU-13, TUR, NAF, SSA, LAT, OECD, OTH. Western non-EU Europe follows EU-14 and the rest of Europe EU-13. Born in Belgium follows the remainder.
   - Suppressed sector cells (`x`, 1–4 people) get the commune remainder shared equally, clipped to [1, 4].
   - `finesplit.check_invariant` confirms that commune × origin totals are unchanged.
   - Of the placed people, 0.83 M followed a country-specific sector table and 7.05 M a group table (including the born in Belgium).
5. **Units.**
   - Flemish Statbel sectors and Brussels MdQ sectors, with **the commune as `rescale_group`**: the grid is matched per commune and the sector split kept (D-014).
   - Walloon 1 km cells cut to Wallonia, with the 10 km cell as rescale group (as before), and the Walloon country split.
   - In total: 22,194 units (9,845 + 724 + 11,625).
6. **Crosswalk.** `crosswalk.csv` now has one block per origin (`BE|C|<ISO3>`, 207 source codes, 3,426 rows) with the origin's current mix (`pipeline.origin.origin_mix`). Leaves under 0.1 % of an origin are dropped. The old class-level crosswalk dropped leaves under 0.05 % of the whole class and renormalised, which inflated the large groups by about 7 % and removed the long tail. Wallonia's EU and non-EU mixes are built at run time from these rows.
7. **Not changed.** `pipeline/overlay.py`, `resolve.py`, `origin.py` and `finesplit.py`. The build was run only as `flock /tmp/worlddots-build.lock python3 -m pipeline.world build BEL --jobs 1` (about 58 s). Tiles were not rebuilt.

## 4. Checks

### 4.1 National totals (after all overlays; `data/stats/BEL.json`)

`before` is the committed build of 1 Dec. `old method, fresh mixes` is the old adapter with its crosswalk regenerated today: a build made only to separate the two effects. `new` is this build.

| Group | before | old method, fresh mixes | new | mix refresh | this change | total |
|---|---:|---:|---:|---:|---:|---:|
| nwe.flemish | 5,665,976 | 5,697,508 | 5,678,164 | +0.6 % | −0.3 % | +0.2 % |
| nwe.walloon | 3,295,011 | 3,321,529 | 3,288,840 | +0.8 | −1.0 | −0.2 |
| mena.moroccan_arab | 278,455 | 279,602 | 280,332 | +0.4 | +0.3 | **+0.7** |
| seu.italian_people | 256,735 | 252,299 | 256,005 | −1.7 | +1.5 | **−0.3** |
| nwe.french_people | 191,172 | 190,888 | 192,282 | −0.1 | +0.7 | **+0.6** |
| nwe.dutch_people | 152,033 | 151,364 | 147,753 | −0.4 | −2.4 | −2.8 |
| iac.turkish | 143,845 | 143,049 | 142,891 | −0.6 | −0.1 | **−0.7** |
| nwe.german_people | 136,205 | 137,055 | 135,621 | +0.6 | −1.0 | **−0.4** |
| eeu.romanian | 114,991 | 114,684 | 115,211 | −0.3 | +0.5 | **+0.2** |
| eeu.ukrainian | 97,114 | 103,023 | 99,330 | +6.1 | −3.6 | +2.3 |
| eeu.polish | 80,046 | 80,307 | 79,450 | +0.3 | −1.1 | **−0.7** |
| mena.syrian | 48,437 | 49,428 | 49,498 | +2.0 | +0.1 | +2.2 |
| eeu.bulgarian | 41,091 | 41,728 | 42,065 | +1.5 | +0.8 | +2.4 |
| seu.spanish | 57,365 | 38,414 | 38,272 | −33.0 | −0.4 | −33.3 |
| mena.amazigh_unspecified | 36,133 | 3,326 | 3,174 | −90.8 | −4.6 | −91.2 |
| eas.han.unspecified | 28,294 | 8,331 | 7,657 | −70.6 | −8.1 | −72.9 |
| nwe.english | 23,272 | 25,197 | 21,515 | +8.3 | −14.6 | −7.6 |
| mena.iraqi_arab | 22,547 | 21,075 | 18,295 | −6.5 | −13.2 | −18.9 |
| eeu.russian | 12,991 | 12,969 | 27,475 | −0.2 | +111.9 | +111.5 |
| eeu.serb | 4,688 | 4,744 | 23,503 | +1.2 | +395 | +401 |
| total people | 11,756,332 | | 11,757,154 | | | +0.01 |

The deviations above ±1 % have the following causes:

- **Mix refresh.** This is not part of this change. The origin countries' builds now carry sub-ethnic detail: Spain → Catalan, Andalusian, Canarian…; China → Han sub-groups; Morocco's "Amazigh unspecified" → Shilha, Riffian, Central Atlas; Ghana's Akan → Asante, Fante… Regenerating the crosswalk, as NOTES.md prescribes, picks these up.
- **Former states.** Russians and Serbs rise. Ukrainians rise less, because the second-generation overlay already raises them to the 2026 refugee stock.
- **No more tail inflation.** Groups that the second-generation overlay does not raise (English, Iraqi Arab, Fula, Kongo, Banyarwanda, Algerian Arab) now equal Eurostat's count for their countries times the origin mix. The old crosswalk renormalised after dropping the tail and so put roughly 7 % more people in large groups, plus the share of the former states.
- **Dutch −2.4 %.** The second-generation overlay caps additions at 60 % of a unit's other people. Dutch people are concentrated in Flemish border villages (Baarle-Hertog, Lanaken, Essen …), so at sector level the cap binds: 4.1 k of the Dutch target (152 k) could not be placed. The overlay added 615 k second-generation people, against 626 k before.

### 4.2 Regions (share of each group's dots in Flanders / Brussels / Wallonia)

| Group | before | after |
|---|---|---|
| Dutch | 41 / 26 / 33 | **88 / 5 / 7** |
| Italian | 41 / 26 / 33 | **18 / 18 / 64** |
| French | 40 / 26 / 33 | **13 / 35 / 51** |
| Moroccan | 47 / 29 / 25 | **37 / 40 / 23** |
| Turkish | 45 / 30 / 25 | **59 / 18 / 23** |
| Polish | 42 / 25 / 33 | 57 / 26 / 16 |
| Romanian | 43 / 26 / 31 | 48 / 32 / 20 |
| Bulgarian | 43 / 26 / 30 | 61 / 27 / 12 |
| Congo-basin Bantu (bnt.*) | 47 / 26 / 27 | 34 / 30 / 36 |

### 4.3 Brussels communes (% of population, post-overlay counts)

| Commune | Moroccan | Turkish | DRC-mix groups | EU-14 + UK expats | Polish | Romanian | Bulgarian |
|---|---:|---:|---:|---:|---:|---:|---:|
| Molenbeek | **25.1** | 1.4 | 3.3 | 7.3 | 1.0 | 3.5 | 0.2 |
| Koekelberg | 19.0 | 1.2 | 4.3 | 7.7 | 1.3 | 5.5 | 0.4 |
| Anderlecht | 17.2 | 1.8 | 2.8 | 9.5 | 1.8 | 4.9 | 0.6 |
| Bruxelles | 15.7 | 2.2 | 3.2 | 14.3 | 1.4 | 3.3 | 0.9 |
| Saint-Josse | 14.4 | **8.7** | 2.8 | 10.8 | 1.4 | 5.1 | **3.6** |
| Schaerbeek | 12.9 | **7.2** | 2.2 | 11.9 | 1.6 | 3.1 | **3.2** |
| Saint-Gilles | 12.0 | 0.6 | 2.6 | 24.8 | 1.9 | 2.0 | 0.4 |
| Ixelles | 6.7 | 1.3 | 2.4 | **30.0** | 1.5 | 1.8 | 0.4 |
| Etterbeek | 4.9 | 0.9 | 2.2 | **26.1** | 2.9 | 2.2 | 0.7 |
| Woluwe-St-Pierre | 3.0 | 1.6 | 1.7 | 20.7 | 1.7 | 1.7 | 0.5 |
| Brussels region | 12.2 | 2.2 | 2.8 | 14.9 | 1.6 | 3.0 | 0.9 |

### 4.4 Named neighbourhoods (sums of sectors, post-overlay counts)

| Area | Population | Moroccan | Turkish | DRC-mix | EU-14 expats | Bulgarian |
|---|---:|---:|---:|---:|---:|---:|
| Anderlecht sectors A0*–A1* (Cureghem) | 24,492 | 18.5 | 1.6 | 2.5 | 8.9 | 0.7 |
| European Quarter (Léopold, Schuman, Luxembourg, Ambiorix, Trèves, Wiertz sectors) | 20,352 | 10.6 | 2.0 | 2.2 | **25.4** | 1.2 |
| Matonge (Porte de Namur, Saint-Boniface, Place de Londres) | 7,978 | 4.7 | 1.9 | 3.9 | 28.8 | 0.5 |
| Antwerp city | 545,762 | 8.4 | 2.6 | 0.7 | 3.9 | 0.8 |
| Antwerp Kiel (sectors F*) | 23,956 | **21.9** | 5.5 | 1.1 | 3.6 | 0.8 |
| Borgerhout (sectors S*) | 43,636 | **17.4** | 1.0 | 0.8 | 3.8 | 0.2 |
| Antwerpen-Noord (sectors C, H, J: Noordwijk, Stuivenberg, Dam-Schijnpoort) | 62,376 | 8.9 | 3.6 | 0.9 | 5.1 | 0.9 |
| Ghent city | 268,003 | 1.5 | 4.3 | 0.4 | 2.4 | 3.0 |
| Ghent Brugse Poort / Rabot / Wondelgemstraat / Bloemekens | 21,765 | 4.0 | **8.2** | 1.2 | 1.7 | **6.1** |
| Ghent Dampoort / Sluizeken-Tolhuis / Muide | 12,858 | 0.8 | **15.8** | 0.4 | 2.3 | **12.4** |

Against the known patterns:

- **Moroccans** concentrate in Molenbeek, Anderlecht/Cureghem, Koekelberg, Bruxelles (Marolles, Anneessens), Saint-Josse and Schaerbeek; in Antwerp in Kiel and Borgerhout (2–2.6 × the city average).
- **Turks** concentrate in Saint-Josse and Schaerbeek; in Ghent in the Brugse Poort and Dampoort / Sluizeken-Tolhuis (2–4 × the city average). Ghent's Bulgarians, mostly Bulgarian Turks, are in the same places.
- **EU expats** concentrate in Ixelles, Etterbeek, Saint-Gilles and the European Quarter (1.7–2 × the region).
- **Poles and Romanians:**
  - In Brussels, Poles are highest in Etterbeek, Woluwe-Saint-Lambert and Auderghem. Romanians are highest in Koekelberg, Saint-Josse, Anderlecht (Veeweyde, Bizet) and Ganshoren, as the EU-13 sector series and the commune birth-nationality table show.
  - In Antwerp, Poles are in the Stationswijk and Deurne, from the country-specific Flemish sector table.
- **Not matched: Congolese in Matonge.** The DRC-mix groups are only 1.4 × the region average there (3.9 vs 2.8 %). The Brussels sector series counts *current* sub-Saharan nationals, and they are not concentrated in Matonge: Porte de Namur 3.3 % vs a regional mean of 2.2 %. The highest are student and hospital sectors (Saint-Luc, Hôpital Érasme / ULB, campus). Most Congolese-origin Brusselers are Belgian nationals, and Matonge is more a commercial centre than a residential one. A sector-level origin or birth-nationality table for Brussels would be needed to do better.

### 4.5 Validation against an independent publisher (Antwerp)

Stad in Cijfers publishes *herkomst* (origin including the parents' first nationality) by country for Antwerp's 321 buurten. These are Statbel sectors, published by the city with a different definition. The correlation of sector shares with this build's stage-5 counts (before overlays, sectors ≥ 300 people, n = 229) is:

| Moroccan | Turkish | Polish | Romanian | Bulgarian | Dutch | Afghan groups | Congo-basin Bantu |
|---|---|---|---|---|---|---|---|
| 0.99 | 0.97 | 0.99 | 0.97 | 1.00 | 0.90 | 0.98 | 0.82 |

After the overlays, single sectors become noisy: the second-generation overlay adds whole dots of 100 people, which is 15–30 % of a small sector. Use areas of several sectors (4.4), not single sectors, to judge the final counts.

### 4.6 Dissimilarity across sectors, before vs after (from dots)

D is computed from dots, 100 people each, on the same sector polygons for both builds. Both builds have the same sampling noise, which raises D for small groups.

| City | Moroccan | Turkish | Italian | French | Polish | Bulgarian | EU-14 |
|---|---|---|---|---|---|---|---|
| Brussels | 0.30 → 0.36 | 0.43 → 0.66 | 0.38 → 0.44 | 0.43 → 0.41 | 0.64 → 0.55 | 0.78 → 0.77 | 0.28 → 0.35 |
| Antwerp | 0.32 → 0.41 | 0.51 → 0.50 | 0.47 → 0.81 | 0.61 → 0.88 | 0.74 → 0.58 | 0.90 → 0.75 | 0.30 → 0.35 |
| Ghent | 0.47 → 0.75 | 0.64 → 0.52 | 0.49 → 0.87 | 0.59 → 0.94 | 0.81 → 0.92 | 0.95 → 0.58 | 0.36 → 0.58 |

D also moves with the group's city share. Ghent's Turks and Bulgarians are now 4.3 % and 2.9 % instead of 1.8 % and 0.2 %, so their D falls even though they are placed by sector. D from counts after the change (no dot noise): Brussels Moroccan 0.33, Turkish 0.49, EU-14 0.32; Antwerp Moroccan 0.38, Turkish 0.40; Ghent Turkish 0.41, Bulgarian 0.47.

### 4.7 Liège and Charleroi

They are still on 1 km cells, so within-city placement is unchanged. The Walloon country split replaces the national one:

| City | Italians | Moroccans | French |
|---|---|---|---|
| Liège | 2.7 → 5.4 % | 6.7 → 5.8 % | 2.1 → 3.0 % |
| Charleroi | 2.4 → 4.3 % | 3.8 → 3.6 % | |

## 5. What remains

1. **Wallonia below the region.** No commune or sector origin table was reachable. Statbel's "population by nationality by commune and sector" files would do it, but they sit behind the captcha; a manual download would allow the same IPF + sector step for Liège, Charleroi, Verviers, Mons, etc. WalStat has only Belgian / EU / non-EU nationality by commune, which the grid already resolves.
2. **Brussels sector categories.** Brussels has 9 current-nationality groups only. A manual export of Statbel's sector table, or a request to IBSA for birth-nationality groups by sector, would place Congolese-origin, Turkish-origin and Moroccan-origin Belgians better.
3. **Second generation.** The Flemish *herkomst* table (origin incl. parents, 14 groups by sector, saved) could place the second-generation overlay's additions directly, instead of "where the first generation lives". That needs an overlay change; `overlay.py` was not touched.
4. **60 % cap.** At sector level the second-generation cap binds in places where a group is a local majority (Dutch border villages, a few Molenbeek and Kiel sectors): −4 k Dutch nationally, and 11 k fewer additions overall. A cap per rescale group (commune) rather than per unit would fix it; that is an `overlay.py` decision.
5. **Former states.** Successor weights use the successor states' own Belgian counts. USSR-born people (older migrants) may lean more to Russia and Ukraine than these weights do.
6. **Tiles.** Not rebuilt (`python3 -m pipeline.world tiles BEL` when the world tiles are next made).

## 6. Files changed

- `sources/BEL/adapter.py`: new method.
- `sources/BEL/crosswalk.csv`: per-origin blocks, regenerated.
- `sources/BEL/source.yaml`: units, mix level, `fine_level`, `fine_source`, SHA-256 values, known problems.
- `sources/BEL/NOTES.md`.
- `sources/BEL/fetch_city.py`: new. Re-fetches the city files by hand; not part of the build.
- Build outputs: `data/stats/BEL.json`, `data/dots/BEL.parquet`, `data/interim/BEL/*`.
- `data/raw/bel/city/*`: new downloads.
- Nothing is committed.
