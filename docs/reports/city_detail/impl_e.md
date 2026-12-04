# City detail, implementation E: Colombia, Mexico, Chile

Date: 4 December 2026. Plan: `docs/reports/city_detail/audit_americas_mena.md`, ranked steps 1-3. Peru, Ecuador,
Russia, Ukraine and Morocco were done by another agent and are not touched here. Not committed.

## 1. Summary

| Country | Before | After | Placement inside cities | Build (s) |
|---|---|---|---|---|
| COL | DANE adjusted 2018 counts by municipio (1,122); each municipio one mix | same counts; placed by **census sección** (28k urban, 46k rural) from the 2018 full-count microdata | Cali Aguablanca 36% Afro-Colombian vs 6-11% in the south and west hills (before: 19% everywhere); D across secciones = source (Cali 0.37, Cartagena 0.39, Barranquilla 0.64) | 64 (5 from stage) |
| MEX | Censo 2020 sample counts by municipio (2,469); each municipio one mix | same counts; placed by **AGEB** (64k urban from RESAGEBURB, 17k rural from ITER localities) | Mexico City: AGEB speaker shares correlate 0.79 with the source (before 0.16); D across AGEBs 0.30 (source 0.28); Guadalajara 0.42 (0.43) | 166 (34 from stage) |
| CHL | **Tier 4 model**: national targets, homeland placement | **new census adapter**: Censo 2024 by comuna (346: 12 pueblos, birth country, Afro), placed by **manzana / entidad** (245k) | Santiago comuna 38% immigrant, Independencia 43%, Estación Central 37%, Vitacura 11% born abroad; La Pintana 13% Mapuche; inside comunas D across zonas = source | 85 (24, model) |

- National totals: COL and MEX unchanged by construction (identical stats). CHL changes on purpose (census replaces
  the model); every difference over 1% is explained in section 5.2.
- Core changes: none to `build.py`, `overlay.py`, `resolve.py`, `origin.py` or `finesplit.py`. One new module,
  `pipeline/polyfine.py` (section 2), and `tests/test_polyfine.py`.
- Raw data stay in `data/raw/<iso3>/fine/` (not committed). DANE's no-redistribution term: only aggregated counts
  (kept out of git) and derived dots are used.

## 2. Shared piece: `pipeline/polyfine.py`

All three countries keep their counting units and use `pipeline.build.refine_fine` (`fine_labels` /
`fine_counts`, after resolve and overlays) with block-level polygons, many smaller than a WorldPop 100 m cell:

- `cell_labels(cells, geoms, sub)`: rasterises the polygons (several polygons may share a sub-unit id, e.g. the
  manzanas of a Colombian sección); cells on streets take the nearest labelled cell within 2 km; **sub-units that
  own no cell are folded into the sub-unit nearest to their representative point** (`own`), so their people
  still count. COL: 20,248 of 75,229 sub-units folded; CHL: 91,370 of 244,756 (16 have empty geometry and are dropped).
- `weights(counts, fine, own, sub_of, quantum=25)`: `finesplit.disaggregate` of the adapter's unit counts with a
  fine-category chain per row, folded by `own`, aggregated to (sub, group_id). Rows smaller than 25 people × the
  number of fine units are placed in 25-person chunks (as Italy), which keeps the tables at 0.1-0.6 M rows.
- `copy_pattern(fc, src, dst)`: weights for groups the overlays create (White Colombians, White Mexicans, White
  Chileans from the mestizo residual; Venezuelans added by the second-generation overlay in Colombia from the
  2018 born-abroad pattern). The copies are scaled by 1e-6: refine_fine normalises each group's weights, so they
  set where the overlay's people go without changing the fill targets.

Why not finesplit units (approach B): the white overlay, the second-generation overlay and the convert overlays
must keep working on municipios and comunas (impl_b section 2); refine_fine leaves `counts_scaled.parquet` and the
stats exactly as without the fine table.

## 3. Colombia (COL)

