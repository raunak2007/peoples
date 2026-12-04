# City detail, implementation D: Netherlands, Denmark, Norway, Finland, Ghana, South Africa

Date: 4 December 2026. Implementer: Claude. Plan: `audit_europe2_africa.md` (sections 2, 3.3, 3.9, 3.10, 4.1, 4.2). Not committed.
Hungary, Lithuania, Serbia, Croatia, Slovenia and the NUTS 3 fallback are another agent's and were not touched.

## 1. Summary

| Country | Before | After | Method | Inside-city check (source / before / now) | Build s, peak RSS |
|---|---|---|---|---|---|
| NLD | PC4 (4,067) | dots placed by CBS **buurt** (14,269); Amsterdam, Den Haag, Rotterdam, Utrecht by their own buurt herkomst tables (7-12 groups) | R (refine_fine) | Amsterdam Moroccan D 0.44 / 0.38 / 0.43, Turkish 0.39 / 0.32 / 0.35; buurt share corr 0.89-1.00 (PC4 only 0.44-0.94) | 72, 3.3 GB |
| DNK | kommune; Copenhagen 400 roder | every other kommune placed by **parish** (2,040), KMSTA001 herkomst | R | Aarhus non-Western D 0.38 / 0 / 0.37, Gellerup 54% (source maximum 56.9%); Odense 0.31 / 0 / 0.30 | 34, 1.9 GB |
| NOR | kommune; Oslo bydeler | **Bergen 8, Trondheim 4, Stavanger 9 bydeler** by citizenship | B (finesplit) | Bergen Polish D 0.13 / 0 / 0.12, corr 0.999 | 44, 1.6 GB |
| FIN | kunta; Helsinki 147 osa-alueet | **Espoo 88 pienalueet, Vantaa 61 tilastoalueet** by mother tongue | B | Espoo Swedish speakers D 0.21 / 0 / 0.21; other language 0.29 / 0 / 0.29 | 43, 1.5 GB |
| GHA | DHS 2022, 87 ADM2 + 15 "rest of region" units | **PHC 2021 census, 261 districts** (260 polygons), 8 groupings + nationality | A (new adapter) | district share corr with the census: Mande 0.25 -> 1.00, Ga-Dangme 0.68 -> 1.00, Akan 0.90 -> 1.00 | 44, 1.9 GB |
| ZAF | Census 2011 wards | **Census 2022 municipal population group**, 2011 ward x language pattern inside | B (refresh) | municipal totals = Census 2022 exactly; ward pattern kept (corr 0.995-1.000 with 2011 inside metros); Johannesburg white 12.3 -> 7.0% | 68, 2.0 GB |

- **National totals.** NLD, DNK, NOR and FIN keep their counts by construction (stage counts identical or within 0.05%); the final totals of all groups of 5-10k+ are within 1% except a few small groups that move by 1-3 dots of 100 people (resolve and overlay dot noise, as in `impl_a.md`). GHA and ZAF change on purpose: the census (GHA) and the newer census (ZAF) are better sources (3.5, 3.6).
- **Core changes: none.** `pipeline/` was not edited. The uncommitted changes there are other agents': `finesplit.polygon_fine_labels`, `relocate_cities.csv`, and during this session `build.refine_fine` (factorize instead of np.unique, same numbering, `*` rows) and `regions_lean.model_regions` (optional `ulab`). NLD and DNK were built before the refine_fine change; both changes are described as backwards compatible. Everything uses `refine_fine` (`fine_labels` / `fine_counts`) or `finesplit.disaggregate` as they are.
- Builds were run only as `flock /tmp/worlddots-build.lock python3 -m pipeline.world build <ISO3> --jobs 1`, one at a time. Peak RSS was measured by polling `/proc/<pid>/status` (VmRSS of the build processes). Times are the build's own `seconds` (stage 1-6 from scratch); the previous full builds took 16 s (DNK), 28-37 s (NOR), 26-31 s (FIN) per `impl_a.md`.
- Disk: 3.6 GB free at the end. New downloads 6 MB (below); interim `stage_fine_*` files add 62 MB (NLD 43 MB, DNK 18 MB).

## 2. Shared notes

