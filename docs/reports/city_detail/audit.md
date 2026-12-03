# City detail audit: population by origin inside cities (Europe)

Date: 3 December 2026. Auditor: Claude. Owner's request: "figure out distributions within cities, especially cities in Europe."

**Scope and rules.** This audit covers the countries whose source units make a city one well-mixed blob (ESP, ITA, NOR, DNK, FIN, CZE, HUN, ROU, BGR, POL, GRC), the medium ones (NLD; DEU, BEL, AUT, CHE, PRT on a 1 km grid), and HRV, SRB, SVK, LTU, LVA, EST, LUX and MLT. No code, `groups.yaml`, crosswalk, overlay or source file was edited and no build was run. A build was running at the time. Data went only into `data/raw/<iso3>/city/` (never committed). Scratch scripts are in the session scratchpad. The only one worth keeping is the dissimilarity check in section 1.3, and its logic is described there.

**Reachability from the build machine.** Some hosts did not answer this machine: www.ine.es and geoportal (TLS timeout; servicios.ine.es works), www.ine.pt, insse.ro, monitoringdesquartiers.brussels, stadincijfers.antwerpen.be and statistikbanken.oslo.kommune.no's front end (its API works). Other hosts answered HTTP 403 to automated clients: opendata-ajuntament.barcelona.cat, dati.comune.milano.it, daten.berlin.de, stat.gov.rs, osp.stat.gov.lt, nso.gov.mt and sofia.bg. statbel.fgov.be serves a captcha page instead of its files. These sources are described from their documentation, and each one says so.

---

## 1. Summary

### 1.1 Summary table

Value = people living in big, mixed cities that are now one unit (or a 1 km cell), × how much origin detail and placement the fine source adds. Effort: S ≤ 1 day, M 2–4 days, L ≥ 1 week. "In hand" = already in `data/raw/`; "downloaded" = fetched for this audit into `data/raw/<iso3>/city/`.

