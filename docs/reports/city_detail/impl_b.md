# City detail, implementation B: Spain, Germany, Switzerland

Date: 3 December 2026. Steps 4, 6 and 8 of the plan in `audit.md` section 4. Not committed.

## 1. Summary

| Country | Before | After | Placement inside cities | Build time | Peak memory |
|---|---|---|---|---|---|
| ESP | Padrón 2022, municipio (8,131), nationality | Censo 2026, sección censal (36,554 polygons), **country of birth** | Madrid, Barcelona, Valencia: section-level dissimilarity reproduced (Morocco-born 0.35, China-born 0.43 in Madrid; before 0) | 262 s (114 s) | 3.9 GB |
| DEU | Zensus 2022, 1 km cells | same 1 km counts; dots placed by the Zensus **100 m** grid inside each km | Berlin: D of Turkish citizens over 100 m sub-units 0.48 -> 0.63 (source 0.60); Polish 0.30 -> 0.61 (0.58) | 316 s (117 s) | 7.1 GB |
| CHE | Eurostat 2021 1 km grid, birthplace, national mix | BFS STATPOP 2024 hectares, **nationality** group, canton mix; 1 km units, dots placed by hectare | Zurich: hectare-level D of Portuguese 0.22 (source 0.22; 1 km build 0.10); same pattern in Geneva, Basel, Lausanne | 293 s (25 s) | 1.9 GB |

- One core change, backwards compatible: an optional fine placement step in `pipeline/build.py` (section 2).
  One new module, `pipeline/gridlabels.py`. `overlay.py`, `resolve.py` and `origin.py` were not touched.
- National totals by group: DEU unchanged by construction (all differences against the 18:45 build come from
  upstream changes made since then, section 4.3). ESP and CHE change on purpose: new year and new basis (birth
  country for ESP, nationality for CHE, as the owner decided), detailed below.

## 2. Core changes

**`pipeline/build.py`: optional placement inside units after the overlays.** `AdapterResult` gains two optional
fields, `fine_labels` (a sub-unit per populated cell, 0 = none) and `fine_counts` (sub, group_id, count: placement
weights from a finer table). When present:

- `save_stage` writes them to `data/interim/<ISO3>/stage_fine_labels.npz` and `stage_fine_counts.parquet`
  (and deletes stale ones when absent), and `resume_country` reads them, so `--from-stage` rebuilds keep them.
- `finish_country` calls the new `refine_fine` after resolve and overlays and before `sample`. Every
  (unit, group) count is split over the unit's sub-units (cells sharing the unit label and a fine label) by that
  group's fine weight. Groups without fine weights in the unit (overlay additions, the Swiss language split) fill
  each sub-unit up to its share of the unit's fine-table population. Rows of less than a dot go whole to one
  sub-unit drawn with those weights (deterministic hash), which keeps memory bounded (DEU: 12.8 M rows, 11 s).
- `counts_scaled.parquet` and the stats keep the coarse units: totals, unit ratios and overlay results are
  exactly those of a build without the fine table. Countries without `fine_labels` are unaffected.

Why not make the 100 m cells units of their own: that was tried first for DEU. The second-generation overlay adds
whole dots of 100 people per unit and takes them from the unit's other groups, at most 60%; units of 20-100
people cannot give that much, and the overlay then added people without taking them: Germany grew by 3.0 M
(87.5 M) and the overlay placed 4.8 M instead of 7.9 M. With 1 km units and fine placement after the overlays,
the overlays behave as before.

**`pipeline/gridlabels.py` (new).** `grid_units` labels every WorldPop cell with the 100 m census cell its centre
falls in (projected key lookup, no polygons) or with the rest of its km, splits each km's category counts over the
km's sub-units by the fine table ("B" in the audit), and makes sure every sub-unit with counts owns a WorldPop
cell (folding rules in the module docstring). `expand` turns sub-unit x category counts into leaves through a
crosswalk, block by block, rounding rows under one person systematically per (10 km cell, leaf). `coarse_labels`
gives the km label of each cell. Used by DEU and CHE.

## 3. Spain (step 4)