**Sources.** DANE CNPV 2018 anonymised microdata (catalogue 643; 33 department zips, aggregated in the audit to
431,131 anonymised MGN units × self-recognition / pueblo / born abroad, 44.16 M persons). Polygons: MGN 2018
integrado `MGN_ANM_MANZANA` (505k manzanas, already reduced) and `MGN_ANM_SECCION_RURAL` (downloaded for this:
434 MB zip, 46,032 rural secciones, read inside the zip, simplified to 30 m, 46 MB parquet; zip deleted, SHA-256
in source.yaml). 43.80 M of 44.16 M persons fall in a unit with a polygon (urban secciones: first 20 digits of
the manzana code; rural secciones: first 11). Units DANE anonymised to clase level (0.26 M) do not inform
placement.

**Chains.** NMAA `E5`; raizal `E3`; palenquero `E4`; Rrom `E2`; ningún grupo `E6` (mestizo, and White Colombians
taken from it by the overlay); not stated `E9`; each pueblo its own code `P<code>`, else `E1`; Venezuelan groups
(2.79 M added by the second-generation overlay to the 2026 stock) the 2018 born-abroad pattern. Only shares inside
a municipio come from the raw census, so the adjusted NMAA total (DANE 2021, +30% over the raw count) stays.

**Totals.** Identical to the 1 Dec build (53,093,111 people; every group 0.0%).

**Inside cities** (map counts after overlays from `refine_fine`, re-run from the stage files; source = raw 2018
sección shares; before = each municipio uniform, D = 0):

| City | Secciones | D Afro-Colombian (source / map) | D born abroad / Venezuelan groups (source / map) | D indigenous (source / map) |
|---|---:|---|---|---|
| Cali | 945 | 0.37 / 0.37 | 0.21 / 0.21 | 0.41 / 0.67 |
| Cartagena | 561 | 0.39 / 0.39 | 0.24 / 0.23 | 0.55 / 0.87 |
| Barranquilla | 574 | 0.65 / 0.64 | 0.23 / 0.21 | 0.48 / 0.85 |
| Bogotá | 2,780 | 0.24 / 0.24 | 0.27 / 0.26 | 0.42 / 0.72 |
| Medellín | 1,021 | 0.38 / 0.38 | 0.25 / 0.24 | 0.51 / 0.85 |

Indigenous D on the map is above the source because urban indigenous counts are small (Cali 0.5%): 25-person
chunks drawn by sección add noise of the size of a dot. Afro-Colombian share by area (urban secciones by centroid;
map | raw 2018 NARP):

- Cali (map 19.2%): Aguablanca (east of 76.50°W, 3.38-3.45°N, 525k people) **35.7%** | 28.2%; south (Ciudad Jardín,
  Pance) 10.6% | 7.8%; western hills 5.9% | 4.2%. By comuna: 13, 14, 15, 21 = 24, 39, 41, 43%; 1-3, 19, 22 = 4-7%.
- Cartagena (urban 20.5%): south-east (east of 75.50°W, south of 10.42°N, 600k) **22.3%** | 18.5%; north (Crespo,
  Zona Norte) 13.4% | 10.7%; Bocagrande and Castillogrande 7.9% | 6.7%; rural corregimientos and islands (La
  Boquilla, Bocachica, Barú) 49-64%.

## 4. Mexico (MEX)

**Sources.** INEGI CPV 2020 "Resultados sobre AGEB y manzana urbana" (RESAGEBURB, 32 states, reduced in the audit to
`resageburb2020_ethnic.parquet`): 63,982 urban AGEBs with POBTOT, P3YM_HLI (speakers of an indigenous language, 3+),
PHOG_IND (people in households whose head or spouse speaks one) and POB_AFRO. Rural AGEBs (17,469) take the ITER
values of their rural localities; the 00lpr points give each locality's AGEB (all 184,190 rural localities matched).
Polygons: Marco Geoestadístico 2020 layer 00a (81,451 AGEBs, simplified to ~10 m). '*' values (92k AGEBs and
localities, mostly tiny rural ones) take the municipio's remainder (ITER municipal value minus the shown values),
shared by population: 14k speakers, 6k PHOG, 9k Afro. 331 AGEBs of 1.08 M people (urban localities whose AGEB
codes are not in 00a) do not inform placement.

