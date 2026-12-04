# City detail, implementation C: Hungary, Lithuania, Serbia, Croatia, Slovenia; NUTS 3 mixes for Greece, Portugal, Malta, Austria

Date: 4 December 2026. Plan: `audit_europe2_africa.md` (ranks 1, 2, 6, 7, 8, 9, 13, 14, 16 and the
Malta row). Not committed. The Netherlands, Denmark, Norway, Finland, Ghana and South Africa were done
by another agent and are not touched here.

## 1. Summary

| Country | Before | After | Inside cities / regions | Build s (before -> after), peak RSS |
|---|---|---|---|---|
| HUN | 20 counties from 106 constituencies (adults), GREG homelands inside | KSH WBS003: 174 járás + 23 Budapest districts as units, **3,154 settlements** by refine_fine | D across settlements (census / map / járás spread evenly): Germans 0.42 / 0.42 / 0.36, Slovaks 0.63 / 0.64 / 0.56, Roma 0.51 / 0.45 / 0.35 | 9 -> 35, 1.0 GB |
| LTU | national targets (Tier 4) | census 2021: 60 municipalities raked to the 2025 register targets; **553 elderships** by refine_fine (Vilnius county with 7 groups) | Vilnius, 21 elderships: Polish D 0.16 (census 0.18; model 0.57) | 7 -> 26, 1.2 GB |
| SRB | national targets (Tier 4) | census 2022: 146 municipalities + Belgrade + Niš; **Belgrade's 17 and Niš's 5 city municipalities** by refine_fine | Belgrade Roma D 0.34 (census 0.29; 0.11 with city municipalities as units) | 27 -> 46, 1.5 GB |
| HRV | national targets (Tier 4) | census 2021: 555 towns / municipalities + Zagreb; **Zagreb's 17 city districts** by refine_fine | Zagreb D (census / map): Serbs 0.17 / 0.18, Roma 0.54 / 0.54 | 8 -> 33, 1.5 GB |
| SVN | national targets (Tier 4) | same targets over **212 municipalities**, IPF seeded by immigrants per origin group (SiStat 05E4030S) | Jesenice 11% Serb, Ljubljana 7%, Lendava 12% Hungarian | 6 -> 22, 1.4 GB |
| GRC | Tier 4 model (EPR + UN DESA stock, GREG) | **new grid adapter**: 1 km census grid, foreign-born by **NUTS 3 country of birth**, Greece-born natives by the model's local composition | section 3.7 | 8.6 -> 58, 4.1 GB |
| PRT | 1 km grid, national foreign-citizen mix | 1 km grid, **NUTS 3 foreign-citizen mix** (25 regions) | D of each origin's regional distribution vs census: Cape Verdeans 0.36 -> 0.06, English 0.52 -> 0.21 | 13 -> 56, 2.3 GB |
| MLT | national targets (Tier 4) | same targets placed on the **1 km census grid** by place of birth; targets **updated to end 2025** (Eurostat citizenship classes, Jobsplus Dec 2025 worker floors) | Maltese share of dots: Gozo 34 -> 67%, Sliema 39%; Indians 8.8k -> 23.0k, Nepalis 3.2k -> 13.9k, Filipinos 8.6k -> 13.0k | 4 -> 16, 1.1 GB |
| AUT | 1 km grid; Vienna buckets, rest-of-Austria national mix | Vienna buckets split by **Vienna's own** table; the **34 other NUTS 3** by their own country of birth | D vs census, regional: Germans 0.16 -> 0.03, Slovaks 0.22 -> 0.06, Turks 0.14 -> 0.04 | 14 -> 51, 1.7 GB |

"Build s" is the `seconds` the build reports (wall time without waiting for the lock); peak RSS is
the build process tree, sampled every 2 s. All builds: `flock /tmp/worlddots-build.lock python3 -m
pipeline.world build <ISO3> --jobs 1`, one at a time. `pytest tests/` passes (21).