**Boundaries.** www.ine.es, geo.ine.es and centrodedescargas.cnig.es time out; datos.gob.es answers 403. The
INE seccionado is republished by Esri España as an ArcGIS feature service, "Censo Anual de población España
2025 por Sección Censal" (`SeccionCensal25Continua_Spain`, CC BY 4.0, source INE, 36,554 sections of
1 Jan 2025). Downloaded with 250-feature pages, generalised to 2e-5 degrees (~2 m): 55 MB parquet in
`data/raw/esp/city/secciones2025/`. No 2026 republication exists. Of the 36,701 sections of 2026, 36,553 have a
2025 polygon; the 148 new ones (224,000 people, sections split for 2026) are merged into the 2025 section of
their census district that lost the most people from 2025 to 2026 (the parent's loss is a median 0.97 of the
child's population). One 2025 section has no 2026 counterpart and draws no dots.

**Counts.** The 52 provincial birth-country tables already downloaded (`nacim_*`). Their JSON has names, not
codes, and ~20 section names repeat within a province, so the codes were fetched from the same tables with
`tip=AM` (one series per section, `geo_codes_nacim.parquet`) and matched on (table, name, total).

**Birth country (owner).** Born in Spain -> `seu.spanish`. 14 named countries -> origin mix. The section
remainders are split by INE census tables fetched for this: 68548 (151 cities x 60 birth countries) and 68525
(provinces x 102 countries), city first, else the rest of the province; the "Otros países de X" left in those
tables (73,000 people) by the UN DESA 2024 stock in European destinations. `crosswalk.csv` is now one row set per
birth country (214 countries, plus Spain and 'not identified').

**National totals (people after overlays, 18:45 build vs new).**

| Group | Before | After | Change | Why |
|---|---:|---:|---:|---|
| seu.spanish | 28,653,906 | 28,345,817 | -1.1% | naturalised and returnees born abroad leave the residual |
| seu.catalan | 2,589,914 | 2,626,467 | +1.4% | overlay share of a different residual |
| seu.galician | 738,888 | 698,422 | -5.5% | returnees born in Venezuela, Argentina, Cuba now by origin |
| seu.canarian | 960,674 | 924,661 | -3.7% | same (Venezuela-born) |
| mena.moroccan_arab | 1,317,152 | 1,319,156 | +0.2% | second-generation overlay target unchanged |
| eeu.romanian | 623,091 | 623,235 | 0.0% | |
| mix.mestizo_col | 583,174 | 620,061 | +6.3% | birth country includes naturalised Colombians |
| mix.moreno_ven / edn.blanco_ven | 384,351 / 288,931 | 415,474 / 310,473 | +8% | Venezuela-born, any nationality |
| edn.blanco_cub | 130,267 | 145,387 | +11.6% | Cuba-born |
| seu.italian_people | 322,028 | 297,303 | -7.7% | Italian citizens born in Argentina or Venezuela now by birth country |
| eeu.bulgarian | 101,196 | 87,092 | -13.9% | 2026 against 2022 |
| mix.mestizo_slv | 328 | 35,130 | | El Salvador now named (table 68525); was in the America remainder |
| eas.han.unspecified | 184,528 | 28,099 | -85% | China's current build splits Han into subgroups (total Han unchanged) |
| mena.amazigh_unspecified | 100,137 | 9,998 | -90% | Morocco's current mix |

The last two rows are not from the new source: `crosswalk.csv` was regenerated against the origin countries'
current builds, as `NOTES.md` prescribes. 13 of the 75 groups above 0.05% of the population are within 1%;
the rest move for the reasons in the table.

**Inside cities.** Dissimilarity across sections (D, group vs everyone else), source table vs the map's counts
after overlays (before: 0 inside every municipio):

| City | Morocco | Latin America | China | Romania |
|---|---|---|---|---|
| Madrid (2,462 sections) | 0.36 / 0.35 | 0.28 / 0.28 | 0.44 / 0.43 | 0.35 / 0.34 |
| Barcelona (1,068) | 0.37 / 0.33 | 0.16 / 0.16 | 0.32 / 0.31 | 0.30 / 0.25 |
| Valencia (588) | 0.29 / 0.27 | 0.19 / 0.20 | 0.30 / 0.30 | 0.29 / 0.28 |

Madrid by distrito, share of dots (source share by birth in brackets): Usera Chinese 6.5% (6.5% China-born);
Latin American 26-28% in Carabanchel, Usera, Puente de Vallecas and Villaverde (29-31%) against 10-11% in
Retiro and Chamartín (13%); Moroccan 2.9% in Villaverde, 2.8% in Villa de Vallecas, 1.9% in Centro. The
sections with the most Morocco-born residents are in Villa de Vallecas and Vicálvaro (Cañada Real, 25-27%);
Lavapiés (Embajadores) shows in Centro's 1.9% against Salamanca's 0.6%, but no Madrid section is a Moroccan
majority.
Barcelona: Ciutat Vella 6.0% Moroccan (3.9% Morocco-born, plus the second-generation overlay), Nou Barris 21%
Latin American.

## 4. Germany (step 6)

**Method.** The 1 km counts, units, rescaling and overlays are unchanged. `fine_placement` reads the 100 m
grids (already on disk), splits each km's 17 category counts over the km's 100 m cells by each category's 100 m
values (cells under 20 people pooled into the rest of the km; 1.30 M 100 m sub-units with 81.6% of people,
210,000 km rests) and expands them to leaves with the same crosswalk (7.6 M weight rows). After the overlays,
`refine_fine` places each km's groups by these weights. 82 M of the 84.4 M people are placed by their own group's
100 m weights; 2.6 M (groups the 100 m table has no pattern for, mostly overlay additions) fill the cells up to their
100 m population.

**Totals.** Unchanged by the method (total 84,522,080 against 84,522,476). Against the 18:45 build, 31 of the 57
groups above 0.05% are within 1%;
the others (Italian -2.5%, Syrian -1.6%, Turkish -1.0%, Punjabi +8%, Palestinian +16%) come from changes to the
origin builds and overlays made since 18:45: the 1 km stage is identical (counted population 84,408,541.617 and
unit ratios as before), while the second-generation overlay's target moved from 18,080,792 to 18,081,039.

**Inside cities.** Berlin box (50 x 40 km, EPSG:3035): 1,406 100 m cells have 10%+ Turkish citizens and hold 32%
of the box's Turkish citizens. With dots spread over each km's cells (the 1 km build), 15% of Turkish dots fall in
them; now 24% (cells under 20 people are pooled per km, and the `iac.turkish` leaf also comes from other
categories). D from dots is dominated by sampling noise at 100 m (1,513 Turkish dots in 40,000 cells), so D is
computed from counts over the 100 m sub-units (`refine_fine` output after overlays): fine table (source) | map now
| each km's counts spread evenly over its sub-units (= the 1 km build):

| City (sub-units) | Turkish | Polish | Syrian |
|---|---|---|---|
| Berlin (43,084) | 0.60 / 0.63 / 0.48 | 0.58 / 0.61 / 0.30 | 0.40 / 0.44 / 0.30 |
| Hamburg (27,685) | 0.61 / 0.64 / 0.42 | 0.68 / 0.70 / 0.35 | 0.47 / 0.49 / 0.32 |
| Munich (18,127) | 0.55 / 0.56 / 0.31 | 0.64 / 0.65 / 0.26 | 0.37 / 0.39 / 0.22 |
| Cologne (17,710) | 0.53 / 0.55 / 0.35 | 0.75 / 0.76 / 0.39 | 0.47 / 0.50 / 0.32 |
| Frankfurt (13,003) | 0.48 / 0.50 / 0.27 | 0.60 / 0.62 / 0.26 | 0.34 / 0.36 / 0.22 |

The map now matches the 100 m table; the small excess is the second-generation overlay adding people where each
origin already lives. Neukölln and Wedding were already distinct at 1 km; the gain is the block-level contrast
inside them (and Polish citizens, who cluster by block more than by km).

**Cost.** 316 s (117 s before), peak 7.1 GB (adapter: the 3.1 M-row 100 m table and the 21 M WorldPop
cells transformed to EPSG:3035; finish: 12.8 M placement rows, 10 s). Interim files +65 MB (stage_fine_*).
A `--from-stage` rebuild (the lead's) took 113 s.

## 5. Switzerland (step 8)

**Method.** STATPOP 2024 hectares by nationality group (owner): Swiss, EU/EFTA, other European, non-European,
not stated. Hectare values 1-3 are published as 3 (hectare sums: non-European nationals 502,951 against
433,721); they are read as 2, and each canton's group totals come from BFS px-x-0103010000_101 (canton x 200
nationalities, 2024, fetched for this; its grouping reproduces BB13-BB15 within 0.3%), so the rounding only
moves people inside a canton. The same table gives each canton's nationality mix within each group, so
Geneva's EU/EFTA nationals are mostly French and Portuguese, Ticino's Italian, Zurich's German. Units are 1 km
cells built from the hectares (labels path, rescaled per 10 km cell); dots are placed by hectare (127,700
hectares with 20+ people, 92% of people, plus the rest of each km).

**Totals (after overlays).** Swiss German +0.1%, German -1.3%, Portuguese +1.4%, French -1.3%, Albanian -1.4%,
Serb +1.2%, Turkish -1.5%, Ukrainian -0.3%, Polish -1.1%; Romand +8.7% and Swiss Italian +13.4% (Swiss nationals now include
naturalised residents, many in Romandie and Ticino; birthplace counted them as foreign-born); Italian -3.0%,
Spanish -31% (Spanish citizens 2024 against Spain-born 2021; the overlay target is reached only partly), Korean
-47%, Cape Verdean -47%, Japanese -26% (naturalised immigrants from origins the second-generation overlay does not
list stay Swiss: the cost of nationality). Han and Amazigh subgroups as in Spain (regenerated mixes).

**Inside cities** (STATPOP hectares vs dots; "uniform" = the people of each km spread evenly over its hectares,
which is what the 1 km grid gave):

D over hectare sub-units (hectares with 20+ people, rest of each km), computed from counts, not dots:
fine table (source, before overlays) | map counts after overlays | the same km totals spread evenly over the km's
hectares (= the 1 km build).

| City | Foreign-origin vs Swiss | Portuguese | Albanian |
|---|---|---|---|
| Zurich (6,249 sub-units) | 0.28 / 0.34 / 0.16 | 0.22 / 0.22 / 0.10 | 0.35 / 0.40 / 0.27 |
| Geneva (3,365) | 0.27 / 0.34 / 0.20 | 0.18 / 0.18 / 0.11 | 0.28 / 0.30 / 0.15 |
| Basel (2,747) | 0.28 / 0.35 / 0.21 | 0.22 / 0.24 / 0.15 | 0.33 / 0.36 / 0.20 |
| Lausanne (2,761) | 0.28 / 0.35 / 0.21 | 0.17 / 0.18 / 0.08 | 0.35 / 0.39 / 0.26 |

Single origins follow the source closely. "Foreign-origin" overshoots (0.34 against 0.28): the second-generation
overlay adds people of each origin where that origin already lives, and the Swiss residual then fills what is
left of each hectare, so mixed hectares come out a little more foreign than the nationality table says. Share of
foreign nationals living in hectares that are 50%+ foreign: Zurich source 29%, uniform within km 19%, dots 25%;
Geneva 48% / 39% / 42%; Basel 33% / 25% / 31%; Lausanne 44% / 35% / 36%.

## 6. What remains

- **ESP returnees.** People born in Venezuela, Argentina, Cuba, Uruguay, France, Switzerland and Germany include
  several hundred thousand children of Spanish emigrants who came back; with birth country they take the origin's
  mix (owner decision). Galician -5.5% and Canarian -3.7% come from this. `diaspora_overrides.csv` rows
  (destination ESP) with a returnee share per origin would fix it; INE's table 68525 has nationality x birth country
  by province (Spanish nationals born in Venezuela: available), which gives an upper bound.
- **ESP 2026 seccionado.** The 2025 polygons are used; when www.ine.es answers, swap in the 2026 file and drop the
  parent merge (`units_and_parent`).
- **CHE nationality vs birthplace.** Nationality loses naturalised immigrants from origins without a
  second-generation row. Birthplace would be a small switch (hectares BB27-BB29; px-x-0103010000_425 for canton x
  country of birth). `taxonomy/overlays/second_generation.csv` CHE rows still say "CURRENT SOURCE counts foreign-born
  only (Census 2021 grid ...)": the note is stale (the numbers are fine).
- **DEU migration background.** The second generation and naturalised Germans are placed at 1 km by the overlay,
  then by their group's 100 m pattern. Berlin LOR (542 Planungsräume) and other cities' tables with migration
  background would place them by their own pattern (an overlay project; daten.berlin.de refuses this client).
- **Core.** `refine_fine` could serve other countries with a finer placement table (ITA sections, NLD buurten) at
  no change to their counting units. The lead may want it in `DECISIONS.md`.
- **Disk.** `data/raw/esp/ine/` (543 MB, the Padrón 2022 tables) is no longer read by the adapter (its parsed
  cache stays in `data/interim/ESP/padron_nacionalidad_2022.parquet`). Not deleted.
- Site tiles and `pipeline.webdata` / `validate` were not run here (the lead's ship script does that).