- **R vs B.** R (placement after the overlays) was used where the fine units are small (NLD buurten, median 775 people; DNK parishes, about 2,800) and in NLD also because PC4s and buurten do not nest. B (fine units as counting units) was used where they are large and nest (NOR bydeler of 3-64k, FIN areas of 1-15k), matching how Oslo and Helsinki were done.
- **Weights for R.** Both R countries use the same formula: w[sub, leaf] = sum over source categories c of N_G[c] x(leaf | c) F[sub, k(c)] / F[G, k(c)], with G the coarse region the sub-unit belongs to (gemeente, kommune), N the adapter's own counts of c in G, x the crosswalk and k(c) the fine-table column that c follows. refine_fine normalises per (unit, leaf), so only the relative weights inside a unit matter; groups added by overlays fill each sub-unit up to its fine-table population share.
- **Helper files.** NLD and DNK adapters write `data/interim/<ISO3>/fine_subs.parquet` (sub-unit number -> buurt or parish code) so that checks can name the sub-units. The build does not read it.
- **Check scripts** (session scratchpad, not in the repo) rebuild the post-overlay counts by sub-unit from the saved stage with the same calls as `finish_country` (resolve, overlay, refine_fine), and the "before" placement as each unit's counts spread over its sub-units by grid population (what the build does without fine placement).

## 3. Countries

### 3.1 Netherlands (audit section 2)

**Fine data.**
- CBS Kerncijfers wijken en buurten 2026 (86358NED, already in `data/raw/nld/city/`): per buurt, herkomst Nederland / Europa / buiten Europa; 14,311 populated buurten. PDOK buurt polygons 2026.
- Amsterdam BBGA 2026 (downloaded by the audit): Moroccan, Turkish, Surinamese, other Africa, other Asia, other America & Oceania, Europe, none. All 518 CBS Amsterdam buurten match (`BU0363` + BBGA code).
- **New:** Den Haag, Rotterdam and Utrecht from their Swing viewers, with the BEL client unchanged (`sources/NLD/fetch_city.py`, imports `sources/BEL/fetch_city.py:Swing`). The variable tree is served at `viewer/api/tree/variable` (not under the workspace), which is how the cube codes were found:
  - Den Haag `denhaag.incijfers.nl`, cube `k_bevolking1`, "Herkomst twaalfdeling": NL, Europe MOE / GIPS / other, Turkey, Morocco, Suriname, Dutch Caribbean, Indonesia, other Africa, other Asia, America & Oceania. 114 buurten; 106 match CBS names, 8 by a hand table.
  - Rotterdam `onderzoek010.nl`, cube `bevolking_stand`, dimension `dc_herkomst11`: as Den Haag with one Europe column, plus **Cape Verde** and unknown. 91 of 93 rows match (the other two: "Onbekend" and a business park without CBS buurt).
  - Utrecht `utrecht.incijfers.nl`, cube `bevolking_herkomstlftd_1`, herkomst7: NL, Morocco, Turkey, Suriname + Caribbean, Europe, outside Europe, unknown. 111 buurten by code.
  - All 1 January 2026. City table totals are within 0.05% of the CBS buurt totals. Suppressed cells (`.`, `x`) are read as 2.

**Method (R, no core change).** `sources/NLD/adapter.py: fine_placement`.
- `fine_labels`: each WorldPop cell gets the buurt its centre falls in (`cells.rasterize_labels`); 14,268 of 14,269 populated buurten own a cell. 446,000 grid people sit in cells of unpopulated buurten; they get only overlay fill-ups and groups without buurt weight in their PC4.
- k(c) uses **CBS's own grouping** of each herkomstland category: Turkey, Indonesia, Morocco, Suriname, the Caribbean and all of Asia are "buiten Europa"; Belgium, Germany, Poland and the "other Europe" members (incl. the former USSR and Yugoslavia) are "Europa". The four cities use their columns; European codes that may fall in more than one Den Haag column (former Yugoslavia, USSR, Ukraine, Russia, the other-Europe remainder) use the city's Europe total. Unknown herkomstland follows population.
- 26,000 people (categories with no people in their column in a gemeente) are placed by buurt population.