## 2. Core changes (small, backwards compatible)

- **`pipeline/finesplit.py`: `polygon_fine_labels(iso3, geoms, max_km)`** (new function). Rasterises
  sub-unit polygons on the WorldPop cells and fills unlabelled cells from the nearest labelled cell,
  for adapters that pass `fine_labels` / `fine_counts` to `refine_fine` from polygons (HUN, LTU, SRB,
  HRV). Nothing existing changed.
- **`pipeline/nuts3mix.py`** (new module, about 170 lines): reads the Eurostat census 2021 NUTS 3
  tables (`cens_21cob_r3`, `cens_21ctz_r3`), assigns 1 km grid cells to NUTS 3 by centre
  (`sjoin_nearest`), splits each region's EU-born and non-EU-born grid counts into countries by IPF
  (seed = the region's table blended 2% with the national mix; rows = the region's grid totals;
  columns = a national table), turns country shares into leaf mixes, writes per-origin crosswalk blocks
  `<CC>|C|<ISO3>` (as BEL does) and expands cells to (cell, group) rows with the usual pooling of rows
  under 0.1 people per 10 km cell. Used by PRT, AUT and GRC.
- `build.py`, `units.py`, `overlay.py`, `resolve.py`, `origin.py`: not edited.
- New raw data: `data/raw/eurostat_fine/NUTS_RG_01M_2021_4326_LEVL_3_EL_PT_AT_MT_BE.gpkg` (1 MB, the
  GISCO NUTS 2021 level-3 file cut to five countries; the 28 MB original was deleted), Zagreb city
  districts (`data/raw/hrv/fine/zagreb_gc/`, data.zagreb.hr), `data/raw/mlt/census_grid_2021_MT_birthplace.csv`
  (extracted from the Eurostat grid already on disk).

### 2.1 A pattern worth knowing: overlay additions and refine_fine

refine_fine places every group by its own fine weights. Where the minorities overlay multiplies a
census group (Roma: HUN x3.5, SRB x4.5, HRV x2) and takes the people from the majority in proportion
to its counts, the added Roma go to the Roma settlements while the Hungarians / Serbs they replaced
stay where the majority lives: Roma villages swell. In HUN, settlements with 50%+ census Roma were
drawn with 1.49x their census population. The adapters therefore pass **anticipated** weights for
the other groups: in each unit, the overlay's expected additions (computed from the overlay's own
table: cited total minus census, scaled by the rows' place shares) are removed from the other groups'
weights in proportion to census Roma (`anticipate_roma` in HUN, SRB, HRV). Weights only; counts are
untouched. HUN after: 1.22x for 50%+ Roma settlements, 95th percentile of all settlements 1.08x.

