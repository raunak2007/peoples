# Palestine (West Bank, East Jerusalem, Gaza) at neighbourhood level: derived inputs

Built on 2026-12-01 from the raw downloads in `data/raw/isr_pse/`, which are not committed. The build scripts are in
`data/raw/isr_pse/derived/build_scripts/` (`settl.py`, `pse_loc.py`, `gaza.py`).
No adapter code exists yet: there is no `sources/PSE/adapter.py`, and PSE is still modelled from the homeland map.
This directory is the input set for a real PSE adapter.

**Grid fact (checked with rasterio):** the WorldPop 2025 PSE grid (`pse_pop_2025.tif`, sum 5.54M) and the ISR grid
(sum 8.53M) never overlap: zero pixels are valid in both. The PSE grid contains **all of East Jerusalem** (Ramot, Pisgat Ze'ev,
Neve Yaakov, Gilo, Har Homa, the Old City, Shu'fat, Beit Hanina, Silwan, Kafr Aqab and the rest), **all the settlements**, and Gaza
(2.29M, the pre-war distribution). Jabal Mukaber and East Talpiot / Armon HaNatsiv fall in the ISR grid. The Golan is in the ISR grid.
The WorldPop PSE total matches the Palestinian-only PCBS figure. Its cells inside settlement and East Jerusalem Jewish polygons hold only 0.37M
people, against 1.03M Israelis counted there by CBS. **The PSE build must add people to these cells, not only relabel them.**

## Files

### `settlements.csv`: 182 rows
- 131 rows `settlement_type = settlement`: every populated CBS locality in Judea and Samaria (district 7) from
  bycode2025. Columns: point (`lon`,`lat` from CBS ITM coordinates), `population` 2025 (**524,041**), `jews_and_others`,
  `arabs`, `foreigners`, municipal status, year founded. Also `census2022_unit_ids`, which links to polygons and SA detail in
  `sources/ISR/neighbourhoods/areas.csv`. Peace Now's May 2024 population is joined by fuzzy name match for 114/131 rows
  (`peacenow_name`, `peacenow_population_may2024`; the CBS 2025 figure is a median 7% higher).
- 51 rows `east_jerusalem_jewish_neighbourhood`: Jewish-majority CBS census 2022 SAs of Jerusalem whose cells are in the PSE grid,
  scaled to 2025: **218k people**, of whom 5k are Arabs. `neighbourhood_hint` is the nearest of a hand list of neighbourhood
  centre points (Ramot 49k, Pisgat Ze'ev 38k, Gilo 29k, Neve Yaakov 28k, Har Homa 24k, Ramat Shlomo 21k, French Hill 7k,
  Givat HaMatos 6k, Ramat Eshkol 3.5k, Jewish Quarter 3.3k, other 9k). The hint is approximate: it is not a CBS name, because CBS publishes
  SA numbers, not names.
- `in_pse_grid`: whether the point falls on a valid PSE-grid pixel (180/182).

### `outposts.csv`: 441 rows
Peace Now list (Outposts tab, updated October 2026): 179 outposts and 262 farm outposts, with points, year, nearest settlement and
council. **No population is published.** They are mostly tiny (a few to a few dozen people). The CBS settlement totals do not
include them. Use them only as optional small Israeli point populations; the data gives no basis for a figure.

### `localities_pse.csv`: 893 Palestinian communities
OCHA oPt *Palestinian Communities WB/GS* (850 West Bank, 43 Gaza): name (EN/AR), PCBS code, point, `population_2017`
(PCBS Census 2017 as compiled by OCHA; `population_note` holds text such as "with Beit Hanina" where a community is counted
inside another), `population_2026_est` = pop2017 × PCBS governorate projection 2026/2017 (West Bank only; Gaza is set to empty,
see below), `governorate`, `area_type` (city/town/village/camp/bedouin_herder_community/unknown), **`oslo_area`**
(A, B, C, mixed classes, East Jerusalem, NR = nature reserve, H2), and `east_jerusalem` (25 communities, 266k in 2017).
West Bank total: 2.89M located in 2017 against the PCBS West Bank figure of 2.86M. 2026: 3.51M, of which **3.18M are outside East Jerusalem**.

### `gaza_2026.csv`: one row per governorate (5)
| column | meaning |
|---|---|
| `lon`,`lat` | a point in the governorate west of the Yellow Line |
| `area_km2`, `area_west_of_yellow_line_km2` | total area, and the area outside the IDF-controlled zone |
| `pcbs_projection_2026_prewar` | PCBS 2026 projection, made before the war. **Not current** |
| `worldpop2025_total / _behind_yellow_line / _west_of_yellow_line` | WorldPop PSE 2025 people (pre-war layout) |
| `smc_site_population_feb_apr2026` | Site Management Cluster *Site Verification Assessment*, Feb–Apr 2026 (published June 2026): 1,708,822 people in 1,591 active sites |
| `sitelist_active_sites_aug2026`, `sitelist_site_population_aug2026` | SMC/IOM site list, Aug 2026: 1,718 active sites, 1,817,451 people |
| `non_site_population_est` | (2.10M total − 1.82M in sites), spread in proportion to WorldPop west of the line. **Modelled** |
| `population_2026_est` | sites + non-site. Totals 2.10M (North Gaza 0.19M, Gaza 0.46M, Deir al-Balah 0.49M, Khan Younis 0.94M, Rafah 0.02M) |
| `population_behind_yellow_line_2026` | 0. No active displacement site lies inside the May 2026 Yellow Line polygon |
| `ipc_population_apr_jun2026_unverified` | Gaza 688,334 and North Gaza 92,813, from the IPC Special Snapshot Apr–Dec 2026, **seen only in a search-engine extract**. ipcinfo.org returns 403 to this environment, so the figures are unverified |
| `polygon_ref` | OCHA COD-AB admin2 polygon minus the Yellow Line polygon |

Key 2026 facts: the IDF-controlled zone behind the "Yellow Line" (UNRWA DSRM layer of May 2026, labelled "IDF Red Area") covers
**202.6 km², about 55% of the Strip**. WorldPop 2025 still puts **0.80M people** there, and they must be removed. Rafah governorate is
89% behind the line by area, and holds 99% of its WorldPop people there. The orange zone (29.9 km², a coordination-required strip west of the line) holds 26 sites with 21.7k people.
The total of ~2.1M comes from OCHA 2026 statements (cited, for example, in Al Jazeera of 12 Oct 2026, which quotes OCHA; OCHA sitreps say 65% of the population
lives in tents and makeshift shelters).
Governorate totals are uncertain to ±15%. The IPC hint suggests that Gaza governorate (Gaza City) has more non-site residents
(~0.69M in total) than the WorldPop-proportional allocation gives (0.46M).

### `gaza_sites_2026.csv`: 1,718 active displacement sites (Aug 2026)
`site_id, site_name, governorate, neighbourhood, site_type, lon, lat, population, households, in_orange_zone,
near_yellow_line_flag`. Source: ArcGIS Online item 4ca0c37678724ab2bc09c6803c110525 (public, owner an IOM GIS account,
"SiteList_FloodingRisk_2026", modified 2026-08-31), which is the SMC site master list joined to flood risk. No licence is stated:
use it as aggregate input and do not republish it verbatim.

## Raw geometry (in `data/raw/isr_pse/`)
- `hdx/ocha_oslo_areas.zip`: Oslo Areas A, B, C, nature reserves and H2 (OCHA, 2019, HDX `state-of-palestine-other-0-0-0-0-0`).
- `hdx/ocha_wb_village_boundary.zip`: 342 West Bank village boundary polygons (OCHA 2019, CC BY).
- `hdx/ocha_settlements_peacenow.zip`: 201 settlement built-up polygons (Peace Now via OCHA, 2018, CC BY-IGO).
- `hdx/codab_pse_admin_boundaries.geojson.zip`: COD-AB admin 0/1/2 (OCHA, v01 valid 2023-10-19, CC BY-IGO).
- `gaza/unrwa_Yellow_line_updateMay2026.geojson`, `gaza/unrwa_NewOrangeLine_May_2026.geojson`: UNRWA DSRM public
  ArcGIS items b19dad9f… and 859a6523… (May 2026). An earlier version exists (Feb 2026, item 3005c3cc…, polylines; not downloaded).
  The line moved again in Oct 2026 near Shuja'iyya (OCHA sitrep of 15 Oct 2026), which this geometry does not reflect.
- `cbs_gis/cbs_judea_samaria_area.geojson`: CBS J&S area polygon. It **excludes** East Jerusalem.
- `gaza/smc_site_verification_baseline_may2026.pdf` (CCCM cluster site), `gaza/iom_site_management_infosheet_may2026.pdf`,
  `gaza/ocha_gaza_reported_impact_snapshot_2026-02-04.pdf`.

## Sources (retrieved 2026-12-01)
- CBS bycode2025 (repo raw). CBS census 2022 and SA polygons (see the ISR README).
- Peace Now settlements and outposts list: Google Sheet `1Hs_JdYPEs4oXs09zG3Hd4tWBpYo0ImkJ6WuXAEgMi0U`, linked from
  https://peacenow.org.il/en/settlements-watch/settlements-data/population (page updated 19 Oct 2026). No licence; attribution.
- OCHA oPt Palestinian Communities: https://data.humdata.org/dataset/state-of-palestine-admin-level-2-boundaries (2019; licence "Other").
- PCBS *Projected population in Palestine by governorate 2017–2026*: https://www.pcbs.gov.ps/media/f4np1lnh/projected-population-in-the-palestine.xlsx
  (pcbs.gov.ps serves an incomplete TLS chain: fetched with the missing GlobalSign GCC R46 DV intermediate added from GlobalSign's
  AIA URL, verification kept). The **locality-level** PCBS projection tables (statisticsIndicatorsTables.aspx?table_id=695–711)
  no longer exist since the site redesign, so they were **not obtained**.
- UNFPA/PCBS COD-PS 2023 (HDX `cod-ps-pse`), raw only.
- SMC Site Verification Assessment: https://www.cccmcluster.org/resources/gaza-displacement-site-verification-assessment-baseline-findings-may-2026-humanitarian
- OCHA oPt humanitarian situation reports, 2026: https://www.ochaopt.org/content/humanitarian-situation-report-26-november-2026 and earlier.

## Recommended build method (PSE grid)
1. **Zero the Yellow Line zone.** Cells inside `unrwa_Yellow_line_updateMay2026.geojson` get 0 people (−0.80M against WorldPop).
2. **Gaza (2.10M, all `mena.palestinian`).** Put each site's `population` on populated cells within ~300 m of the site point,
   weighted by WorldPop (or evenly when the cells have 0: Mawasi sites sit on sand with few built cells, so allow new cells there).
   Spread the 0.28M non-site population over WorldPop cells west of the line in each governorate. Alternatively, put most of it in
   Gaza City to follow the IPC hint. Control to `population_2026_est` per governorate.
3. **East Jerusalem.** Take it from CBS (`sources/ISR/neighbourhoods/areas.csv`, `area_type == east_jerusalem`, 550k in 2025: Jewish SAs
   218k, Arab SAs 332k). Rasterise the SA polygons over the PSE grid and use each unit's group shares. **Do not also add** the OCHA
   `east_jerusalem == 1` communities (that would double-count about 0.3M). Those points are useful only to place people inside the large
   combined Arab SAs.
4. **Settlements.** Assign the 131 CBS localities (524k, ~99.8% Jews and others) to their cells: by SA polygon where not a stub,
   otherwise by the Peace Now built-up polygon (`ocha_settlements_peacenow.zip`, matched by name or code), otherwise to cells within
   ~600 m of the point. Use the national Jewish subgroup mix (`taxonomy/overlays/jewish_countries.csv` PSE row) or the SA `jo_origin_*_pct`.
   **No Jewish population anywhere else in the PSE grid.** This removes the ~150k Jewish dots now spread over Gaza and northern West
   Bank Palestinian towns.
5. **Palestinian West Bank (3.18M in 2026, outside East Jerusalem).** Make Voronoi cells around `localities_pse.csv` points (or use the OCHA
   village boundaries), clipped to exclude the settlement and East Jerusalem cells. Use `population_2026_est` as the source counts and the
   WorldPop cells for placement; all are `mena.palestinian`. Bedouin/herder communities (`area_type`) are Palestinian Bedouin if a Bedouin
   leaf is wanted. Oslo Area C is useful only for QA: the settlements are all Area C.
6. **Totals.** PSE grid target ≈ 2.10M Gaza + 3.18M WB Palestinians + 0.55M East Jerusalem + 0.52M settlements = **6.36M**,
   against WorldPop PSE 5.54M (only 4.74M after zeroing the Yellow Line zone). Rescale per zone (Gaza / East Jerusalem / settlements /
   Palestinian WB), not over the whole grid, so the zone mixes stay intact.
7. Update `taxonomy/overlays/jewish_countries.csv` thinking: CBS counts ~742k Israelis in the PSE grid (settlements plus EJ Jewish SAs),
   against the 491,100 core Jews in the West Bank row. The difference is East Jerusalem (DellaPergola includes it in the ISR row) and
   "others". The ISR overlay row should then exclude the ~213k East Jerusalem Jews that now sit in the PSE grid.

## Gaps (honest)
- No locality-level PCBS 2025/2026 projection. 2026 = governorate growth × 2017.
- Gaza governorate totals are a model (site counts are measured, non-site residents are modelled). The IPC 2026 tables could not be read.
- There is no official Yellow Line geometry. The UNRWA operational layer (May 2026) is used, and the line has moved since.
- The outposts have no population.

## Not in the public repository

`gaza_sites_2026.csv` (SMC/IOM site list), `outposts.csv` and `settlements.csv` (Peace Now fields) have no stated licence, so they are kept out of git and used only as local build inputs. Re-create them from the sources listed above.