| Rank | Country | Now | Finest open source found | Fine unit (count, typical pop) | Origin detail | Year | Data | Approach | Effort | Value |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ESP | municipio (Madrid, Barcelona one unit each) | INE Censo de Población (annual), "Población por sexo y país de nacionalidad (principales países)" and "… país de nacimiento (principales países)", by sección censal | sección censal (36,685; median 1,317) | 20 nationalities/birth countries + continental remainders + Spanish | 1 Jan 2026 | downloaded, all 52 provinces (Madrid, Barcelona, Valencia in chunks) | A: replace (two-level, like NLD) | M | **very high** |
| 2 | ITA | comune | ISTAT Censimento permanente, dati per sezioni di censimento 2023 | sezione (~0.6–0.75 M; Milan 5,899 populated, ~230 each) | all Italy: Italian / foreign EU / foreign non-EU, naturalised Italians born abroad (EM4); 14 metro capitals: + top-10 citizenships per section | 31 Dec 2023 | downloaded (all regions + 14 capitals; boundaries for Lombardy and Lazio) | B: split comune counts | M | **very high** |
| 3 | DEU | 1 km grid | Zensus 2022 100 m grid (citizenship groups and 12 named countries) | 100 m cell (3.09 M populated) | same as now (DE, EU27, other Europe, rest of world + 12 countries) | 15 May 2022 | in hand | A: same table, finer grid | M | **high** |
| 4 | LVA | 43 municipalities (Riga one unit) | CSP IRE071 | Riga's 58 apkaimes + 2,200 towns, parishes and villages | Latvian / Russian / other | 2021 and 2026 | downloaded + boundaries | B: split municipal counts | S | **high** (Riga 36% Russian) |
| 5 | EST | 79 municipalities (Tallinn one unit) | Statistics Estonia RL21429, rows already in the raw file | Tallinn's 8 linnaosad (+ Kohtla-Järve districts) | all 15 ethnic categories | 2021 census | in hand; district boundaries downloaded | A-lite: swap Tallinn row for 8 rows | S | **high** (Tallinn 34% Russian) |
| 6 | NOR | kommune | SSB 13882 (Oslo bydel) + Oslo kommune BEF028 (delbydel) | 15 bydeler (~50k), 98 delbydeler (~7k) | bydel: 13 world regions; delbydel: 3 groups | 2026 | downloaded | B | S | high (Oslo ~35% immigrant background) |
| 7 | DNK | kommune | Statistics Denmark KMSTA001 | sogn (2,099 populated; Copenhagen 57, ~11.7k each) | Danish / Western, non-Western × immigrant, descendant | 2026 | downloaded (boundaries need a free Dataforsyningen token) | B | S | high |
| 8 | FIN | kunta | Helsinki Region Infoshare (Aluesarjat 004p, WFS layer vr_2025) | osa-alue (Helsinki 147, capital region 390) | Finnish, Swedish, other mother tongue | 2025 | downloaded + boundaries | B | S | medium-high (also places Finland-Swedes) |
| 9 | CHE | Eurostat 1 km grid, EU/non-EU birth + national mix | BFS STATPOP 2024 hectare data | 100 m cell (348k) | nationality: Swiss / EU-EFTA / other Europe / non-Europe; birthplace: CH / EU-EFTA / other Europe / non-Europe | 31 Dec 2024 | downloaded | A: replace grid | M | medium-high |
| 10 | AUT | Eurostat 1 km grid + national mix | Vienna Registerzählung 2021 by Zählbezirk | 249 Zählbezirke (~8k) | born in AT / EU-15+EFTA / EU since 2004 / ex-Yugoslavia non-EU / Turkey / other | 2021 | downloaded + boundaries | C: local mix for the 1 km cells | S | medium |
| 11 | GRC | Tier 4 model (no adapter) | Eurostat Census 2021 grid (1 km, birthplace) | 1 km cell (141k) | Greece / other EU / outside EU | 2021 | in hand (`data/raw/grc/`) | new grid adapter (copy AUT) | S–M | medium-high (whole country, Athens) |
| 12 | CZE | obec (Prague one unit) | ČSÚ SLDB 2021 národnost, rows for městské části / obvody already in the raw file | Prague 57 MČ (or 22 správní obvody); Brno 29, Ostrava 23, Plzeň 10 parts | 80 nationality (ethnicity) categories | 2021 | in hand (PRARES boundaries in hand; MČ boundaries from RÚIAN) | A-lite: swap city rows | S | medium |
| 13 | NLD | PC4 | CBS Kerncijfers wijken en buurten 2026 (86358NED) | buurt (14,311 populated; median 775; Amsterdam 491, median 1,790) | Dutch / Europe / outside Europe, × born in NL or abroad | 1 Jan 2026 | downloaded + PDOK boundaries | B | S | medium |
| 14 | HUN | county + Budapest (106 constituencies aggregated) | KSH Népszámlálás 2022 database | 3,155 settlements; Budapest's 23 districts | all nationalities (Roma, German, Slovak, Romanian …) | 2022 | not downloaded (app API, section 3.13) | A: replace | M | medium (cities); high for rural Roma |
| 15 | BEL | Eurostat 1 km grid + national mix | Statbel (sector population; origin by commune); IBSA quartiers | 19,800 sectors / 581 communes | origin groups by commune | 2021–2025 | blocked (captcha) | C | M | medium |
| 16 | PRT | Eurostat 1 km grid + national mix | INE Censos 2021 by freguesia (nationality) | 3,092 freguesias | nationality | 2021 | blocked (www.ine.pt timeout) | C | M | medium-low |
| 17 | LUX | national targets | STATEC census 2021 DF_B1625/1626 | 100 communes | Luxembourg / EU-27 / non-EU (citizenship and birth) | 2021 | downloaded | new adapter | S | low (small) |
| 18 | POL | powiat | GUS NSP 2021 TABL. 5 (same workbook) | 2,477 gminy (Warsaw still one) | national-ethnic identifications | 2021 | in hand | A: replace | S | low for cities; good for Silesians, Germans, Belarusians |
| 19 | LTU, SRB, HRV, MLT | national targets | census by municipality (LTU also eldership; SRB Belgrade's 17 city municipalities) | 60 / ~170 / 556 / 68 | ethnicity (citizenship for MLT) | 2021–22 | blocked or not downloaded | new adapters | M each | medium (country-level gain more than city-level) |
| 20 | ROU, BGR | UAT / municipality | nothing below Bucharest and Sofia found | – | – | – | – | none | – | low |
| — | SVK | municipality / city district | already uses Bratislava's and Košice's districts | – | – | – | – | none | – | done |
| — | all EU/EFTA | – | **Eurostat Census 2021 grid** (generic fallback) | 1 km | born in country / other EU / outside EU | 2021 | in hand (`data/raw/bel/Eurostat_Census-GRID_2021_V3.zip`) | B (generic) | S | medium, everywhere |

### 1.2 What the gain looks like

The dots inside a coarse unit are now drawn at random among its populated 100 m cells, which gives every group the same spatial distribution. That is an index of dissimilarity D = 0 inside the unit. Fine tables already in hand give the following D across the fine units of the city. This is the segregation the map cannot show today:

| City (fine units) | Group | City share | Share range across units (units ≥ 500 people) | D |
|---|---|---|---|---|
| Madrid (2,462 sections) | foreign nationals; Moroccan; Chinese; Colombian; Venezuelan | 18.8%; 0.6; 1.2; 2.0; 2.1% | | 0.27; 0.46; 0.47; 0.31; 0.32 |
| Barcelona (1,068 sections) | foreign nationals; Moroccan; other Asian (mainly Pakistani, Filipino) | 26.0%; 1.1; 4.2% | | 0.23; 0.41; 0.45 |
| Tallinn (8 linnaosad) | Russian | 34.2% | 10.5–57.5% (Nõmme … Lasnamäe) | 0.30 |
| Riga (58 apkaimes) | Russian | 36.0% | 10.2–55.9% | 0.19 |
| Copenhagen (57 sogne) | non-Western immigrants + descendants | 16.7% | 5.7–65.6% | 0.25 |
| Helsinki (127 osa-alueet) | foreign-language speakers | 19.9% | 3.7–48.2% | 0.29 |
| Helsinki (127 osa-alueet) | Swedish speakers | 5.4% | 1.1–19.8% | 0.29 |
| Vienna (249 Zählbezirke) | born in Turkey | 3.4% | 0.2–9.9% | 0.27 |
| Vienna (249 Zählbezirke) | born in ex-Yugoslavia (non-EU) | 8.3% | 1.0–17.2% | 0.21 |
| Milan (5,899 sections) | foreign citizens | 25% | 1–100% | 0.34 (0.06 across its 9 municipi) |
| Milan (sections) | Egyptian / Chinese / Filipino citizens | 3.1 / 2.4 / 2.6% | | 0.53 / 0.53 / 0.45 |
| Rome (14,674 sections) | foreign citizens; Bangladeshi citizens | 12.7%; 1.3% | 0.7–86% | 0.34; 0.63 (0.14 across 15 municipi) |
| Turin (4,006 sections) | Moroccan citizens | 1.7% | | 0.57 |
| Naples (4,198 sections) | Sri Lankan; Chinese citizens | 1.6; 0.5% | | 0.69; 0.79 |
| Berlin area (Zensus) | Turkish citizens | 2.3% | | 0.48 at 1 km (now) → 0.65 at 100 m |

Section-level D for small groups is biased upward by small-number noise (Italian sections average about 230 people), so treat 0.5–0.8 as "strongly clustered", not as an exact value. The municipio-level values show that sub-municipal administrative districts (Rome's or Milan's municipi) recover little. The gain is at section level.

### 1.3 Method of the dissimilarity check

D = ½ Σ_i |m_i/M − r_i/R| over the fine units i of one city, where m is the group and r everyone else. Inputs were the downloaded tables listed in each country section, read in a short script that reads small tables only. To reproduce: Tallinn uses `est/RL21429_total.json` codes Rahvus 3 / 1; Riga uses `lva/city/IRE071_2021_2026.json` (2021); Copenhagen uses `dnk/city/statbank_KMSTA001_2026.csv`; Helsinki uses `fin/city/hel_aluesarjat_vaestorakenne_vr_2025.geojson`, deduplicated by `kokotun`; Vienna uses `aut/city/wien_registerzaehlung2021_zbz.csv` (`DEM_GEBSTAAT_1..6`); the Italian cities use `ita/city/Comuni_2023.zip` (ST1, CIT_*, P1); Berlin uses the Zensus 2022 Länder grid in a 44 × 42 km box in EPSG:3035 around Berlin.

---

## 2. Implementation approach

### 2.1 Three ways to use a fine table

**A. Replace (the fine table becomes the counting unit).** Use this when the fine table covers the whole country and has enough categories, or when it is the same table at a finer level. Remainder categories ("Otros países de África") are split by a coarser table with full country detail. That is the two-level pattern NLD already uses (PC4 counts, municipality remainder split). Fits:

- ESP: Censo 2026 by section, with remainders split by the provincial or municipal "principales países" rows in the same files, or by the 2022 municipal Padrón tables.
- DEU: Zensus 100 m instead of 1 km.
- CHE: STATPOP hectares instead of the Eurostat grid.
- HUN: census settlements and Budapest districts.
- POL: gminy (TABL. 5) with the powiat remainder.
- EST and CZE ("A-lite"): the city's district rows are already in the same table. The adapter just stops dropping them and uses district polygons instead of the city polygon.

**B. Keep the counts, distribute within the coarse unit.** The country's existing counts (unit × source category) stay as they are. A fine table F[s, k] (fine unit s inside coarse unit u, fine category k) only sets the split of each source category over the fine units:

count[s, c] = C[u, c] × F[s, k(c)] / Σ_{s′ ⊂ u} F[s′, k(c)]

Here k(c) maps a source category c (e.g. "Senegal") to the fine table's category (e.g. "foreign non-EU" or "Otros países de África"). Unit and national totals are kept exactly, by construction. Fits ITA, NOR, DNK, FIN, NLD, LVA and LUX, and is the generic Eurostat-grid fallback for any country.

**C. Local origin mix for grid countries.** AUT, BEL, CHE (until A is done) and PRT place EU-born and non-EU-born at 1 km. They then split them into countries with one national table. A district- or commune-level origin table can replace the national split inside its district: in Vienna, the Zählbezirk shares of Turkey / ex-Yugoslavia / other instead of Austria's. This is B applied to the mix step, not the placement step.

### 2.2 Which fits which country

| Country | Approach | Coarse counts kept | Fine table categories → mapping |
|---|---|---|---|
| ESP | A (two-level) | none (2026 census replaces 2022 Padrón) | 20 named countries + 5 continental remainders; remainder split by province/municipio country detail |
| ITA | B | comune × single citizenship (RCS 2025) | foreign citizenship → EU27 / non-EU (ST16 / ST19); Italian → IT1–IT3; in 14 capitals, the 10 named citizenships first, then EU / non-EU for the rest |
| DEU | A | – | unchanged categories |
| LVA | B | municipality × all ethnicities (IRE031 2021) | Latvian → Latvian; Russian → Russian; all others → "other" |
| EST | A-lite | – | same 15 categories |
| NOR | B | kommune × landbakgrunn (09817) | origin country → SSB's 13 world regions (bydel) or 3 groups (delbydel) |
| DNK | B | kommune × herkomst × oprindelsesland (FOLK1C) | origin country → DST "western / non-western" (a published DST list) × immigrant/descendant |
| FIN | B | kunta × language / origin (11rm, 11rv) | Finnish → fi; Swedish → sv; all foreign → "other language" |
| NLD | B | PC4 × 13 herkomst categories | herkomstland → Europe / outside Europe (× born in NL or abroad) |
| CHE | A | – | nationality groups + national/cantonal country split |
| AUT | C | 1 km EU/non-EU born | Vienna Zählbezirk 6 birth groups as the local mix |
| GRC | new grid adapter (like AUT) | – | NAT / EU_OTH / OTH + Eurostat national country split |
| CZE | A-lite | – | same 80 categories |
| HUN, POL | A | – | same categories |
| any EU country | B (fallback) | any | origin country → born in country / other EU / outside EU |

### 2.3 Code needed

**1. `pipeline/finesplit.py` (new, about 150 lines), generic B.**

```python
def disaggregate(coarse: pd.DataFrame,       # unit_id, src_code, count  (before the crosswalk)
                 fine: pd.DataFrame,         # fine_id, fcat, count      (long format)
                 parent: pd.Series,          # fine_id -> unit_id
                 cat_of: Callable[[str], str],  # src_code -> fcat
                 total_cat: str = "_T") -> pd.DataFrame:  # fine_id, src_code, count
    """Split each (unit, source category) over the unit's fine units in proportion to the fine
    table's matching category. When the fine table has 0 of that category in the unit, fall back
    to the fine units' total population (total_cat). Units without fine data pass through
    (fine_id = unit_id). Invariant: grouped by (parent, src_code), the output equals the input."""
```

- Run it in the adapter before the crosswalk is applied, so the split uses source categories ("Marruecos"), not leaves. The crosswalk then expands each fine row as it does now.
- `units` becomes the fine polygons (plus untouched coarse units), with `rescale_group = parent unit_id`. The D-014 path in `build.rescale` then matches the grid per coarse unit and keeps the fine split. No pipeline change is needed.
- Fine polygons that do not nest exactly: assign the parent by representative point and clip to the parent polygon (`gpd.overlay(..., how="intersection")`), so no population leaks across the coarse boundary.

**2. `taxonomy/country_groups.csv` (new) + `origin_group(iso3, scheme)` helper.** Columns: iso3, eu27_2020, europe, continent, un_region, dst_western, ssb_world_region, statpop_group. It maps every adapter's source country to the fine table's grouping. Most adapters already know the ISO3 of each source code: it is the `origin_mix(<ISO3>)` note in `crosswalk.csv`.

**3. Grid fine tables (Zensus 100 m, STATPOP hectares).** Do not build 3 M polygons. Use the `labels` path of `AdapterResult`: transform each WorldPop cell centre to EPSG:3035 (or LV95 for CHE), floor to 100 m, and look up the grid cell id. Return `labels` (cell → fine label) and `label_units`, with the 1 km cell as `rescale_group`. Memory: 3.1 M grid rows × 13 columns of int32 is about 0.2 GB. The WorldPop cell arrays dominate, as now.

**4. Per-country adapter changes.**

- ESP: new reader for the INE JSON (section 3.1). Section code = the last 10 digits of the "sección" label; municipio from its first 5. Boundaries: INE seccionado 2026.
- ITA: read the regional xlsx (`SEZ21_ID`, `PROCOM`, P1, ST16, ST19, EM3/EM4, CIT_*). Section polygons from the ISTAT basi territoriali 2021 (`R<nn>_21.zip`, about 1 GB for all 20 regions; downloaded only Lombardy and Lazio, for disk reasons).
- EST and CZE: keep the rows the adapters now drop.
- LVA, NOR, DNK, FIN, NLD: call `disaggregate` with the downloaded tables.

**5. Checks.**

- Unit invariant (no change in coarse totals).
- `dots validate` as now.
- A small report per country: D index for the largest groups in the largest city, before and after, as in section 1.2.
- Each `source.yaml` gets `fine_level:` and `fine_source:`, plus the files' SHA-256 values.

### 2.4 Caveats

- **Different bases.** For example, ITA sections count citizens, and EM4 also gives naturalised Italians born abroad. ESP has both nationality and birth-country tables. Since B uses only shares within a unit, a base mismatch moves people only inside the unit, never between units.
- **Different years.** For example, ITA sections are from 2023 and comuni from 2025, and NLD buurten are from 2026 while PC4 is from 2025. B renormalises inside each unit, so year drift only blurs, never inflates.
- **Small-number noise.** The Zensus cell-key perturbation and STATPOP's rounding of 1–3 up to 3 are sources of noise. The shares inside each 1 km / 10 km rescale group absorb it. Do not use cells under ~20 people as their own composition; use their 1 km cell's composition, as DEU does now at 10 km.
- **Coarse fine-table categories.** "foreign non-EU" spreads Moroccans and Chinese alike within a city. Where the fine table is coarse (ITA outside the 14 capitals, NLD, FIN, LVA), B still places the minority, but not each origin separately.

---

## 3. Country sections

### 3.1 Spain (ESP), rank 1

- **Now:** Padrón 2022, municipio (8,131), 28 nationalities, citizenship.
- **Source:** INE, *Censo de Población* (annual census, operation CENSOP id 463), tables "Población por sexo y país de nacionalidad (principales países)" and "Población por sexo y país de nacimiento (principales países)". There is one table per province (ids 65040, 66374–66475) plus two national tables (65036 nationality, 65035 birth). API: `https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/<id>?nult=1`. The list is in `data/raw/esp/city/censo2026/tables.txt`.
- **Unit:** province → municipio → sección censal. 36,685 sections, 49.61 M people, median 1,317 per section. Madrid has 2,462 sections, Barcelona 1,068. Foreign nationals are 14.7%, foreign-born 20.3%.
- **Detail:** Española; Francia, Reino Unido, Rumanía, Ucrania, other Europe; Marruecos, other Africa; Cuba, República Dominicana, Argentina, Bolivia, Colombia, Ecuador, Perú, Venezuela, other America; China, other Asia; Oceania; stateless. The same list exists by birth country ("España" … ).
- **Year, licence:** 1 January 2026 (updated 24 Nov 2026; series from 2021). INE licence: reuse with attribution "Fuente: INE".
- **Format, download:** JSON, saved gzipped as `data/raw/esp/city/censo2026/{nac,nacim}_<id>.json.gz`. 98 of the 106 tables came in whole. Madrid (66429 nac, 66428 nacim), Barcelona (66387, 66386), Valencia (66463, 66462) and the two national tables exceed the API's volume limit ("restricciones de volumen"). The API accepts geography filters, though: `tv=847:<section id>` repeated 200 times, plus `tv=18:451` (both sexes). A scratchpad script fetched these in 200-unit chunks into `…/censo2026/<table>/chunk_NNN.json.gz`. All six finished (Barcelona 22, Madrid 25, Valencia 13 chunks each, for nationality and birth). Every province is now in hand. The two national tables were not fetched; they are not needed.
- **Boundaries:** INE *Cartografía digitalizada de secciones censales* (yearly shapefile; also OGC API Features "Secciones_2026"): https://www.ine.es/dyngs/DAB/index.htm?cid=1389. **Not downloadable from this machine** (www.ine.es times out). Partial alternatives: Idescat/ICGC sections for Catalonia, and datos.madrid.es sections for Madrid.
- **City extras:** Madrid open data (datos.madrid.es dataset 200076 "Padrón municipal", by sección × Spanish/foreign × age; full-country detail only by barrio in the PDF bulletins) and Barcelona open data (nationality by sección). The national INE section table makes both unnecessary. Barcelona's portal refuses automated clients (403).
- **Approach:** A, two-level. Counts from sections (20 categories). Each section's "otros países de X" is split by its municipio's remainder (municipal rows in the same tables for named countries; the 2022 Padrón 28-country table or Eurostat for the rest). That moves ESP to 2026 as well. Owner decision: nationality or birth country. Birth country counts naturalised Latin Americans and Moroccans (the biggest known gap in `sources/ESP/source.yaml` known_problems). It also counts Spanish descendants born in Venezuela, Argentina or Cuba, which needs `diaspora_overrides` rows like ITA's oriundi.
- **Effort:** M (reader, section boundaries, remainder split). **Value:** very high. Every Spanish city goes from one blob to ~1,200-person sections with 20 origins: Madrid 3.4 M, Barcelona 1.7 M, Valencia 0.8 M, Seville, Zaragoza, Málaga, Murcia, Palma, Bilbao, plus the Mediterranean coast and Almería's greenhouse belt.

### 3.2 Italy (ITA), rank 2

- **Now:** RCS 2025, comune (7,896), single citizenship.
- **Source:** ISTAT, *Censimento permanente della popolazione, dati per sezioni di censimento 2023*. https://www.istat.it/notizia/dati-per-sezioni-di-censimento. Files: `https://esploradati.istat.it/databrowser/DWL/PERMPOP/SUBCOM/Dati_regionali_2023.zip` (all sections, by region) and `…/Comuni_2023.zip` (14 metropolitan capitals: Bari, Bologna, Cagliari, Catania, Florence, Genoa, Messina, Milan, Naples, Palermo, Reggio Calabria, Rome, Turin, Venice). The 2021 edition is at the same paths with `_2021`.
- **Unit:** sezione di censimento 2021 (`SEZ21_ID`). Lombardy alone has 99,886 sections, many empty; populated sections in Milan average ~230 people. Each section also carries `COM_ASC1..3` (municipi, quartieri).
- **Detail:**
  - every section: P1 total; IT1–IT12 Italians by age and sex; ST1 foreign total, ST16 foreign EU, ST19 foreign non-EU; EM1–EM6 (Italian from birth / by acquisition × born in Italy or abroad; foreigners born in Italy or abroad).
  - 14 capitals: CIT_1..CIT_10, the city's ten largest citizenships (Milan: EGY, PHL, CHN, PER, LKA, ROU, BGD, UKR, MAR, ECU; Rome: ROU, PHL, BGD, CHN, UKR, PER, IND, EGY, LKA, POL; Naples: LKA, UKR, CHN, PAK, BGD, ROU, PHL, NGA, SEN, DOM; Turin: ROU, MAR, PER, CHN, NGA, EGY, ALB, PHL, BGD, IRN).
- **Year, licence:** 31 Dec 2023 (released June 2026). CC BY 4.0 (ISTAT).
- **Format, download:** xlsx with a "Tracciato" sheet. Downloaded: `data/raw/ita/city/Dati_regionali_2023.zip` (261 MB) and `Comuni_2023.zip` (34 MB).
- **Boundaries:** ISTAT basi territoriali 2021, `https://www.istat.it/storage/cartografia/basi_territoriali/2021/R<nn>_21.zip` (shapefile WGS84 UTM32N, plus ASC tables). Downloaded `data/raw/ita/city/basi2021/R03_21.zip` (Lombardy, 62 MB) and `R12_21.zip` (Lazio, 50 MB). The other 18 regions total about 0.9 GB and were left out because the disk is 92% full.
- **Approach:** B. Keep comune × full citizenship.
  - In the 14 capitals, split each of the ten named citizenships by its CIT column. Split the other foreigners by ST16 (EU) or ST19 (non-EU) minus the named ones. Split Italians by IT1+IT2+IT3.
  - Elsewhere, use EU / non-EU / Italian.
  - Optional: EM4 (Italians by acquisition, born abroad) could carry an overlay for naturalised Italians (~1.6 M, now in the Italian residual).
- **Effort:** M (boundaries for 20 regions, about 700k polygons; rasterisation by region; rescale_group = comune). **Value:** very high. Rome 2.75 M and Milan 1.37 M have strong clustering (D 0.45–0.8 for named groups). Turin, Genoa, Bologna and Florence have 15–25% foreign citizens.

### 3.3 Germany (DEU), rank 3

- **Now:** Zensus 2022, 1 km cells (210,556), citizenship groups + 12 countries. The 1 km choice came from the note "The 100 m grid was not used: most foreign counts are zeroed at 100 m" (`sources/DEU/NOTES.md`).
- **Check of that note:** the 100 m files are already in `data/raw/deu/`. Sums over all cells, 100 m vs 1 km:

| Category | 100 m | 1 km | Kept at 100 m |
|---|---|---|---|
| foreign total (Ausland_Sonstige) | 10,885,129 | 10,912,020 | 99.75% |
| EU27 | 4,290,433 | 4,305,482 | 99.65% |
| Turkey | 1,294,277 | 1,298,674 | 99.66% |
| Poland | 715,741 | 722,309 | 99.09% |
| Netherlands | 130,736 | 133,104 | 98.22% |
| Austria | 163,426 | 166,934 | 97.90% |

  Zeroing ("–") hits single cells with 1–2 people, but almost all people are kept. The note is wrong in effect. The 100 m grid is usable, with small-cell noise (cell-key perturbation).
- **Source:** Destatis Zensus 2022 Gitterdaten: `Zensus2022_Staatsangehoerigkeit_Gruppen_100m-Gitter.csv` (3,088,037 cells) and `Zensus2022_Staatsangehoerigkeit_nach_Laendern_100m-Gitter.csv` (3,076,418 cells), and `Zensus2022_Geburtsland_Gruppen_100m-Gitter.csv`. Licence dl-de/by-2-0. In hand (`data/raw/deu/*.zip`).
- **Unit:** INSPIRE 100 m cell, ~27 people on average; city cells 100–1,000.
- **Detail:** as now.
- **City extras (not needed for placement):** they add migration background, that is, German citizens of foreign origin, who are invisible in the Zensus citizenship grid.
  - Berlin: Einwohnerregister, "Einwohnerinnen und Einwohner mit Migrationshintergrund nach LOR-Planungsräumen und ausgewählten Herkunftsgebieten" (542 Planungsräume, half-yearly; Amt für Statistik Berlin-Brandenburg, SB A I 16; CSV on daten.berlin.de, which refused this client).
  - Hamburg Stadtteile, Munich Stadtbezirksteile, Cologne Stadtteile and Frankfurt Stadtteile publish similar tables (not checked one by one). This would be an overlay project of its own, beyond this audit.
- **Approach:** A. Same adapter, 100 m cells via the `labels` path (section 2.3, item 3), `rescale_group` = 1 km cell. Cells under ~20 people take their 1 km composition, as cells under 50 take their 10 km composition now.
- **Effort:** M (labels path, memory test on 3 M rows). **Value:** high. Berlin 3.8 M, Hamburg 1.9 M, Munich 1.5 M, Cologne 1.1 M and Frankfurt 0.8 M go from 1 km to 100 m. Turkish D in Berlin goes from 0.48 to 0.65.

### 3.4 Latvia (LVA), rank 4

- **Now:** census 2021 IRE031, 43 municipalities. Riga (605k) is one unit.
- **Source:** CSP, IRE071 "Population by ethnicity in regions, cities, municipalities, towns, neighbourhoods and densely populated areas at the beginning of year" (experimental statistics). https://data.stat.gov.lv/pxweb/en/OSP_PUB/START__POP__IR__IRE/IRE071/, API `https://data.stat.gov.lv/api/v1/en/OSP_PUB/START/POP/IR/IRE/IRE071`.
- **Unit:** 2,280 areas: Riga's 58 neighbourhoods (apkaimes, ~10k each), towns, rural territories (pagasti) and villages (ciemi), nested in municipalities.
- **Detail:** Latvian / Russian / other (including not stated). CSP publishes groups under 10,000 people only nationally, for State cities, and for Riga neighbourhoods where the group is ≥ 500.
- **Year, licence:** 2012–2026 (2021 and 2026 downloaded). CSP open data, CC BY 4.0.
- **Download:** `data/raw/lva/city/IRE071_2021_2026.json` (json-stat2) and `IRE071_meta.json`.
- **Boundaries:** Riga apkaimes from data.gov.lv "Rīgas apkaimes" (`data/raw/lva/city/riga_apkaimes.gpkg`, 58 polygons). Territorial units (pagasti and towns) from data.gov.lv "Ģeneralizētas teritoriālo vienību robežas" 2026 (`territorial_units_lv_1.2m_2026.zip`). Villages (ciemi) have no polygons there; leave them inside their pagasts.
- **Approach:** B. The municipal counts (all ethnicities) are split by Latvian / Russian / other shares of neighbourhoods and towns. Belarusians, Ukrainians and Poles follow "other" (or "Russian", if the owner prefers, since they are mostly Russian-speaking; leave as "other").
- **Effort:** S. **Value:** high per person: Riga 36% Russian, D 0.19, neighbourhoods 10–56%; also Daugavpils, Jūrmala, and Latgale's towns vs parishes.

### 3.5 Estonia (EST), rank 5

- **Now:** RL21429, 79 municipalities. Tallinn (437k) is one unit.
- **Source:** the same RL21429 already in `data/raw/est/RL21429_total.json`. Its `Elukoht` dimension has 245 values. These include Tallinn's 8 city districts (`....Haabersti city district` … `....Põhja-Tallinn city district`), the Kohtla-Järve districts, and cities inside rural municipalities. The adapter drops them.
- **Detail:** all 15 ethnic categories; licence and year as now (2021 census).
- **Boundaries:** Maa- ja Ruumiamet EHAK settlement units, `https://geoportaal.maaamet.ee/docs/haldus_asustus/asustusyksus_shp.zip`. Downloaded to `data/raw/est/city/asustusyksus_shp.zip` (4,714 units). Tallinn's districts are its `… linnaosa` rows (AKOOD 0176, 0298, 0339, 0387, 0482, 0524, 0596, 0614), and Kohtla-Järve's are listed too.
- **Approach:** A-lite. Replace the Tallinn row and polygon by the 8 districts. The cities inside rural municipalities (Kehra, etc.) can follow later.
- **Effort:** S (an hour). **Value:** high: Russians are 10.5% in Nõmme and 57.5% in Lasnamäe; D 0.30.

### 3.6 Norway (NOR), rank 6

- **Now:** SSB 09817, kommune (357), 250 landbakgrunn countries. 09817 has no bydeler.
- **Sources:**
  - SSB table 13882, "Innvandrere og norskfødte med innvandrerforeldre … etter landbakgrunn (verdensinndeling). Bydeler i Oslo". 15 bydeler + Sentrum, Marka and "unknown". 13 world-region groups (Nordic, EU/EFTA to 2004, new EU after 2004, USA/Canada, Australia/NZ, Europe outside EU, Africa, Asia, Latin America, Oceania, …) × immigrants / Norwegian-born to immigrant parents. Years 2012–2026, NLOD. Downloaded: `data/raw/nor/city/ssb13882_2026.csv` + metadata.
  - Oslo kommune statistikkbank BEF028, "Innvandrere og norskfødte med innvandrerforeldre etter landbakgrunn (D)". 98 delbydeler (~7k people). 3 groups: Western Europe/USA/Canada/Australia/NZ; EU countries in Eastern Europe; Asia/Africa/Latin America/Eastern Europe outside the EU. Years 2000–2026. API `https://statistikkbanken.oslo.kommune.no/statbank/api/v1/no/db1/Befolkning/Innvandrere/OK-BEF028.px`. Downloaded `oslo_BEF028_2026.csv` (latin-1) + metadata. BEF026 has 55 countries but only for Oslo as a whole.
- **Boundaries:**
  - Delbydeler (with grunnkrets nesting): SSB/Kartverket "Statistiske enheter grunnkretser" on Geonorge (https://kartkatalog.geonorge.no, open, NLOD). Delområde codes are in the grunnkrets attributes. Not downloaded.
  - Bydeler: Oslo kommune's open map data.
- **Approach:** B in two steps. Kommune counts → bydel by world region, then → delbydel by the 3-group shares, nested inside the bydel. For Bergen, Trondheim and Stavanger, nothing finer than kommune was found in Statbank. The Eurostat 1 km grid (NO birthplace, coverage 99.8%) can serve as the B fallback there.
- **Effort:** S. **Value:** high: Oslo 0.72 M, ~35% immigrants and descendants, strong east/west split (Grorud valley, Søndre Nordstrand).

### 3.7 Denmark (DNK), rank 7

- **Now:** FOLK1C, kommune (98) × herkomst × oprindelsesland.
- **Source:** Statistics Denmark KMSTA001, "Befolkningen 1. januar" by sogn × herkomst × folkekirkemedlemskab.
  - 2,299 sogne listed, 2,099 with residents. Copenhagen Kommune has 57 parishes, ~11.7k people on average.
  - Herkomst: Danish origin; immigrants from Western / non-Western countries; descendants from Western / non-Western countries.
  - 2008–2026. Licence: DST, free reuse with attribution.
  - Downloaded: `data/raw/dnk/city/statbank_KMSTA001_2026.csv` (BULK API) + `…_tableinfo.json`.
- **Not used:** Copenhagen's own statbank (kk.statistikbank.dk) has bydel/distrikt × oprindelsesland. It redirected and was not explored; check it if parish-level groups prove too coarse.
- **Boundaries:** DAGI "Sogneinddeling" via Dataforsyningen (https://api.dataforsyningen.dk/sogne?format=geojson). Free, but it needs a free account token (HTTP 401 without one), so not downloaded.
- **Approach:** B. Each kommune's origin countries are split into sogne by the DST Western / non-Western class × immigrant/descendant. DST's list of "vestlige lande" is the EU, Andorra, Australia, Canada, Iceland, Liechtenstein, Monaco, New Zealand, Norway, San Marino, Switzerland, UK, USA and Vatican. This needs the `dst_western` column of `country_groups.csv`.
- **Effort:** S (+ token). **Value:** high: Copenhagen non-Western share 5.7–65.6% by parish, D 0.25; also Aarhus (Gellerup), Odense (Vollsmose).

### 3.8 Finland (FIN), rank 8

- **Now:** StatFin 11rm/11rv, kunta (292).
- **Sources:**
  - Helsinki Region Infoshare, *Helsingin seudun aluesarjat*. Table 004p "Pääkaupunkiseudun väestö osa-alueittain äidinkielen ja iän mukaan" (Helsinki, Espoo, Vantaa, Kauniainen; 396 areas: suurpiiri, peruspiiri, osa-alue; Finnish+Sámi / Swedish / other mother tongue; 1998–2025), PxWeb `https://stat.hel.fi/api/v1/fi/Aluesarjat/vrm/vaerak/alu_vaerak_004p.px`.
  - The same data with polygons for Helsinki's 147 osa-alueet: WFS layer `avoindata:Aluesarjat_vaestorakenne_vr_2025` on https://kartta.hel.fi/ws/geoserver/avoindata/wfs (fields `vr_vakiy`, `vr_kiel_su_sa`, `vr_kiel_ru` (Swedish), `vr_kiel_vier` (other)). It lists each area twice, so deduplicate by `kokotun`.
  - Licence CC BY 4.0. Downloaded: `data/raw/fin/city/hel_004p_2025.csv`, `hel_004p_metadata.json`, `hel_aluesarjat_vaestorakenne_vr_2025.geojson`.
  - Table 004y has nationality only by municipality.
  - Statistics Finland's Paavo postal areas (`pxdata.stat.fi/…/Postinumeroalueittainen_avoin_tieto`) have **no** language or origin variables (checked 2026 tables 12ey–12f8).
- **Approach:** B. Swedish-speakers and foreign-language speakers within Helsinki (and, with 004p, Espoo, Vantaa and Kauniainen) are split by the language shares. Origin countries follow "other language". For the rest of Finland, use the Eurostat grid fallback.
- **Effort:** S. **Value:** medium-high: Helsinki 0.69 M; foreign-language speakers 3.7–48% by area (D 0.29); Finland-Swedes 1–20% (D 0.29).

### 3.9 Switzerland (CHE), rank 9

- **Now:** Eurostat census grid 1 km, born in CH / other EU / outside EU, national mix.
- **Source:** BFS, *Statistik der Bevölkerung und Haushalte (STATPOP), Geodaten 2024* (ag-b-00.03-vz2024statpop), asset 36171301: https://dam-api.bfs.admin.ch/hub/api/dam/assets/36171301/master.
- **Unit:** hectare (100 m) cell, 347,736 rows; also a Gemeinde file and a file of persons without coordinates.
- **Detail:**
  - BB11 Swiss, BB12 foreign, BB13 EU/EFTA, BB14 other European, BB15 non-European, BB16 unknown.
  - Birthplace BB21–BB30 (Switzerland / EU-EFTA / other Europe / outside Europe).
  - Values 1–3 are published as 3, so the sum is 9.12 M against the true 9.0 M.
- **Year, licence:** 31 Dec 2024; BFS open data (OGD, free reuse with source).
- **Download:** `data/raw/che/city/statpop2024.zip` (13 MB; CSV + variable list).
- **City extras:** Zürich Statistik publishes residents by Stadtquartier × nationality (open data, data.stadt-zuerich.ch, not checked). It could serve as a C mix for Zürich's 34 quartiers.
- **Approach:** A. Hectares replace the 1 km grid, through the `labels` path (LV95 → floor 100 m). Each nationality group is split by the national (later cantonal) STATPOP country table. Owner choice: nationality (now: birthplace).
- **Effort:** M. **Value:** medium-high: Zürich, Geneva, Basel and Lausanne at 100 m with a 3-way foreign split; 27% of residents are foreign.

### 3.10 Austria (AUT), rank 10

- **Now:** Eurostat census grid 1 km, EU/non-EU born, national split.
- **Source:** Stadt Wien, "Registerzählung (5) – Bevölkerung – Zählbezirke Wien" (`https://www.wien.gv.at/gogv/l9ogdvie4052021`).
  - Unit: 249 Zählbezirke (~8k people).
  - `DEM_GEBSTAAT_1..6`: born in Austria 1,206,653; EU-14/EFTA 88,523; EU since 2004 178,402; ex-Yugoslavia outside the EU 159,226; Turkey 65,178; other 228,978.
  - Census day 31 Oct 2021. CC BY 4.0 (Stadt Wien).
  - Also downloaded: annual "Bevölkerung nach Nationalität / Geburtsland seit 2008 – Zählbezirke" (only AUT / foreign; to 2026).
  - Files: `data/raw/aut/city/wien_registerzaehlung2021_zbz.csv`, `wien_zbz_nationalitaet_2008f.csv`, `wien_zbz_geburtsland_2008f.csv`.
- **Boundaries:** `wien_zaehlbezirke_4326.geojson` (250 polygons, WFS `ogdwien:ZAEHLBEZIRKOGD`). Downloaded.
- **Other cities:** Graz publishes "Bevölkerung nach Bezirk und Staatsangehörigkeit" (17 Bezirke, `https://data.graz.gv.at/graz/wp-content/uploads/2025/02/05_bev_bez_STB_Land.csv`, not downloaded). Statistik Austria's 100 m/250 m grids with origin are not open.
- **Approach:** C. For the 1 km cells in Vienna, the non-EU-born split uses the Zählbezirk shares of ex-Yugoslavia / Turkey / other (EU-born: EU-14 / new EU) instead of Austria's national table. Countries inside each group still come from the national table.
- **Effort:** S. **Value:** medium: Vienna 2.0 M; Turkish-born D 0.27, ex-Yugoslav-born D 0.21 across Zählbezirke. Placement is already at 1 km; the gain is which origin goes where.

### 3.11 Greece (GRC), rank 11

- **Now:** no census adapter (Tier 4 model).
- **Source:** Eurostat Census 2021 grid V3 (Greek cells from ELSTAT), born in Greece 9,326,583 / other EU 235,333 / outside EU 920,299; 140,950 cells; coverage 100%. Already in `data/raw/grc/census_grid_2021_EL_birthplace.csv`, and `eurostat_migr_pop3ctb_EL_2021.json` / `migr_pop1ctz` for the national split.
- **Not found:** ELSTAT municipal tables by citizenship. ELSTAT's census booklets give citizenship by region only. Municipal citizenship tables may exist in its census database, but none was confirmed.
- **Approach:** new adapter, a copy of `sources/AUT/adapter.py` with `CC="EL"` and majority leaf Greek. Albanians, Georgians, Bulgarians, Pakistanis and others come from the national split. Pomaks, Turks and Roma in Thrace stay with the Tier 4 model / overlays (the grid has no ethnicity).
- **Effort:** S–M. **Value:** medium-high: Athens (Attica 3.8 M, 11% foreign-born) and Thessaloniki get real immigrant placement instead of the model.

### 3.12 Czechia (CZE), rank 12

- **Now:** SLDB 2021 národnost, obec (6,254). Prague is one unit (1.3 M).
- **Source:** the same file, `data/raw/cze/sldb2021_narodnost.csv` (`uzemi_cis`): 43 = obec (used), **44 = městské obvody a části (142 units: Praha 1–57 and the parts of Brno, Ostrava, Plzeň, Pardubice, Ústí, Opava, Liberec)**, 72 = Prague's 22 správní obvody, 65/100/101 = regions and districts. 80 nationality categories (Ukrainian, Slovak, Vietnamese, Russian, Roma, Moravian, …).
- **Boundaries:** správní obvody: `PRARES_P` in `data/raw/cze/cuzk_shp_stat_1.zip` (in hand). Městské části / obvody: RÚIAN `MOMC` (ČÚZK VFR or the Prague geoportal; not in the `stat/1.zip` extract).
- **Approach:** A-lite: replace the city rows by their MOMC rows. ČSÚ also publishes citizenship (státní občanství) on the same levels, which would add post-2021 Ukrainians if the owner prefers citizenship. Not checked.
- **Effort:** S. **Value:** medium: Prague's foreign-origin groups (Ukrainians, Slovaks, Vietnamese in Libuš/Praha 12 and 4, Russians) at 57-part level; Brno, Ostrava and Plzeň.

### 3.13 Netherlands (NLD), rank 13

- **Now:** PC4 (4,067) × 13 herkomst categories; Amsterdam PC4s hold 5–25k people.
- **Source:** CBS *Kerncijfers wijken en buurten 2026* (86358NED), OData `https://opendata.cbs.nl/ODataFeed/odata/86358NED/TypedDataSet`. Fields: `AantalInwoners_5`; herkomst Nederland / Europa excl. NL / buiten Europa (`_18–_20`), split into born in NL (`_21–_23`) and born abroad (`_24–_25`).
  - Unit: 14,820 buurten, 14,311 populated, median 775. Amsterdam has 491, median 1,790.
  - Values rounded to 5. 1 Jan 2026. CC BY 4.0.
  - Downloaded: `data/raw/nld/city/kwb2026_page{1,2}.json` (selected fields, all levels), `86358NED_DataProperties.json`.
- **Boundaries:** PDOK OGC API `https://api.pdok.nl/cbs/wijken-en-buurten-2026/ogc/v1/collections/buurten/items`. Downloaded: `data/raw/nld/city/buurten2026/p1–p15.json.gz` (14,914 features, 66 MB compressed).
- **Approach:** B. Inside each PC4, split each herkomst category over the PC4∩buurt pieces by Europe / outside-Europe (× born in NL or abroad), with the PC4 itself as `rescale_group`. PC4 and buurt boundaries do not nest, so the pieces are PC4 ∩ buurt polygons and the buurt value is shared by area.
- **Effort:** S–M. **Value:** medium: the categories are coarse, and PC4 is already fairly fine.

### 3.14 Hungary (HUN), rank 14

- **Now:** county + Budapest, aggregated from 106 parliamentary constituencies; GREG placement inside counties.
- **Source:** KSH, *Népszámlálás 2022* database (https://nepszamlalas2022.ksh.hu/adatbazis/). Settlement level (3,155 települések), with Budapest's 23 districts as separate units. Nationality and mother tongue for all recognised nationalities. 2022. KSH open terms.
- **Format:** a single-page app backed by a JSON API (`https://nepszamlalas2022.ksh.hu/api/version` answers `V67`; the data endpoints are built in `app.js`: `/api/structure/…`, `/api/dataflows/…`). They need reverse-engineering, or a manual export from the web interface. Not downloaded. The xlsx tables on https://nepszamlalas2022.ksh.hu/en/results/tables (nsz2022-1.1.6, in hand) are county-level only.
- **Approach:** A (replace constituencies by settlements and Budapest districts).
- **Effort:** M. **Value:** medium for cities (Budapest VIII and other districts for Roma), high for Roma geography across the country.

### 3.15 Belgium (BEL), rank 15

- **Now:** Eurostat 1 km grid (EU/non-EU born) + national country split.
- **Sources (not downloaded):**
  - Statbel "Population par secteur statistique" (19,800 sectors, total and age only).
  - Statbel "Diversity by origin", by commune; Belgian of Belgian origin and of foreign origin by origin region (EU-14, EU-13, other Europe, Maghreb, Turkey, sub-Saharan Africa, Asia, …).
  - Brussels IBSA "Monitoring des quartiers" (145 quartiers, nationality groups).
  - All Statbel open-data files sit behind a captcha for automated clients, and the IBSA monitoring host timed out.
- **Approach:** C. Commune-level origin shares replace the national split in each commune's 1 km cells. This gives Moroccans vs Turks vs Congolese in Schaerbeek, Molenbeek and Saint-Josse, Antwerp and Liège.
- **Effort:** M (manual download). **Value:** medium.

### 3.16 Portugal (PRT), rank 16

- **Now:** Eurostat 1 km grid + national citizenship mix.
- **Source (not reachable here):** INE Censos 2021, resident population by nationality at freguesia level (3,092 freguesias; Lisbon has 24). The BGRI 2021 subsection data carry no nationality as far as could be checked. Also AIMA (formerly SEF) foreign residents by municipality and nationality (*Relatório de Migrações e Asilo*; not verified at municipal × country level).
- **Approach:** C (municipal or freguesia mix for the grid cells). **Effort:** M. **Value:** medium-low: placement is already 1 km. The gain is Brazilians vs Cape Verdeans vs South Asians in Lisbon, Amadora and Sintra.

### 3.17 Luxembourg (LUX), rank 17

- **Now:** national targets only.
- **Source:** STATEC Census 2021 (lustat SDMX):
  - `DSD_CENSUS_GROUP7_10@DF_B1625`: population by canton and municipality, citizenship and sex (Luxembourg / EU-27 / non-EU / stateless / unknown), 115 areas.
  - `DF_B1626`: country of birth, same layout.
  - `DF_B1113`: nationalities in detail, national.
  - API: `https://lustat.statec.lu/rest/data/LU1,DSD_CENSUS_GROUP7_10@DF_B1625,1.0/all` (CSV with labels). CC0.
  - Downloaded: `data/raw/lux/city/census2021_DF_B1625.csv`, `census2021_DF_B1626.csv`.
- **Within the city:** Ville de Luxembourg publishes quartier × nationality yearly, in PDF only. Quartier polygons are on data.public.lu (`maps.vdl.lu` GeoJSON, 24 quartiers). The Eurostat grid for LU is suppressed (−9999).
- **Approach:** new commune adapter (Portuguese, French, Italian, Belgian … split by DF_B1113). **Effort:** S. **Value:** low in people (0.67 M), but 47% foreign.

### 3.18 Poland (POL), rank 18

- **Now:** powiat (380).
- **Source:** `data/raw/pol/przynaleznosc_narodowo-etniczna_nsp2021_jpt_v2.xlsx`, sheet TABL. 5 (gminy, ~2,477, with TERYT 7-digit codes). The rows list the identifications present in each gmina ("w tym"). Warsaw is one gmina (1465011); its 18 dzielnice are not in this file. GUS publishes nothing by dzielnica for nationality, as far as was found.
- **Approach:** A with powiat remainder. **Effort:** S. **Value:** low for cities (Polish cities are ~99% Polish in the census; post-2022 Ukrainians are not in it). Higher for Silesians (Upper Silesia), Germans (Opole), Belarusians and Lithuanians (Podlasie), and Kashubians.

### 3.19 Lithuania, Serbia, Croatia, Malta (rank 19)

All four are national targets only. A municipal adapter is the first step, and it is mainly a country-level gain.

- **LTU:** Statistics Lithuania 2021 census, ethnicity by municipality (60) and, according to its documentation, by eldership (seniūnija; Vilnius city has 21). osp.stat.gov.lt answered 403 here. Vilnius: Poles 15%, Russians 10%, with strong clustering (Naujininkai, Naujoji Vilnia vs centre). The Eurostat grid covers LT (birthplace only, 5.5% foreign-born), which is not ethnic. **Effort:** M. **Value:** medium.
- **SRB:** RZS Census 2022, Book "Nacionalna pripadnost", by municipality/city including Belgrade's 17 city municipalities, Novi Sad and Niš. stat.gov.rs answered 403 here. The gain is mostly Vojvodina Hungarians and Slovaks, Sandžak Bosniaks, Preševo Albanians and Roma. **Effort:** M. **Value:** medium (country), low (Belgrade).
- **HRV:** DZS Census 2021, ethnicity by town/municipality (556); a settlement table (naselja) is expected as in 2011 but was not confirmed. Zagreb's 17 gradske četvrti: not found. The Eurostat grid covers HR (12% foreign-born, mostly from BIH). **Effort:** M. **Value:** medium (Serbs in Vukovar, Knin and Zagreb's outskirts).
- **MLT:** NSO Census 2021, citizenship by locality (68); nso.gov.mt answered 403 here. The Eurostat grid covers MT (25.7% foreign-born, 408 cells). **Effort:** S with the grid. **Value:** low.

### 3.20 Romania, Bulgaria (rank 20)

- **ROU:** INS RPL 2021 Tabel 2.02 (in hand) is by UAT. Bucharest is one row, with 98% Romanian among those who declared and 438,876 not declared. No Bucharest sector × ethnicity table was found (INS press releases give only sector totals). Romanian cities' main undercount (Roma) is a declaration issue, not a geography issue. **Value:** low.
- **BGR:** NSI Census 2021 ethnocultural tables (in hand) are by municipality. Sofia's 24 rayons and settlement-level ethnicity were not found (NSI regional press releases are PDF, at oblast level). **Value:** low–medium (Sofia's Roma quarters Fakulteta and Filipovtsi would show, if NSI provides rayon data on request).

### 3.21 Slovakia (SVK)

Already at municipality / city district (2,927 units, including Bratislava's 17 and Košice's 22 districts). Nothing to do.

### 3.22 Generic fallback: Eurostat Census 2021 grid (all EU/EFTA countries)

`data/raw/bel/Eurostat_Census-GRID_2021_V3.zip` (in hand; `ESTAT_Census_2021_V3.parquet`, 76 MB) has, per 1 km cell, T, NAT (born in the country), EU_OTH and OTH. Birthplace coverage (NAT+EU_OTH+OTH as a share of T) is about 100% for BG, CH, CY, CZ, DE, DK, EE, EL, ES, FI, FR, HR, HU, IE, IT, LT, MT, NL, NO, PT, RO, SE, SI and SK. **AT, LU, LV and PL are largely suppressed (−9999)**. With B, any adapter whose unit is coarser than 1 km can place each foreign-origin source category within its unit by OTH or EU_OTH (by the origin's EU membership), and the majority by NAT. It is a one-day add-on per country once `finesplit.py` exists. It is the right interim step for ESP (until section boundaries are in), ITA (outside the 14 capitals, before section boundaries), NOR outside Oslo, DNK, FIN outside Helsinki, HRV, LTU and MLT.

---

## 4. Ranked implementation plan

1. **`pipeline/finesplit.py` + `taxonomy/country_groups.csv`** (S–M). Everything in B and C depends on these. Unit test: invariants per (coarse unit, category).
2. **EST Tallinn districts and CZE city parts** (S each). Data in hand; only the adapters change. They prove the "more rows from the same table" path.
3. **LVA (IRE071) and NOR (13882 + BEF028)** (S each). Data and boundaries downloaded (NOR delbydel polygons from Geonorge still to fetch). First users of `disaggregate`.
4. **ESP** (M). The data is complete. Get INE section boundaries from a machine that reaches www.ine.es, owner decision nationality vs birth country, then the two-level adapter. Biggest single gain.
5. **ITA** (M). Fetch the remaining 18 regions' section boundaries (about 0.9 GB: needs disk), then the B split with the CIT columns in the 14 capitals.
6. **DEU 100 m** (M). Add the `labels` path for grid fine units, and update DEU NOTES (the "zeroed at 100 m" claim does not hold).
7. **DNK sogne, FIN Helsinki, AUT Vienna (C)** (S each). DNK needs a Dataforsyningen token.
8. **CHE STATPOP hectares** (M). Reuses the `labels` path from step 6.
9. **GRC grid adapter; Eurostat-grid fallback for countries left coarse** (S–M).
10. **NLD buurt** (S–M), **HUN settlements** (M), **POL gminy** (S).
11. **BEL, PRT (C), LUX, LTU, SRB, HRV, MLT** (M each; data access first).

Steps 1–6 cover Madrid, Barcelona, Valencia, Rome, Milan, Naples, Turin, Berlin, Hamburg, Munich, Cologne, Oslo, Riga, Tallinn and Prague: about 25 M people now drawn as well-mixed blobs (or 1 km blocks), in the cities with the strongest within-city clustering measured above.

---

## 5. Downloads made for this audit

All under `data/raw/` (not committed). Total ≈ 0.55 GB. The disk had 5.6 GB free (92% used); this is why most ISTAT boundaries were left out.

| Path | Content | Size |
|---|---|---|
| `esp/city/censo2026/{nac,nacim}_<id>.json.gz`, `tables.txt` | INE Censo 2026 by section, nationality and birth country (49 provinces) | ~33 MB |
| `esp/city/censo2026/{nac,nacim}_<id>/chunk_*.json.gz`, `geo_values.json`, `queries.txt` | Madrid, Barcelona, Valencia in 200-unit chunks (both sexes only) | 13 MB |
| `ita/city/Dati_regionali_2023.zip`, `Comuni_2023.zip` | ISTAT sections 2023 | 295 MB |
| `ita/city/basi2021/R03_21.zip`, `R12_21.zip` | section boundaries, Lombardy and Lazio | 112 MB |
| `nld/city/kwb2026_page{1,2}.json`, `86358NED_DataProperties.json` | CBS KWB 2026 herkomst fields | 7 MB |
| `nld/city/buurten2026/p*.json.gz` | PDOK buurten 2026 | 66 MB |
| `aut/city/wien_registerzaehlung2021_zbz.csv`, `wien_zbz_*.csv`, `wien_zaehlbezirke_4326.geojson` | Vienna Zählbezirke | 6 MB |
| `che/city/statpop2024.zip` | STATPOP 2024 hectares | 13 MB |
| `nor/city/ssb13882_2026.csv`, `oslo_BEF028_2026.csv` (+ metadata) | Oslo bydel / delbydel | 0.1 MB |
| `dnk/city/statbank_KMSTA001_2026.csv` (+ tableinfo) | sogn × herkomst | 2 MB |
| `fin/city/hel_004p_2025.csv`, `hel_aluesarjat_vaestorakenne_vr_2025.geojson` (+ metadata) | Helsinki osa-alueet | 1.4 MB |
| `est/city/asustusyksus_shp.zip` | EHAK settlement units incl. Tallinn districts | 15 MB |
| `lva/city/IRE071_2021_2026.json`, `riga_apkaimes.gpkg`, `territorial_units_lv_1.2m_2026.zip` | Latvia ethnicity by area + boundaries | 0.9 MB |
| `lux/city/census2021_DF_B1625.csv`, `census2021_DF_B1626.csv` | Luxembourg census by commune | 2 MB |

SHA-256 values were not recorded. Compute them when an adapter adopts a file, as the `source.yaml` convention requires.

---

## 6. Short summary

- The biggest gains are Spain and Italy. Both now publish census results below municipality level with useful origin detail. Spain: annual census by sección, 20 nationalities or birth countries, 1 Jan 2026. Italy: sections, EU / non-EU / naturalised everywhere, plus each metro capital's top-10 citizenships per section. Spain's tables are all downloaded (36,685 sections). Italy's tables are downloaded too, but its boundaries need disk space and Spain's need a machine that reaches www.ine.es.
- Germany's 100 m Zensus grid is already on disk and keeps 98–99.7% of foreign citizens. The reason given for not using it is wrong.
- Several countries can be fixed in hours from data already on disk or just downloaded: Tallinn (8 districts), Prague (57 parts), Riga (58 neighbourhoods), Oslo (15 bydeler / 98 delbydeler), Copenhagen (parishes), Helsinki (147 areas), Vienna (249 Zählbezirke as a local mix).
- Inside these cities, D is 0.2–0.35 for big groups and up to 0.5–0.8 for some named groups at section level. The map now shows 0 inside each unit.
- Implementation: one generic `disaggregate` helper (keep each country's counts, split each source category within its unit by the fine table's matching category, `rescale_group` = coarse unit) plus a country-groups table. Use "replace" only where the fine table is the better count source (ESP, DEU 100 m, CHE hectares, HUN, POL, and the EST/CZE city rows). The Eurostat 1 km birthplace grid, already on disk, is a cheap fallback for every EU country without a fine source.