**Checks.**
- Stage counts identical. Final totals: 67 of 68 groups of 10,000+ within 1% (`aun.tagalog` +200 people). These differences are not from this change: `people` in the stats is computed before refine_fine; they come from upstream overlay files changed since the baseline build (`relocate_cities.csv` was edited at 01:25).
- D across buurten of 500+ people, for leaves with 80%+ of their people in the column's categories, from post-overlay counts (source / PC4 placement / now), and correlation of buurt shares with the source (now; PC4 placement):

| City | Group | Share | D source / before / now | corr now (before) |
|---|---|---|---|---|
| Amsterdam (392 buurten) | Moroccan | 8.5% | 0.44 / 0.38 / 0.43 | 0.998 (0.80) |
| | Turkish | 5.1% | 0.39 / 0.32 / 0.35 | 0.990 (0.85) |
| | Surinamese | 6.6% | 0.35 / 0.32 / 0.35 | 0.995 (0.92) |
| | other Africa | 5.5% | 0.29 / 0.24 / 0.29 | 0.991 (0.70) |
| | other Asia | 10.7% | 0.13 / 0.09 / 0.13 | 0.967 (0.44) |
| | Europe | 17.3% | 0.19 / 0.14 / 0.18 | 0.988 (0.66) |
| Den Haag (104) | Turkish | 8.1% | 0.45 / 0.37 / 0.42 | 0.994 (0.94) |
| | Moroccan | 5.8% | 0.42 / 0.37 / 0.42 | 0.994 (0.89) |
| | MOE (Poles, Bulgarians, Romanians) | 7.2% | 0.33 / 0.18 / 0.22 | 0.888 (0.82) |
| Rotterdam (74) | Moroccan | 7.1% | 0.32 / 0.29 / 0.32 | 0.994 (0.85) |
| | Cape Verdean | 2.2% | 0.28 / 0.16 / 0.20 | 0.926 (0.81) |
| Utrecht (101) | Moroccan | 8.6% | 0.42 / 0.36 / 0.42 | 0.998 (0.76) |
| Almere (157) | outside Europe | 42.7% | 0.20 / 0.13 / 0.20 | 0.993 (0.72) |
| Tilburg (158) | outside Europe | 22.2% | 0.31 / 0.23 / 0.31 | 0.998 (0.80) |
| Enschede (59) | Europe | 11.5% | 0.14 / 0.10 / 0.13 | 0.980 (0.77) |

  Where "now" stays below the source (Den Haag MOE, Rotterdam Cape Verdeans), the leaves also come from categories the city column does not hold alone: MOE weights apply only to Polish, Bulgarian, Romanian, Hungarian and Czechoslovak origin, while the Den Haag Europe column covers the rest; Cape Verdeans share leaves with Portugal-born people.
- **Cost.** 72 s; peak 3.3 GB. 8.1 M placement rows, refine_fine 4.6 s.

### 3.2 Denmark (audit 3.3)

**Data.** KMSTA001 (1 January 2026, sogn x herkomst x church membership; in hand) and the DAGI parish polygons from the GeoInfo ArcGIS mirror (`data/raw/dnk/fine/dagi_sogne_2026.gpkg`, downloaded by the audit; invalid polygons made valid).