The same mechanism is why Belgrade and Niš (SRB) and Zagreb (HRV) are **one counting unit each with
their city municipalities / districts as refine_fine sub-units**: with city municipalities as units,
the overlay spread Belgrade's added Roma (two thirds of its Roma) like Serbs, and Roma D across the 17
city municipalities was 0.11 against the census 0.29. Now 0.34 (the added Roma follow census Roma,
which is the overlay's own assumption at district level).

Note for the lead: a cleaner fix would be an option in the minorities overlay to take donors in
proportion to the group's own distribution (or to apply after refine_fine); `overlay.py` was not
touched.

### 2.2 A second pattern: the UN DESA floor disappears with an adapter

`overlay.second_generation` raises every origin to the UN DESA 2024 stock **only for countries
without `sources/<ISO3>/adapter.py`** (census countries get only Ukraine, Venezuela, Hong Kong and the
2026 refugee table). Giving LTU, SRB, HRV, SVN and MLT an adapter therefore removes additions the
model builds had: LTU 41,400 people, SRB 85,400, HRV 76,400, SVN 23,400, MLT 104,600 (UK-, Australia-
born ... that audit 4 had taken out of Malta's targets on purpose). These census and target figures
already count immigrants, so this is a correction, but it moves several small groups (section 3).

## 3. Countries

"Before" = `data/stats/<ISO3>.json` of the previous build (3 Dec, today's overlay code); "stage" =
`data/interim/<ISO3>/stage_counts.parquet` (before resolve and overlays). D = index of dissimilarity
of a group against everyone else across the sub-units. "Counts after overlays" are the refine_fine
output (resolve + overlays + refine_fine re-run from the saved stage without writing).

### 3.1 HUN (rank 1)

- **Source.** KSH census 2022 database, WBS003 (in hand from the audit): country, 20 counties, 197
  járás (Budapest's districts are járás 001-023), 3,177 settlement rows. BEG_* (all-questions
  belonging), BEG_NA, T. **Correction to the audit:** its national figures (Roma 419,273, Germans
  284,307) summed the settlement rows twice; the file gives Roma 209,909 and Germans 142,551, the same
  as table 1.1.6.2 used before.
- **Method.** Units = 174 járás + 23 Budapest districts (rescale group = county); fine = 3,154
  settlements (GISCO LAU 2024; Budapest = geoBoundaries kerületek, matched by Roman numeral).
  Suppressed cells (116 járás, ~8,000 settlement cells) recovered as parent minus published children,
  by population. No answer is now the published BEG_NA instead of a national-proportion split.
  Hungarian = T - 13 minorities - no answer (same rule as before; BEG_O stays Hungarian). GREG
  placement (D-020) is no longer used. Roma include Boyash: the taxonomy has no Boyash leaf, so MT_GIB
  (7,962 Boyash speakers) is not separated.
- **Totals.** Stage: every minority within ±0.4%, no answer +4.6% (published), Hungarians -0.6%.
  Final: Hungarians +0.3%, Roma 0.0% (overlay target 750,000), Germans -2.9%, Slovaks -21%, Croats
  -16%, Romanians -12%, Serbs -13%. The minorities fall in the final table only: `resolve` spreads the
  1.09 M non-answers over each unit's mix, and before the units were GREG homeland classes in which
  minorities were concentrated. Now each minority ends at census x (1 + ~11%). Intended.
- **Within units.** See table 1. Places, map % (census %): Méhkerék Romanian 70 (65), Hajós German 34
  (32), Pilisvörösvár German 19 (16), Tótkomlós Slovak 12 (12), Budapest VIII Roma 5.1 (2.4, overlay).
  Before (from dots), Budapest's Roma shares by district correlated 0.4 with the census; now 0.9.

### 3.2 LTU (rank 2)

- **Sources** (in hand): SDMX S3R778_GBS010301 (60 municipalities x 7 groups), _GBS010504 (105
  Vienna-county elderships x 7), _GBS010503 (60 ethnicities nationally) and the LT-Data eldership
  layer (558 polygons with Lithuanian / other).
- **Method.** Units = 60 municipalities. The census counts are raked (IPF) to `national_targets.csv`
  (register 1 Jan 2025, the map's cited totals: Ukrainians x4.4, Belarusians x2.1 against 2021),
  keeping municipal populations. "Other" (16,116) split by the national 60-ethnicity table (Jews,
  Tatars, Roma, Germans, Latvians ...). Inside municipalities, refine_fine by 553 populated elderships:
  Vilnius county with its 7-group table (two town elderships matched by population), elsewhere
  Lithuanians by NAC_LT and all others by NAC_OTH.
- **Totals.** Stage = targets. Final: Lithuanians +1.5%, Poles -0.9%, Russians -0.6%, Ukrainians
  -1.4%, Belarusians -2.4%; the model's English 0.18%, Norwegian 0.12%, Kazakh 0.14% are gone
  (UN DESA floor, section 2.2, and non-answers spread over homeland classes).
- **Within cities.** Vilnius Polish share by eldership 7.4% (Žvėrynas) to 25% (Naujoji Vilnia),
  census 7.3-26.4%. D across Vilnius's 21 elderships (counts after overlays / census): Poles 0.16 /
  0.18, Russians 0.12 / 0.13, Belarusians 0.18 / 0.18. From dots, the model build had Polish D 0.57
  and 11.5% Poles in Vilnius (census 15.4%); now 0.16 and 15.1%. Šalčininkai eldership 70% Polish,
  Visaginas 38% Russian, Klaipėda city 16% Russian.
- Not used yet: towns x 7 groups (no polygons), the 1 km grid with Lithuanian / other.

### 3.3 SRB (rank 8)

- **Source.** RZS 2022 Excel table 1 (in hand), all 168 LAU units matched by Latin name; national
  total 6,647,003 exactly. Goranci now `eeu.gorani` (before inside no-answer).
- **Method.** Units: 146 municipalities, Belgrade, Niš; Belgrade's 17 and Niš's 5 city municipalities
  as refine_fine sub-units with Roma anticipation (section 2.1; expected additions 77,700 in Belgrade,
  26,000 in Niš; city municipality populations stay within 0.92-1.03 of the census).
- **Totals.** Final vs model: Serbs +1.3%, Roma 0.0% (overlay), Hungarians -3.3%, Bosniaks +2.0%,
  Albanians +7.1%, Slovaks -7.7%, Croats -5.3%, Montenegrins -12.7%, Macedonians -29%, Germans -76%
  (census 2,573), Goranci 0 -> 8,656. Causes: the UN DESA floor (85,400 people in the model build) and
  non-answers (7.4%) now spread over municipal mixes. Census-consistent; intended.
- **Checks.** D across municipalities, dots (census): Hungarians 0.80 (0.79), Bosniaks 0.97 (0.97),
  Albanians 0.93 (0.93; model 0.86), Slovaks 0.80 (0.80), Roma 0.33 (0.36). Belgrade, counts after
  overlays (census): Roma 0.34 (0.29), Montenegrins 0.16 (0.17), Croats 0.17 (0.20), Russians 0.33
  (0.31); Niš Roma 0.42 (0.38). Kanjiža Hungarian 87% (83% of all; non-answers spread), Novi Pazar
  Bosniak 83% (80%), Preševo Albanian 94% (94%), Bački Petrovac Slovak 64% (61%).
- No settlement ethnicity table exists in the 2022 Excel set (settlement totals only).

### 3.4 HRV (rank 9)

- **Source.** DZS 2021 table 1 (in hand), which also has **Zagreb's 17 city districts** (the city
  itself has no row). District polygons fetched from data.zagreb.hr ("Gradske četvrti", RPJ_GC, 2025,
  open licence). Duplicate municipality names (Otok, Privlaka, Sveta Nedelja) matched by population.
- **Method.** Units: 555 towns / municipalities + Zagreb; Zagreb's districts as refine_fine sub-units
  (every other unit its own single sub-unit, so no border cell of a neighbour carries only a Zagreb
  label); Roma anticipation (~2,900 expected in Zagreb).
- **Totals.** Final vs model: Croats +1.5%, Serbs -4.8%, Bosniaks 0.0%, Roma 0.0% (overlay 35,000),
  Ukrainians -4.0%, Italians +14%, Albanians +15%, Slovenes -43%, Macedonians -39%, Germans -88%
  (census 3,034; model 25,500). UN DESA floor (76,400 people in the model build) and non-answer
  spread, as in SRB.
- **Zagreb.** D across districts, counts after overlays (census): Serbs 0.18 (0.17), Bosniaks 0.19
  (0.19), Roma 0.54 (0.54), Albanians 0.13 (0.13), Macedonians 0.17 (0.16). Roma 3.7% in Peščenica-
  Žitnjak (census 1.7%, overlay doubles Roma), 1.8% in Sesvete, 0.1% in the centre.

### 3.5 SVN (rank 16)

- Slovenia has no ethnicity count since 2002, so the national totals stay `national_targets.csv`;
  the gain is where groups live. IPF municipality x group (rows: GISCO LAU 2024 population; columns:
  targets), seeded by SiStat 05E4030S immigrants by origin group: ex-Yugoslav groups by immigrants
  from former Yugoslavia, Bulgarians/Romanians/Slovaks/Germans by EU-born, Ukrainians/Russians/Turks/
  English by other-Europe-born, Han by other-born, natives by native-born; Hungarians in the five
  bilingual Prekmurje municipalities and Italians in the four bilingual coastal ones (+ EU-born).
- Stage = targets. Final: Slovenes +1.4%, Serbs -0.7%, Bosniaks -0.4%, Croats -5.7%, Albanians +4.3%,
  Hungarians -5.2%, Italians -11.6%, Germans -75% (target 0.076%) - UN DESA floor (23,400) and
  non-answer spread.
- Result: Jesenice 11% Serb / 9% Bosniak, Velenje 10% / 8%, Ljubljana 7% / 6%, Lendava 12% Hungarian,
  Koper and Piran 3% Italian. All ex-Yugoslav groups share one pattern; this is modelled placement
  (basis `modelled`), stated in source.yaml.

### 3.6 Eurostat NUTS 3 mixes (rank 6): the helper

`pipeline.nuts3mix` (section 2). Choices: citizenship for PRT (as before: birth country would turn
~157,000 Angola-born and ~65,000 Mozambique-born retornados into Angolans and Mozambicans), country of
birth for AUT and GRC (as their national mixes). National country totals: PRT keeps migr_pop1ctz
2021; AUT uses the census NUTS 3 table itself (matches migr_pop3ctb within 2%, except Syria-born
62,400 against 52,300); GRC the census table. Each crosswalk now holds per-origin blocks (as BEL);
the old class rows are still written but unused. Regenerating the crosswalks pulled the current origin
mixes (Han split into subgroups, Spain's regional groups ...): those changes are reported separately.

### 3.7 GRC (rank 7)

- New grid adapter (`sources/GRC/`): the Eurostat 1 km grid (31,085 cells, 10.44 M), foreign-born split
  by each NUTS 3 region's census country-of-birth table (`pipeline.nuts3mix`), Greece-born split by the
  Tier 4 model's local composition rescaled to the EPR shares (NOTES.md has the method).
- National totals (dots, model build -> now): Greeks +3.0%, Roma, Macedonians, Pomaks within 5%;
  Albanians -14% (census 425,100 Albania-born against UN DESA 474,400), Pontic Greeks -23% (Georgia-
  and Russia-born by census), Turks -14%, Bulgarians -56% (census 36,500 against UN DESA 79,000),
  Romanians -45%, Syrians -58% and Iraqis -71% (the census counted few; the 2026 UNHCR rows for
  Afghans, Syrians and Ukrainians still apply: the second-generation overlay added 37,000), Punjabi
  +177% and Bengali +295% (census 34,700 Pakistan-born and 16,700 Bangladesh-born; the UN stock had few).
  The UN DESA floor no longer applies (section 2.2): the census is the newer, direct source.
- Regional distribution vs the census table (D across 52 NUTS 3, model -> now): Albanians 0.21 ->
  0.04, Bulgarians 0.38 -> 0.13, Romanians 0.27 -> 0.14, Pakistanis (Punjabi) 0.45 -> 0.16, Georgians
  0.49 -> 0.11 (Thessaloniki 12 -> 42%, census 41%), Bangladeshis 0.69 -> 0.11 (Ileia, the Manolada
  strawberry fields, 2 -> 21%, census 27%).
- Thrace: Rhodope Turks 10%, Roma 7%, Albanians 2.3 -> 0.2% (the model spread Albanians everywhere).
  Not fixed: the model puts Pomaks almost nowhere in Xanthi (0.5%; the Xanthi mountain villages are
  Pomak) and Turks at 1.7% there. The native split is the model's, so this needs a GREG/minorities fix.
- ELSTAT A02 (citizenship by regional unit) is on disk but not used (country of birth is the closer
  match to the overrides). Build 58 s (model 8.6 s), peak RSS 4.1 GB.

### 3.8 PRT (rank 14)

- 25 NUTS 3 regions, foreign citizens per region (cens_21ctz_r3), IPF to the national migr_pop1ctz.
- Final vs 3 Dec: Portuguese +0.1%, Pardo Brazilians -0.3%, White Brazilians +0.1%, Cape Verdeans
  -3.2%, English -1.0%, Ukrainians -1.4%, Romanians +1.1%, Hindi +2.2%, Bengali -1.1%. Larger moves
  come from the mix refresh, computed with the old class rows before vs after regeneration: Han -86%,
  Spanish -48%, Germans +24%, Italians -9%, Ovimbundu -17%; dropping the class-level tail cut lowers
  other non-EU groups by ~4%.
- Regional distribution vs the census citizenship table (D across 25 NUTS 3, before -> after): Cape
  Verdeans 0.36 -> 0.06 (Lisbon AML 47 -> 79%, census 81%), English 0.52 -> 0.21 (Algarve 7 -> 29%,
  census 49% of UK citizens; part of the English leaf comes from other origins), Ukrainians 0.23 ->
  0.12, South Asians 0.24 -> 0.14, Brazilians 0.08 -> 0.08 (already spread like the foreign-born).
- INE (freguesia nationality) is still unreachable (TLS reset / 403).

### 3.9 MLT

- New grid adapter keeping `national_targets.csv`: the Eurostat grid's 408 Maltese cells (extracted
  from the grid zip on disk), IPF cell x group seeded by birthplace (Maltese <- born in Malta + 15% of
  the foreign-born as returnees; EU citizens <- EU-born; all others <- born outside the EU).
- First build (2021 targets): Maltese 76.5% (target 76.6%; model build 62.2%), English 8.0% -> 0
  (UN DESA floor, section 2.2). Maltese share of dots: Gozo 34 -> 76%, Sliema / St Julian's / Gżira /
  Msida 78 -> 60%, St Paul's Bay 66 -> 49%, Żejtun / Marsaskala / Birżebbuġa 61 -> 82%.
- Not used: the two NUTS 3 (Malta, Gozo) citizenship mixes; NSO locality tables are unreachable.
- End-2025 update (coordinator review): the targets were 2021 shares, so the build's rescale to the
  end-2025 population (588,254) spread the post-2021 growth (nearly all foreign workers) evenly: the
  Maltese came out at 450,600 and Indians 8,800, Filipinos 8,600, Nepalis 3,200. `groups()` now sets
  the classes to end 2025 (Maltese citizens 68.9%; foreigners EU : non-EU = 45,771 : 123,167, Eurostat
  migr_pop1ctz MT 1 Jan 2025) and floors each foreign group at its Jobsplus December 2025
  employed-worker count (top 10 TCN and EU nationalities, `sources/MLT/floors_2025.csv`); other foreign
  groups scale with their class. Result (dots): Indians 23,026, Nepalis 13,894, Filipinos 12,997,
  Pakistanis 3,046, Bangladeshis 1,984, Maltese 399,354. Workers only, so these are still lower bounds
  (no dependants). second_generation / refugees_2026 rows were not used: those overlays only raise
  and take from every other group of a unit, so they would not correct the inflated Maltese.
  NSO tables by citizenship (nso.gov.mt) returned HTTP 403.

### 3.10 AUT (rank 13)

- Outside Vienna: 34 NUTS 3 country-of-birth tables. Vienna: Zählbezirk buckets as before, each bucket
  now split by Vienna's own census table (needed: 64% of Poland-born live in Vienna; with national
  bucket mixes in Vienna and true mixes elsewhere, Poles fell 26% in a first dry run).
- Final vs 3 Dec: every group of 30,000+ within ±2.4% except Ukrainians +5.1% and Macedonians -6.2%.
- Regional distribution vs census (D across 35 NUTS 3, before -> after): Germans 0.16 -> 0.03
  (Salzburg 4.6 -> 6.9%, census 7.0%), Turks 0.14 -> 0.04 (Rheintal-Bodensee 4.2 -> 8.3%, census
  8.9%), Slovaks 0.22 -> 0.06 (Nordburgenland 0.9 -> 8.0%, census 7.8%), Hungarians 0.14 -> 0.05,
  Romanians 0.20 -> 0.05, Bosniaks 0.20 -> 0.05 (Vienna 39 -> 27%, census 27%).

## 4. Incident

While the HRV build waited for the lock, a GRC adapter dry run of mine (Tier 4 model + cells, about
3 GB, outside the lock) pushed the machine over 15 GB together with a running CHN build (10 GB), and
the kernel killed that CHN build (pid 27588, 01:58 UTC). Its owner re-ran it afterwards (I saw a CHN
retry in the queue). From then on all my heavy dry runs and checks ran under the build lock.

## 5. What remains

- **HUN:** Boyash leaf (MT_GIB / MT_GIR would split Romani and Boyash speakers); BEG_O ("other",
  incl. immigrants) is still inside the Hungarian residual.
- **LTU:** towns x 7 groups need town polygons; the 1 km Lithuanian / other grid could refine inside
  elderships (values < 10 are published as 9).
- **SRB / HRV:** no settlement-level ethnicity tables; settlement totals could be R weights only.
- **SVN:** a municipal ethnicity table does not exist; placement is modelled from immigrants.
- **GRC:** municipal citizenship (ELSTAT) not found; ELSTAT A02 by regional unit is in hand. Pomaks
  and Turks in Xanthi are far too few in the model's native split (section 3.7).
- **PRT, MLT:** INE / NSO direct tables still unreachable. MLT: dependants of foreign workers are
  missing (Jobsplus floors count workers only); NSO citizenship by locality would replace both.
- **AUT:** Graz districts, municipal country of birth.
- **BEL Wallonia:** the NUTS 3 helper can replace the single Walloon IPF row by 17 arrondissements
  (not done: BEL is not in this assignment).
- **Overlay (lead):** donor proportionality in the minorities overlay (section 2.1).

## 6. Files

- New: `pipeline/nuts3mix.py`; `sources/{LTU,SRB,HRV,SVN,MLT}/adapter.py` (+ `crosswalk.csv` for LTU,
  SRB, HRV; `source.yaml` for all five); `sources/GRC/` (adapter.py, crosswalk.csv, source.yaml,
  NOTES.md); this report.
- Changed: `pipeline/finesplit.py` (one function added); `sources/HUN/{adapter.py,crosswalk.csv,
  source.yaml,NOTES.md}`; `sources/{PRT,AUT}/{adapter.py,crosswalk.csv,source.yaml,NOTES.md}`;
  NOTES.md of LTU, SRB, HRV, SVN, MLT; `sources/MLT/floors_2025.csv` (new).
- Build outputs: `data/stats`, `data/dots`, `data/interim` for the nine countries.
- New raw data (not committed): `data/raw/eurostat_fine/NUTS_RG_01M_2021_4326_LEVL_3_EL_PT_AT_MT_BE.gpkg`,
  `data/raw/hrv/fine/zagreb_gc/`, `data/raw/mlt/census_grid_2021_MT_birthplace.csv`,
  `data/raw/mlt/{top-10-tcn-dec-2025.xlsx,top-10-eu-dec-2025.xlsx,eurostat_migr_pop1ctz_MT.csv}`.