**Chains.** Speakers named by language (`LANG|…`) → `HLI|PHOG`; self-ascribed non-speakers named by the local
language mix (`SPLIT|…`) → `PHOG|HLI`; Afro-Mexican → `AFRO`; mestizo (and White Mexicans from the overlay) →
`REST` = POBTOT − PHOG_IND − POB_AFRO; "Indigenous, no group specified" (7.0 M self-ascribed non-speakers in
municipios with few speakers) and "not specified" → POBTOT, because no AGEB table has self-ascription. Overlay
additions without a pattern (Japanese, Mennonites, European origins from the convert rows: 1.30 M) fill AGEBs up
to their population share.

**Totals.** Identical to the 3 Dec build (131,415,025; every group 0.0%).

**Inside cities** (urban AGEBs; "named" = all leaves named by an indigenous language, which mixes speakers and
`SPLIT` non-speakers; source = P3YM_HLI speakers; before = uniform inside each municipio):

| Area | AGEBs | D named indigenous (source / map / before) | D Afro-Mexican (source / map / before) |
|---|---:|---|---|
| Mexico City (16 alcaldías) | 2,431 | 0.28 / 0.30 / 0.13 | 0.30 / 0.30 / 0.12 |
| Guadalajara metro (6 municipios) | 1,921 | 0.46 / 0.58 / 0.38 | 0.43 / 0.47 / 0.14 |
| Guadalajara | 442 | 0.43 / 0.42 / 0 | 0.43 / 0.58 / 0 |
| Zapopan | 526 | 0.45 / 0.47 / 0 | 0.37 / 0.36 / 0 |
| Iztapalapa | 458 | 0.27 / 0.29 / 0 | 0.32 / 0.31 / 0 |
| Mérida | 526 | 0.24 / 0.28 / 0 | 0.36 / 0.36 / 0 |
| Puebla | 495 | 0.48 / 0.40 / 0 | 0.37 / 0.38 / 0 |
| Monterrey | 491 | 0.41 / 0.45 / 0 | 0.47 / 0.46 / 0 |
| Acapulco | 528 | 0.36 / 0.50 / 0 | 0.31 / 0.30 / 0 |
| Tijuana | 688 | 0.36 / 0.38 / 0 | 0.36 / 0.36 / 0 |

- AGEB share of named-indigenous people on the map against the speaker share in the source (AGEBs of 500+):
  correlation 0.79 in Mexico City (before 0.16) and 0.76 in Guadalajara metro (before 0.19). The tenth of AGEBs
  with the most speakers holds 26.6% of the map's named-indigenous people in Mexico City (source speakers 29.2%,
  before 10.8%) and 48.3% in Guadalajara metro (43.9%, before 14.5%).
- Neighbourhoods (index = AGEB share / municipio share; map | source speakers): San Miguel Teotongo (Iztapalapa)
  1.55 | 1.74; Tepito 1.09 | 1.05; El Colli (Zapopan) 2.01 | 2.28; Las Juntas 0.52 | 0.50; Colonia Providencia
  0.00 | 0.19.