**Method (R).** `sources/DNK/adapter.py: fine_placement`.
- Herkomst columns: Danish origin; immigrants from Western / non-Western countries; descendants from Western / non-Western countries. FOLK1C has the kommune counts by country **and** herkomst (immigrant / descendant), so each country's immigrants follow the parish's immigrants of its DST group, and its descendants the descendants. The Danish-origin residual follows Danish origin.
- Each parish belongs to the kommune of its representative point (parishes cross kommune lines in places; refine_fine's grid-population share handles the cells).
- Copenhagen keeps its 400 roder (finer than its parishes): its cells get no parish label, so its placement is unchanged. 2,040 parishes outside Copenhagen carry weights.
- Why R and not B: parishes would be units of a few hundred to a few thousand people, where the second-generation cap binds (see `impl_bel.md`, Dutch -2.4%).

**Checks.** Stage counts and final totals identical (all 44 groups of 5,000+ at 0.00%). Parish shares (parishes of 500+) of non-Western immigrants and descendants, against KMSTA001:

| Kommune | Parishes | Source range | Map range | D source / before / now | corr |
|---|---|---|---|---|---|
| Aarhus | 51 | 1.9-56.9% | 2.1-54.3% | 0.380 / 0 / 0.371 | 1.000 |
| Odense | 33 | 2.1-61.7% | 2.5-59.4% | 0.314 / 0 / 0.302 | 0.994 |
| Aalborg | 49 | 0.8-18.1% | 1.0-16.7% | 0.293 / 0 / 0.288 | 1.000 |
| Esbjerg | 29 | 2.2-26.9% | 2.1-24.8% | 0.320 / 0 / 0.312 | 1.000 |
| Frederiksberg | 9 | 7.0-22.7% | 7.2-21.3% | 0.197 / 0 / 0.181 | 0.999 |

Western immigrants and descendants follow the same pattern (Aarhus D 0.156 / 0.157). Highest in Aarhus: Gellerup 54%, Ravnsbjerg 44%, Tilst 35%. Cost: 34 s, 1.9 GB; 3.7 M placement rows.

### 3.3 Norway (audit 3.9)

**Data.** SSB 11366 (citizenship by bydel, 1 January 2026; downloaded by the audit). **New:** grunnkrets polygons for Bergen (363), Trondheim (468) and Stavanger (247) from Kartverket's WFS (`sources/NOR/fetch_city.py`); every grunnkrets is in the KLASS bydel correspondence already on disk.

**Method (B, as Oslo).** `sources/NOR/adapter.py: city_bydeler`. Each source category gets the chain `C<own citizenship>|<SSB world region>|FOR`: its own citizens where the kommune has at least 50 of them, else its world region's citizens (`country_groups.csv` ssb_world_region), else all foreign citizens. The residual Norwegians follow Norwegian citizens (`C000|REST`, so Oslo keeps its REST column). People with an unknown bydel (..99) are left out of the shares.

**Checks.** Stage totals within 0.02%; final totals within 1% for 50 of 51 groups of 5,000+ (Tagalog +300 people). Grid population per bydel within 3% of 11366. Bydel shares against the citizenship table:

| City | Group | D citizens / before / now | corr |
|---|---|---|---|
| Bergen (8) | Polish | 0.132 / 0 / 0.123 | 0.999 |
| | Lithuanian | 0.141 / 0 / 0.148 | 0.999 |
| | Ukrainian | 0.163 / 0 / 0.140 | 0.987 |
| Trondheim (4) | Polish | 0.092 / 0 / 0.085 | 0.999 |
| Stavanger (9) | Polish | 0.079 / 0 / 0.076 | 0.998 (Finnøy 6.3%, citizens 4.9%) |

Somali and Eritrean origins have few non-naturalised citizens in these cities (below 50), so they follow Africa-born citizens and match their own citizens poorly (corr 0.02-0.35). That is the limit of citizenship as a proxy. Cost: 44 s, 1.6 GB.

### 3.4 Finland (audit 3.10)

**Data.** Aluesarjat 004p (mother tongue by area, 31 Dec 2025; in hand) and the HSY seutukartta 2021 polygons (downloaded by the audit). Espoo's 004p areas are pienalueet (88), Vantaa's tilastoalueet (61); every code matches an HSY `kokotun`. Kauniainen has only its total, so it stays one unit (10,000 people).

**Method (B, as Helsinki).** `sources/FIN/adapter.py: capital_fine`. Finnish- and Sámi-speaking Finns follow Finnish+Sámi speakers, Finland Swedes and Sweden-background people follow Swedish speakers, all other backgrounds follow other mother tongues. The "Muut" rows (no area: 5,672 Espoo, 6,210 Vantaa) are left out of the shares.

**Checks.** Stage totals within 0.05%; final totals within 1% for 20 of 25 groups of 5,000+. The other five move by 100-370 people: Estonian +1.0%, Vietnamese -1.3%, Hindi +1.6%, German +3.6%, Tagalog -3.7%. This is resolve and overlay dot noise on 149 more units. Area shares (areas of 300+):

| City | Test | D source / before / now | Range source / map | corr |
|---|---|---|---|---|
| Espoo (77) | Finland Swedes vs Swedish speakers | 0.210 / 0 / 0.209 | 2-34% / 2-34% | 1.000 |
| | foreign background vs other mother tongue | 0.290 / 0 / 0.288 | 5-56% / 5-57% | 1.000 |
| Vantaa (53) | Finland Swedes | 0.176 / 0 / 0.177 | 1-16% / 1-17% | 1.000 |
| | foreign background | 0.253 / 0 / 0.251 | 5-58% / 5-59% | 0.999 |

Cost: 43 s, 1.5 GB.

### 3.5 Ghana (audit 4.1): census adapter replaces the DHS units

**Data.** PHC 2021 StatsBank tables downloaded by the audit: major ethnic group of Ghanaians and nationality, by the 261 districts (all ages, both sexes). The language-of-literacy table is not used (3.7).

**Method (A).** `sources/GHA/adapter.py`, rewritten.
- **Units.** The 260 geoBoundaries ADM2 districts. 239 census districts match by normalised name and 22 by a hand table. Guan District (created in 2021 out of Biakoye) has no polygon and is counted with Biakoye. Sub-metro rows are dropped, since they sum to their metropolis.
- **Ghanaians.** The eight groupings + "other" keep the DHS adapter's codes and crosswalk rows: Akan sub-groups from the 2000 census, the Mole-Dagbani / Gurma / Grusi / Mande / Ga-Dangme splits, and the "within:" regions.
- **Naturalised Ghanaians** (53,000; no ethnicity question) go to `unk.unspecified`, resolved like "other".
- **Foreign nationals** (294,000) are new (`F|<ISO3>` rows, generated by `python3 sources/GHA/adapter.py crosswalk`):
  - the seven named ECOWAS countries take their origin mix (Togo: Ewe, Kabye; Burkina Faso: Mossi; Nigeria: Hausa, Yoruba, Igbo);
  - the residual groups (other ECOWAS, other Africa, America, Asia, Europe, Oceania) take the UN DESA 2024 stock mix of those countries in Ghana.
- **Counts and placement.** Each district's census mix is multiplied by its 2025 grid population. Multi-leaf codes are split over districts and leaves with the DHS module's step 6 (homeland 90% / population 10%, IPF to the crosswalk shares); that loop is copied into the adapter, so `sources/_dhs/` is unchanged. Inside districts, `model_regions` places people by GREG homelands (D-020) as before.
- **DHS terms.** The DHS microdata are no longer read by the build. They were read once, through the old adapter, to make the "before" district table below. Only district aggregates were written, to the session scratchpad.

**National totals (intended change; the census is the better source).**

| Grouping | DHS build | Census build | PHC 2021 (share of Ghanaians) |
|---|---|---|---|
| Akan | 44.7% | 46.2% | 45.7% |
| Mole-Dagbani | 18.3 | 18.5 | 18.5 |
| Ewe | 12.9 | 12.9 | 12.8 |
| Ga-Dangme | 7.9 | 7.0 | 7.1 |
| Gurma | 6.6 | 6.4 | 6.4 |
| Guan | 3.3 | 3.3 | 3.2 |
| Grusi | 3.5 | 2.7 | 2.7 |
| Mande | 2.8 | 2.1 | 2.0 |
| foreign nationals | 0.0 | 0.9 | (1.0 of all residents) |

The build's shares sit about 1.8% above the census shares of Ghanaians because "other" and the naturalised are resolved into the stated groups. By leaf:
- Akan sub-groups +3 to +4%;
- Ga and Dangme -11%;
- Grusi groups (Gurunsi, Sisaala) -23%;
- Mande groups (Bissa, Dyula, other Mande) -25%;
- Mole-Dagbani leaves +1%.

New groups: Hausa 35k, Mossi 30k, Yoruba 23k, Fula 17k, Igbo 15k, and others.

**Inside regions (district level, stage counts; before = the DHS build redone from the old adapter).**

| Region | Group | Districts | Census range | D census / DHS / now | corr DHS -> now |
|---|---|---|---|---|---|
| Greater Accra | Ga-Dangme | 29 | 9-94% | 0.33 / 0.22 / 0.31 | 0.36 -> 1.00 |
| Greater Accra | Akan | 29 | 2-63% | 0.23 / 0.16 / 0.24 | 0.46 -> 1.00 |
| Ashanti | Mole-Dagbani | 43 | 2-37% | 0.26 / 0.03 / 0.26 | 0.00 -> 1.00 |
| Ashanti | Ewe | 43 | 0-25% | 0.31 / 0.02 / 0.31 | 0.01 -> 1.00 |
| Northern | Mole-Dagbani | 16 | 1-98% | 0.62 / 0.50 / 0.60 | 0.72 -> 1.00 |
| Upper East | Grusi | 15 | 0-90% | 0.87 / 0.66 / 0.87 | 0.61 -> 1.00 |
| Bono East | Gurma | 11 | 2-44% | 0.41 / 0.59 / 0.40 | 0.25 -> 1.00 |
| Volta | Ewe | 18 | 78-98% | 0.34 / 0.36 / 0.26 | 0.18 -> 0.93 |

Over all districts, the correlation with the census rises:

| Grouping | DHS build | Census build |
|---|---|---|
| Mande | 0.25 | 1.00 |
| Guan | 0.67 | 1.00 |
| Ga-Dangme | 0.68 | 1.00 |
| Grusi | 0.79 | 1.00 |
| Gurma | 0.83 | 1.00 |
| Akan | 0.90 | 1.00 |
| Mole-Dagbani | 0.90 | 1.00 |
| Ewe | 0.94 | 1.00 |

Volta Ewe stays below 1 because the Togolese (Ewe) and the resolved "other" add to the census pattern.

Cost: 44 s, 1.9 GB.

### 3.6 South Africa (audit 4.2)

**Data.** Stats SA dissemination API table downloaded by the audit: population group by local municipality, Census 2022 and 2011 (213 municipalities; the codes match the 2016 ward parents exactly).

**Method (B, refresh).** `sources/ZAF/adapter.py: refresh_2022`. The 2011 ward x (group | first language) IPF cells stay as they are. In each municipality, each group's cells are scaled so that the group's total equals Census 2022. So the 2011 ward and language pattern of each group is kept inside its municipality, while the municipal totals are 2022. A group with 2022 people in a municipality where 2011 had none follows the wards' 2011 population and the national language mix. Units, rescale groups (local municipality) and crosswalk are unchanged.

**Checks.**
- The adapter's municipal group counts equal Census 2022 (largest difference 5e-10 people). National shares:

| Population group | Census 2011 (wards) | Build now | Census 2022 |
|---|---|---|---|
| Black African | 79.2% | 81.5% | 81.5% |
| Coloured | 8.9 | 8.2 | 8.2 |
| Indian or Asian | 2.5 | 2.7 | 2.7 |
| White | 8.9 | 7.3 | 7.3 |
| Other | 0.5 | 0.4 | 0.4 |

- Language within each group is almost unchanged: White Afrikaans 57.5 -> 56.9%; the shift comes from where each group grew.
- Final totals (intended): Afrikaner -20%, white English -18%, Coloured -10.5%, Indian +11%, Xhosa / Tswana / Sotho / Ndebele +4 to +5%, Pedi +3%, Zulu +1%. The migrant groups added by resolve and overlays (Shona, Chewa, Somali, Han) are unchanged within 1-2%. Total people -0.003%.
- Metros, group share 2011 -> now (Census 2022 equal to now), and the correlation of ward shares with 2011 inside the metro:

| Metro (wards) | White | Coloured | Indian or Asian | ward corr |
|---|---|---|---|---|
| Cape Town (116) | 15.7 -> 16.2% | 42.4 -> 35.1% | 1.4 -> 1.6% | 0.998-0.999 |
| Johannesburg (135) | 12.3 -> 7.0% | 5.6 -> 4.8% | 4.9 -> 3.5% | 0.995-0.997 |
| eThekwini (110) | 6.6 -> 6.0% | 2.5 -> 2.5% | 16.5 -> 19.7% | 0.998-1.000 |
| Tshwane (107) | 20.1 -> 13.4% | 2.0 -> 1.8% | 1.8 -> 1.7% | 0.997-1.000 |
| Nelson Mandela Bay (60) | 14.4 -> 15.7% | 23.6 -> 19.2% | 1.1 -> 1.2% | 0.999-1.000 |

- Limits. This is a refresh in time, not finer geography. Movement between wards since 2011 (for example the white share of individual Johannesburg suburbs) is only captured as a municipal total.
- Cost: 68 s, peak 2.0 GB.

## 4. Files

- **Changed.**
  - `sources/NLD/adapter.py` (fine placement) and `sources/NLD/source.yaml` / `NOTES.md`.
  - `sources/DNK/adapter.py` (fine placement) and `source.yaml` / `NOTES.md`.
  - `sources/NOR/adapter.py` (three cities) and `source.yaml` / `NOTES.md`.
  - `sources/FIN/adapter.py` (Espoo, Vantaa) and `source.yaml` / `NOTES.md`.
  - `sources/GHA/adapter.py` (new census adapter), `crosswalk.csv` (+ nationality rows, ethnic rows unchanged), `source.yaml`, `NOTES.md`.
  - `sources/ZAF/adapter.py` (2022 refresh) and `source.yaml` / `NOTES.md`.
- **New.** `sources/NLD/fetch_city.py`, `sources/NOR/fetch_city.py`, this report.
- **New raw data (not committed).**
  - `data/raw/nld/fine/{denhaag,rotterdam,utrecht}_herkomst_buurt.csv.gz` (12 KB);
  - `data/raw/nor/fine/grunnkretser_{4601,5001,1103}_2026.geojson` (5.9 MB).
- **Build outputs.** `data/stats`, `data/dots` and `data/interim` for the six countries. Tiles, `pipeline.webdata` and `validate` were not run. `site/sources.json` and `docs/compositions.csv` still name the GHA DHS source until the lead's ship script regenerates them.

## 5. What remains

- **NLD.**
  - Every Dutch buurt outside the four cities has only three herkomst groups. CBS 85640NED/85458NED with a buurt dimension does not exist; the other G40 cities' Swing viewers could be searched the same way.
  - Den Haag's European columns could be fully used with a CBS country-to-MOE/GIPS list.
- **DNK.** The parish table has no origin country. Copenhagen could use parishes inside roder where roder are larger than parishes (rarely).
- **NOR.**
  - Citizenship is a weak proxy for groups that naturalise (Somali, Eritrean).
  - SSB has no bydel table by country background; a request to SSB or Bergen kommune would fix it.
- **FIN.** Tampere and Turku: no reachable area table (Eurostat grid fallback, other agent).
- **GHA.**
  - Akan sub-groups are placed by region only. The PHC literacy-language table (Asante Twi, Fante, Akuapem Twi, Nzema by district; downloaded) could localise them.
  - Volume 3C's region-level detailed ethnicity would replace the 2000-census Akan shares.
- **ZAF.** 2011 sub-places (census2011.adrianfrith.com, about 22k page requests; owner decision) or DataFirst SAL (login).

## 6. Short summary

- **Netherlands.** Dots are placed by buurt inside every PC4 (CBS herkomst, with CBS's grouping that counts Turkey outside Europe). The four largest cities use their own buurt tables (7-12 origin groups), including the newly fetched Den Haag, Rotterdam and Utrecht tables. Amsterdam Moroccan D 0.43 against 0.44 in the source. Totals unchanged.
- **Denmark.** Every kommune is placed by parish from KMSTA001 herkomst (Gellerup 54% non-Western); Copenhagen keeps its roder. Totals unchanged.
- **Norway.** Bergen, Trondheim and Stavanger are split into bydeler by citizenship. **Finland.** Espoo and Vantaa are split into 88 + 61 areas by mother tongue. Both reproduce their source's D.
- **Ghana.** The census adapter (261 districts, 8 groupings, nationality) replaces the DHS units. District correlation with the census is now 1.00 (0.25-0.94 before), national shares match PHC 2021, and foreign nationals appear (Nigerians, Togolese, Burkinabè).
- **South Africa.** Municipal totals are now Census 2022 population group, with the 2011 ward and language pattern inside each municipality.
