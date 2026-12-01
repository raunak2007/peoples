# Israel at neighbourhood level: derived inputs

Built on 2026-12-01 from the raw downloads in `data/raw/isr_pse/`, which are not committed. The build scripts
are in `data/raw/isr_pse/derived/build_scripts/` (`isr_units.py`, `bedouin_golan.py`).
No adapter code uses these files yet. They are inputs for a rewrite of `sources/ISR/adapter.py`.

## Files

### `areas.csv`: 3,281 rows, one per census unit
A unit is one CBS **statistical area (SA)**, or a group of SAs that CBS combined for publication
(`stat_area_combined`, e.g. `323+324`). A locality without SAs is one unit.
The rows cover all of Israel, East Jerusalem, the Golan and the Israeli localities in Judea and Samaria (J&S).

| column | meaning |
|---|---|
| `unit_id` | `<locality_code>_<stat_area>`, or `<locality_code>` for a locality without SAs |
| `sa_keys` | one or more `YISHUV_STAT_2022` keys, separated by `\|`, into the CBS SA polygon layer |
| `lon`,`lat` | a point inside the unit polygon (representative point, EPSG:4326) |
| `polygon_file` | `data/raw/isr_pse/derived/isr_census2022_units.geojson`, joined on `unit_id` (SAs dissolved per unit, simplified to 5 m) |
| `population_2022` | CBS Census 2022 population (`pop_approx`, rounded by CBS). For `bycode2025_only` rows this is the 2025 population |
| `main_religion`, `main_religion_pct` | CBS published main religion of the unit and its share (J=Jews, M=Muslims, C=Christians, D=Druze, O=other/no religion). **These are the only official within-locality religion figures.** |
| `jews, muslims, christians_arab, christians_other, druze, other_religion` | **estimated** counts for 2022 (see Method) |
| `foreign_pct` | share of foreign residents (census) |
| `jo_origin_*_pct` | origin continent (Israel / Asia / Africa / Europe / America) of "Jews and others" in the unit (census 2022). Usable for an Ashkenazi/Mizrahi split by SA |
| `locality_*_2025`, `locality_scale_2022_to_2025` | CBS bycode2025 locality totals, and the factor locality pop 2025 / census 2022 |
| `population_2025_est` | `population_2022 × locality_scale` (the same factor for every unit in the locality) |
| `district, subdistrict, natreg` | CBS codes (district 7 = J&S, subdistrict 29 = Golan, 62 = Be'er Sheva) |
| `area_type` | `israel`, `east_jerusalem` (Jerusalem units whose WorldPop cells are in the PSE grid), `golan`, `judea_samaria_settlement`, `negev_bedouin_dispersion` |
| `bedouin_flag` | Muslim-majority unit in the Be'er Sheva subdistrict, or a northern Bedouin locality from a hand list in the script |
| `polygon_area_km2`, `polygon_is_stub` | 129 units (308k people, mostly settlements and small localities) have only a ~100 m placeholder square in the CBS layer. Place these by point, not by polygon |
| `grid_iso3` | which WorldPop 2025 grid holds the unit's cells: `ISR`, `PSE`, or `none` (no polygon, or a stub polygon with no cells) |
| `worldpop2025_isr`, `worldpop2025_pse` | WorldPop 2025 people inside the unit polygon in each grid |
| `religion_target` | how the locality religion totals were set (see Method) |
| `census_sheet` | which census sheet the row came from. `bycode2025_only` = 42 localities that are not in the census file (new or institutional localities, and a few settlements such as Sha'ar Shomron and Tel Tsiyon) |
| `source` | short code: CBS_CENSUS2022, CBS_SA2022_POLY, CBS_BYCODE2025 (see Sources) |

Special row: `unit_id=1997` is CBS "Those residing outside localities in Southern District" (69,810 in 2022).
This is the **Negev Bedouin dispersion / unrecognised villages**. It has no polygon and no coordinates.

### `golan_localities.csv`
Sub-district 29 localities from bycode2025, with points, 2025 population, Jews and others / Arabs, and `group_hint`
(druze = Majdal Shams, Mas'ade, Buq'ata, Ein Qiniyye; alawite_arab = Ghajar; israeli_jewish = the others).
Totals for 2025: Druze villages 25.1k, Ghajar 2.8k, Israeli localities 30.9k.
All Golan units fall in the **ISR** WorldPop grid. The SYR grid holds no Golan population on the Israeli side.

### `negev_bedouin.csv`
- The 18 recognised Arab-majority localities in the Be'er Sheva sub-district (bycode2025: Rahat, Hura, Kuseife,
  Lakiya, Ar'ara-BaNegev, Segev Shalom, Tel Sheva, and the al-Kasom / Neve Midbar villages), with points and 2025 population.
- One row for the unrecognised villages / dispersion: **69,810 (census 2022)**, with no coordinates.

## Sources (all retrieved 2026-12-01)
- **CBS_CENSUS2022**: CBS, *Population and Housing Census 2022: summarized file of broad geographical units*
  (sheets Big Localities / Statistical area / Little Localities):
  `https://www.cbs.gov.il/he/publications/LochutTlushim/2025/Summarized file of broad geographical units - census 2022.xlsx`.
  The same SA table is also on data.gov.il (dataset `2022`, resource 9a9e085f-…; dumped through the CKAN datastore API
  to `cbs_census2022/census2022_selected_by_locality_and_SA.csv`). Licence on data.gov.il: "Other (Open)". CBS terms
  allow reuse with attribution.
- **CBS_SA2022_POLY**: CBS GIS, *Statistical_Areas_2022* (3,857 polygons). This is the official ArcGIS Online item
  372606908bcf49a69adaebc24fefc04a, owner ISRAEL_CBS_GIS:
  `https://services2.arcgis.com/xMRYm7cNgdR5RN6F/arcgis/rest/services/Statistical__Areas_2022/FeatureServer/0`.
  No licence is stated on the item (treat as CBS terms, attribution).
  The layer tiles the whole country, including regional-council remainders and the non-locality Negev codes 9971/9973/9974.
- **CBS_BYCODE2025**: `data/raw/isr/bycode2025.xlsx` (already in the repo's raw data).
- Also downloaded (raw only): the CBS Judea and Samaria area polygon (ArcGIS item 681b9d60…), the CBS localities evacuated in 2023 (item ee2293c1…),
  and *Population by population group, religion, age and sex: 2022 census*.

Not obtained: a CBS table of **counts** by religion per SA. CBS publishes only the main religion and its % per SA.
Full religion % exists only for the 18 localities with more than 100k people. The CBS website itself blocks scripts, but its doclib
and LochutTlushim xlsx paths work. gis.cbs.gov.il began returning a WAF block after a handful of queries, so the
ArcGIS Online mirror of the same layer was used instead. The Jerusalem Institute yearbook site is unreachable from this
environment. Its data is not needed for Jerusalem, because the census SA data covers every Jerusalem SA.

## Method for the religion estimates (in `isr_units.py`)
For each locality:
1. **Targets T** (Jews, Muslims, Christians, Druze, other). For localities with 100k+ people, use the census locality religion %.
   Otherwise, use the bycode2025 Arab share × census population. Arabs are split Muslim/Christian/Druze by the main religions of the
   locality's Arab-majority units. "Jews and others" is split into Jews and other using the Jewish shares of the Jewish-majority units
   (clipped to 80–99.5%), or 93.7/6.3 when there are none.
2. **Seed**: each unit's main religion gets `main_religion_pct` of its population. The remainder is spread over the other
   religions in proportion to T. Jewish-majority units weight Arab religions ×0.1, and Arab-majority units weight Jews/other ×0.3,
   so that the minorities concentrate in the mixed SAs.
3. **IPF** (50 iterations) to the unit totals and T.
4. Arab Christians = locality Arabs − Muslims − Druze, clipped to [0, Christians]. They are allocated to units mostly by
   Christian count in non-Jewish-majority units. The remaining Christians are non-Arab (FSU), and are `christians_other`.

Checks against the national census 2022 figures (J 72.7 / M 17.8 / C 1.9 / D 1.5 / O 6.1% of 9.60M):
our sums are J 7.05M, M 1.74M (including the 69.8k dispersion), Druze 0.16M, other 0.58M. Christians are **0.11M against 0.18M**.
Christians are under-estimated in Muslim-majority mixed Arab towns where no SA has a Christian majority (Lod, Ramla, Acre,
Shefa-Amr, I'billin, Kafr Kanna and others), and Nof HaGalil gets all of its Arabs as Christians.
For the map this matters little if Muslim and Christian Arabs map to the same group (`mena.palestinian`).
**The Arab / Jewish / Druze split, which is what the map shows, is well determined at SA level.**
Mixed cities come out as: Jerusalem 194 units, Haifa 86, Tel Aviv-Yafo 162 (Jaffa SAs Muslim-majority), Lod 25, Ramla 26,
Acre 17, Nof HaGalil 15, Ma'alot-Tarshiha 6.

## How to use (recommended build method)
1. **Units**: replace the Voronoi cells with `isr_census2022_units.geojson` (join on `unit_id`). Use only rows with
   `grid_iso3 == 'ISR'` for the ISR grid. East Jerusalem units (`area_type == east_jerusalem`, 519k in 2022 / 550k in 2025)
   and J&S settlements are in the **PSE grid**, so the PSE adapter must take them from this file
   (see `sources/PSE/neighbourhoods/README.md`).
2. **Cells to units**: rasterise the polygons onto the grid (`pipeline.cells.rasterize_labels`).
   - Non-residential SAs and regional-council remainders that have no census unit
     (`derived/isr_noncensus_polygons_worldpop.geojson`, about 146k WorldPop people in the ISR grid) should take the group mix of
     the same locality. Where there is no locality (Negev codes 9971/9973/9974, `Bene Shim'on`, etc.), use the Negev Bedouin
     dispersion mix (100% Arab Muslim, Bedouin).
   - Stub polygons (`polygon_is_stub`) and polygon-less rows: assign the population to the grid cells within ~1 km of (`lon`,`lat`),
     weighted by WorldPop.
3. **Counts**: use `population_2025_est` × the unit's group shares (jews, muslims + christians_arab → Palestinian/Arab,
   druze → `mena.druze`, other_religion + christians_other → "others", the FSU non-Jews). Split Jews with `jo_origin_*_pct`
   if wanted: europe+america → Ashkenazi-leaning, asia+africa → Mizrahi/Sephardi, israel → the existing national split.
   Rescale to the grid per locality, or per natural region as now, but keep the unit **shares** fixed. That way a mixed city
   stays split by SA even when WorldPop puts too few people in it.
4. **Grid gap**: CBS 2025 population inside ISR-grid units is 9.04M, against 8.53M in the ISR WorldPop grid. The census polygons
   in the ISR grid hold 8.38M WorldPop people. If the map keeps WorldPop totals, rescale per locality. If it keeps CBS totals, scale the
   cells up. Either way the group mix is right.
5. **Negev dispersion**: about 80k (2025, from 69.8k in 2022) Arab Muslim Bedouin, with no locations. Spread them over the WorldPop cells inside the
   Negev non-locality polygons (only ~21k WorldPop people there, so the grid under-represents them). Better is any building-footprint
   layer, or the recognised-town fringes. Do not invent village points.
6. Drop the `DRUZE` hand list in `adapter.py`: SA main religion D gives the Druze directly, including the Golan villages and the
   Druze SAs of mixed towns such as Abu Snan, Maghar and Shefa-Amr.