- **Not matched: live-in domestic workers.** Lomas de Chapultepec (1.52) and Puerta de Hierro (1.78) have more
  speakers than their municipio (indigenous women working and living in employers' homes), but on the map 0.60 and
  0.23. In Miguel Hidalgo and Zapopan most named-indigenous people are `SPLIT` non-speakers, who follow PHOG_IND,
  and live-in workers are not in "indigenous households". The speakers themselves follow P3YM_HLI; the mixed leaf
  hides them.
- Acapulco and the Guadalajara metro overshoot (0.50 against 0.36; 0.58 against 0.46): `SPLIT` non-speakers follow
  PHOG_IND, which is more concentrated than speakers there, and 25-person chunks add noise in small municipios.

## 5. Chile (CHL): new census adapter

### 5.1 Sources and method

- INE Chile Censo 2024 via Redatam (`CENSO_2024`), tables by comuna, fetched with `sources/CHL/fetch.py`
  (crosstab scraper with area break and universe filter; tables in `data/raw/chl/fine/redatam_*.csv.gz`):
  P28 pueblo × P25 born in Chile; P25 lugar de nacimiento específico (6 named countries + 7 regional remainders);
  P29 Afro × P28 indigenous for persons born in Chile; national P25 específico × P28.
- Counts by comuna (`adapter.comuna_counts`):
  - **pueblos** (indigenous identity first, any birthplace): 2,105,863 (INE's published total), suppressed
    pueblo cells (21,470) spread over the comuna's pueblos;
  - **born abroad, not indigenous**, by birth country: 1,526,514. The 83,102 foreign-born indigenous people
    (Bolivia-born 22.9k Aymara and 19.1k Quechua, Peru-born 10.2k and 6.2k, Argentina-born 4.0k Mapuche) are taken
    out of their birth country with national rates. Regional remainders are split by the UN DESA 2024 stock in
    Chile; each country takes its origin mix (`pipeline.origin`, with the existing CHL diaspora overrides that
    leave Indigenous groups out of Bolivian and Peruvian migrants);
  - **Afro-Chileans**: born in Chile, Afro-descendant and not indigenous: 61,685;
  - **residual** (born in Chile or birthplace not stated): mix.mestizo_chl, 14,786,528. The white overlay
    (LAPOP 2026, 47.5%) takes White Chileans from it, and `convert_zlatam_ancestry.csv` /
    `convert_zz_regional_abroad.csv` give their immigrant-descended share by origin (D-041, D-047, D-048).
- Birthplace, not nationality: P25 matches the 1,608,650 born abroad the targets used, and keeps naturalised
  immigrants with their origin. Nationality (P27) is saved too.
- Units: 345 INE comuna polygons (Antártica has none; its census rows are 0 people in grid cells).
- Placement: `refine_fine` by the base manzana-entidad (216,341 manzanas, 28,415 rural entidades): pueblos by
  `n_pueblos_orig`, immigrants by `n_inmigrantes`, Afro-Chileans by `n_afrodescendencia`, mestizo and white by
  `n_per` minus the three. '*' values (1-4; 20% of blocks for immigrants and indigenous) take the comuna's remainder
  (Redatam total minus shown values), clipped to 1-4.
- Licence: INE's terms put its content under **CC BY-SA 4.0** (share-alike). The project's non-commercial licence
  (D-027) is not BY-SA: the owner must decide before release (`source.yaml`: licence_risk share_alike, status
  to_check).

### 5.2 Totals against the modelled build (`data/stats/CHL.json` of 3 Dec)

| Group | Before | After | Change | Why |
|---|---:|---:|---:|---|
| seu.white_chl | 6,749,552 | 6,747,175 | 0.0% | LAPOP share kept (now via the overlay) |
| mix.mestizo_chl | 6,604,956 | 6,813,766 | +3.2% | residual; fewer immigrants than UN DESA |
| ind.mapuche | 1,724,514 | 1,771,921 | +2.7% | comuna counts (incl. suppressed cells, foreign-born Mapuche) rescaled to the 2025 grid comuna by comuna; the south grows more in the grid |
| ind.aymara | 189,039 | 184,826 | -2.2% | |
| ind.diaguita | 162,460 | 161,365 | -0.7% | |
| ind.quechua | 39,126 | 48,501 | +24% | 2024 count (44k) instead of the 2017 split of "other peoples" |
| ind.atacameno | 35,085 | 37,593 | +7.1% | same |
| aun.rapa_nui | 10,860 | 6,726 | -38% | same (2024: 4,423) |
| afd.afro_chilean | 14,597 | 65,977 | +352% | every Chile-born Afro-descendant (P29), not only the "Pueblo Tribal Afrodescendiente Chileno" (13,791); 45,732 people who are both Afro and indigenous count as indigenous |
| afd.haitian | 191,359 | 84,994 | -56% | 80,734 born in Haiti in the census vs 172,050 in UN DESA 2024 (departures to the US and Mexico since 2021) |
| mix.mestizo_per | 241,583 | 188,512 | -22% | 233k Peru-born (UN DESA 262k), 19k of them indigenous |
| mix.mestizo_bol | 158,365 | 110,320 | -30% | 165k Bolivia-born, of whom 46k Aymara or Quechua |
| mix.moreno_ven + edn.blanco_ven | 655,159 | 680,797 | +3.9% | 668,560 Venezuela-born; UNHCR 2026 (669k) adds almost nothing |
| mix.mestizo_arg / edn.argentine | 57,410 / 26,070 | 34,010 / 6,603 | -41% / -75% | 69k Argentina-born (UN DESA 77k); Argentina's mix now carries D-047 European origins |
| nwe.german_people | 364,089 | 389,012 | +6.8% | convert overlay on a residual now larger in Los Lagos and Araucanía |
| eeu.croat | 150,943 | 141,240 | -6.4% | same, smaller in Magallanes and Antofagasta |
| mena.palestinian | 350,001 | 350,000 | 0.0% | minorities overlay |
| eas.han.unspecified | 13,930 | 1,540 | -89% | China's current build splits Han |
| total | 19,815,083 | 19,815,113 | | grid |

Kept: white share, Mapuche/Aymara/Diaguita within 3%, European origins (convert rows unchanged), Palestinians,
Jews. Changed because the census is better than the model inputs: Haitians, Bolivians, Peruvians, Argentines
(census 2024 against UN DESA 2024 estimates, and indigenous identity first), small pueblos (2024 counts instead of
2017 splits), Afro-Chileans (census question instead of one legal category).

### 5.3 Inside cities

Gran Santiago (34 comunas incl. Puente Alto and San Bernardo). Comuna shares on the map (people after overlays)
against the census:

| Comuna | Latin American immigrants, map | Born abroad, census (all origins) | Mapuche, map | Mapuche, census |
|---|---:|---:|---:|---:|
| Santiago | 37.7% | 40.3% | 3.8% | 3.8% |
| Estación Central | 37.0% | 38.3% | 4.8% | 4.8% |
| Independencia | 42.9% | 44.4% | 3.2% | 3.2% |
| Las Condes | 6.8% | 10.5% | 1.4% | 1.3% |
| Vitacura | 5.6% | 10.9% | 0.8% | 0.7% |
| La Florida | 9.1% | 9.8% | 7.1% | 7.1% |
| Puente Alto | 4.8% | 5.2% | 8.6% | 8.5% |
| La Pintana | 4.3% | 4.7% | 13.4% | 13.4% |
| Lo Prado | 13.0% | 13.7% | 10.0% | 9.9% |
| San Bernardo | 5.9% | 6.4% | 9.0% | 8.9% |

(The map column counts Latin American and Caribbean origins only; the east's gap to the census column is Europeans,
North Americans and Asians.) Before, Chile was modelled: one composition per model unit across the region.

D across urban zonas (source = block table; map = counts after overlays; "uniform" = each comuna's counts spread
by population, i.e. comuna-level counts without blocks):

| Area | Zonas | Immigrants: source / map / uniform | Indigenous source vs Mapuche map / uniform |
|---|---:|---|---|
| Gran Santiago | 1,647 | 0.39 / 0.40 / 0.34 | 0.22 / 0.29 / 0.18 |
| Santiago | 129 | 0.22 / 0.21 / 0 | 0.12 / 0.21 / 0 |
| Estación Central | 43 | 0.53 / 0.44 / 0 | 0.21 / 0.34 / 0 |
| Independencia | 26 | 0.32 / 0.27 / 0 | 0.15 / 0.24 / 0 |
| La Florida | 107 | 0.23 / 0.26 / 0 | 0.17 / 0.24 / 0 |
| La Pintana | 48 | 0.17 / 0.25 / 0 | 0.05 / 0.15 / 0 |

Zona shares of immigrants correlate with the block table at 0.95 across Gran Santiago (0.91 inside Santiago comuna:
12-63% by zona on the map, 11-66% in the source). Mapuche against all indigenous: 0.81. Mapuche D is above the
indigenous source D inside comunas because of chunk noise for small counts (same as Colombia's urban indigenous).

## 6. Checks run

- Builds, one at a time: `flock /tmp/worlddots-build.lock`, `build_one(ISO3)` (the same function
  `python3 -m pipeline.world build <ISO3> --jobs 1` calls; used to see tracebacks). CHL 85 s, COL 64 s, MEX 166 s; peak memory below 6 GB (MEX adapter: 81k AGEB polygons and its 2025 grid).
- `pytest tests/test_polyfine.py tests/test_finesplit.py`: 6 passed.
- National totals compared with copies of the 3 Dec stats (scratchpad).
- Within-city: `refine_fine` re-run from the saved stage files (scratch script `finecheck.py`), aggregated to fine
  units, compared with the source tables and with uniform placement.

## 7. What remains

- **White/mestizo inside cities** (all three): no census asks it, so White Latin Americans follow the mestizo
  residual. Santiago's east, Bogotá's north or Mexico City's west are not whiter on the map than the residual
  pattern makes them. A cited socioeconomic proxy would be an owner decision.
- **Mexico self-ascription**: no AGEB table has it, so "Indigenous, no group specified" (7.0 M) follows population.
- **COL**: Venezuelans follow the 2018 born-abroad pattern (0.96 M then, 2.8 M now). Settlements on city edges
  (e.g. Bogotá's Soacha, Cúcuta's periphery) may be under-represented. The UA1_LOCALIDAD codes could name Bogotá's
  localidades in a check page.
- **CHL licence** (CC BY-SA 4.0) needs an owner decision. `national_targets.csv` is no longer read; it could be deleted.
- **Rural Chile**: rural entidades cover hamlets only; dispersed rural people outside them take the nearest
  entidad within 2 km.
- Tiles were not rebuilt.

## 8. Files

- New: `pipeline/polyfine.py`, `tests/test_polyfine.py`, `sources/CHL/adapter.py`, `sources/CHL/crosswalk.csv`
  (generated), `sources/CHL/fetch.py`, `sources/CHL/source.yaml`, this report.
- Changed: `sources/COL/adapter.py`, `sources/COL/source.yaml`, `sources/COL/NOTES.md`; `sources/MEX/adapter.py`,
  `sources/MEX/source.yaml`, `sources/MEX/NOTES.md`; `sources/CHL/NOTES.md` (rewritten).
- Build outputs: `data/stats/{COL,MEX,CHL}.json`, `data/dots/…`, `data/interim/…` (incl. `stage_fine_*`).
- Raw data (not committed): `data/raw/col/fine/mgn2018_anm_seccion_rural_s30m.parquet` (46 MB) and
  `MGN_ANM_SECCION_RURAL_gpkg_zip.sha256`; `data/raw/chl/fine/redatam_{p25esp,x_*}.csv.gz` (0.5 MB).

## 9. Short summary

- **Colombia** and **Mexico** keep their municipal counts exactly. Each group is now placed inside the municipio:
  Colombia by 74k census secciones from the 2018 full-count microdata (urban and rural), Mexico by 81k AGEBs from
  the 2020 AGEB tables and rural localities. Afro-Colombians concentrate in Cali's Aguablanca (36% against 19%) and
  Cartagena's south-east. Indigenous-language groups follow speaker neighbourhoods in Mexico City and Guadalajara
  (AGEB correlation 0.79 and 0.76, before 0.16 and 0.19). Live-in domestic workers in rich areas are the one pattern
  not reproduced.
- **Chile** is now a census country. Census 2024 counts by comuna (12 pueblos with indigenous identity first,
  birth country, Afro-Chileans) are placed by 245k manzanas and entidades. White share, Mapuche, Aymara, Diaguita
  and European origins are kept within 3%. Haitians (-56%), Bolivians, Peruvians and Argentines fall to the census
  counts, Afro-Chileans rise to the census question (66k), and the small pueblos move to their 2024 counts.
  Santiago Centro, Independencia and Estación Central show 37-43% immigrants, La Pintana 13% Mapuche, and zona
  patterns match the block table (D 0.40 against 0.39).
- One new helper module, `pipeline/polyfine.py`; no changes to core modules. The INE Chile CC BY-SA licence needs
  an owner decision before release.
