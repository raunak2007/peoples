# City detail, implementation F: Peru, Ecuador, Russia, Morocco (Ukraine not done)

Date: 4 December 2026. Plan: `audit_americas_mena.md`, ranks 4–8. Colombia, Mexico and Chile were done by
another agent and are not touched here. Owner's goal: "uncoarsify everything". Nothing is committed.

## 1. Summary

| Country | Before | After | Units | National totals | Within-city check | Build |
|---|---|---|---|---|---|---|
| PER | Tier 4 model (2025 national shares on GREG) + relocate circles | INEI 2017 P25 by district, raked to the 2025 national shares and 2025 departmental shares | 1,873 districts (Lima 43) | targets met (Quechua 16.6% vs 16.7% implied, Afro 5.85 vs 5.87, Aymara 1.96 vs 1.95) | Quechua by Lima district: corr 0.998 with the 2017 census, D 0.23 (census 0.21), Miraflores 1.3% to Pachacamac 16.6% (before: one value for all of Lima) | 44 s |
| ECU | Tier 4 model (2022 national shares) | INEC 2010 composition by census sector, on the 2022 sectors, raked to the 2022 national shares | 52,946 sectors, rescaled per parroquia | all large groups within 1% of the previous build (mestizo −0.4, Afro +0.6, white +0.6) | Guayaquil Afro + mulato: D 0.23 across 6,276 sectors (2010 census 0.31), corr 0.96; Quito indigenous D 0.43 (0.49) | 87 s |
| RUS | VPN-2021 by federal subject (83), GREG inside | the same census by municipality, Moscow and St Petersburg municipal district, and city district | 2,798 (Moscow 146, St Petersburg 109, 266 city districts) | before resolve within 0.4%; after resolve Russians +0.7%, minorities −1 to −10% (Komi −20%), see 3.3 | Moscow Central Asians D 0.26 (census 0.23), Caucasus peoples 0.13 (0.13); Kazan Tatars 43.5–50.1% by district (census 44.8–51.1%) | 439 s, 4.0 GB |
| MAR | Tier 4 model + regional relocate circles | HCP 2014 languages by commune and arrondissement, scaled to the 2024 national and regional rates | 1,525 (1,504 communes + 21 provincial pools) | targets met (Shilha 14.20, Central Atlas 7.40, Riffian 3.20); 9 of 10 regional rates within 1.4 points (Béni Mellal-Khénifra Tachelhit 11.2 vs 14.4) | Casablanca Amazigh 8.5–21.2% by arrondissement, D 0.098 (2014: 0.097); Marrakech 1.5–18.0%, D 0.149 (0.159), corr 1.00 | 27 s |
| UKR | 2001 census by oblast | unchanged | – | – | – | – |

- **New module** `pipeline/rake.py` (no existing module changed): grid population per polygon, IPF
  (`rake`, `rake_margins` with extra regional margins, `rake_to_final` which anticipates what the
  second-generation overlay will take for Venezuelans), UN DESA migrant leaves (`migrant_counts`) and a
  chunked placement of small migrant rows (`place_chunks`).
- **No core changes.** `pipeline/overlay.py`, `resolve.py`, `origin.py`, `build.py`, `finesplit.py` and
  `gridlabels.py` were not edited (`build.py`, `finesplit.py` and `regions_lean.py` show diffs from other agents).
- **Overlay tables edited** (rows removed, bytes otherwise unchanged): the four PER rows of
  `relocate_cities.csv` and the ten MAR rows of `relocate_rest.csv`. Reasons in 3.1 and 3.4.
- **Builds**: only `flock /tmp/worlddots-build.lock python3 -m pipeline.world build <ISO3> --jobs 1`, one at a
  time. Disk stayed above 3 GB free.

## 2. Method shared by the three formerly modelled countries

Peru, Ecuador and Morocco had no adapter: the Tier 4 model spread `national_targets.csv` over GREG
homelands. Each now has an adapter that:

1. takes a finer census's composition per small unit (2017 district, 2010 sector, 2014 commune);
2. rakes (IPF) the unit × category table so the national totals equal `national_targets.csv` (the newest
   census), with each unit's 2025 grid population as its row total — which is what `build.rescale` scales
   each unit to, so the totals survive rescaling (Morocco: linear scaling of the shares instead of IPF,
   and 2014 populations scaled per province as unit totals, see 3.4);
3. adds regional margins where the newest census publishes them (Peru 2025 departments, Morocco 2024
   regions);
4. handles immigrants explicitly. For adapter countries the second-generation overlay only tops up the
   post-census origins (Venezuela, Ukraine, Hong Kong) to the UN DESA stock, while for modelled countries
   it floored every origin. So the adapters add the other origins themselves (`migrant_counts`, each
   origin's built mix), and the rake leaves room for the Venezuelans the overlay will add.

Pitfall found on the way: if an adapter puts even a few thousand people in a Venezuelan leaf
(`edn.blanco_ven`, `mix.moreno_ven` from another origin's mix), the overlay places all 1.6 M Venezuelans
where those few live (its "pooled" distribution), which put 85% Venezuelans in Miraflores.
`migrant_counts` therefore leaves out leaves the overlay will top up.

## 3. Countries

### 3.1 Peru

**Data.** INEI Censos Nacionales 2017 (Redatam CPV2017DI, fetched in the audit): P25 ethnic
self-identification (12+) and P11 mother tongue (3+) by district. Boundaries: OCHA COD-AB Peru ADM3 (IGN
2020, CC BY-IGO, 1,873 polygons, ubigeo pcodes; fetched from HDX, simplified to 20 m). Names match the
census after fixing Redatam's UTF-8-as-Latin-1 text; Mazamari and Pangoa share one polygon, Hualla = Huaya,
San Pedro de Laraos = Laraos. All 1,874 census districts are placed.

**Categories.** Quechua, Aymara, Afro-Peruvian, white, mestizo, Nikkei, Tusán as before. "Amazonian native"
and "other indigenous people" are one rake category; inside each district they are named by the district's
Amazonian mother tongues (Asháninka, Awajún, Shipibo-Konibo, Shawi, Matsigenka, Kichwa, Achuar, Kukama,
Tikuna, Wampis, Yine, Yanesha, Kakataibo, Kandozi, Yagua, Secoya, Matsés). This replaces the targets'
four-leaf split, so `ind.other_amazonian` falls from 287k to 24k and named peoples appear where they live
(Shawi 34k, Matsigenka 22k, Achuar 20k ...).

**Totals.** National: `national_targets.csv` (2025 census). Departmental: the same 2025 publication lists
the five departments with the most indigenous (Puno 16.2%, Lima 13.7%, Cusco 13.6%, Ayacucho 8.6%,
Arequipa 6.3%) and Afro-Peruvian people (Piura 21.6, La Libertad 15.3, Lima 13.3, Cajamarca 12.1,
Lambayeque 10.4). These are raking margins. The map now meets them within 0.3 points (before, from 2017
shares alone: Lima 16.6% of indigenous and 27.3% of Afro-Peruvians).

Final shares (after overlays), against the targets' implied share (target / (1 − no response)):

| Group | Target implied | Before | After |
|---|---:|---:|---:|
| Mestizo | 60.03 | 58.79 | 59.47 |
| Quechua | 16.66 | 17.03 | 16.59 |
| White (Peruvian) | 8.69 | 7.93 | 7.91 |
| Afro-Peruvian | 5.87 | 5.88 | 5.85 |
| Aymara | 1.95 | 2.00 | 1.96 |
| Amazonian and other peoples | 1.54 | 1.61 | 1.55 |

Mestizo and white are under the target for the same reason as before (white converts to European origins,
the Nikkei overlay). Small migrant groups move by 20–45% (e.g. `mix.mestizo_arg` 25.6k → 14k): they now
equal the UN DESA stock times the origin mix; the model's fit had added them twice.

**Overlays.** The four PER rows of `relocate_cities.csv` (Quechua and Aymara into 30 km around Lima and
12 km around Arequipa, from 2017 department estimates; Aymara 15% was a stated guess) were removed: in a
first build they still moved 411k Quechua into Lima, against the district census. The Afro-Peruvian rows of
`relocate_rest2.csv` (2025 departmental shares) stay; they now move 334 people because the rake meets them.

**Within Lima** (43 districts of Lima province, final counts per district):

| Group | Map share | 2017 census (12+) | corr with census | D map / census | Range map / census |
|---|---:|---:|---:|---:|---|
| Quechua | 7.8% | 16.3% | 0.998 | 0.23 / 0.21 | 1.3–16.6% / 3.2–31.4% |
| White | 10.7% | 7.2% | 0.993 | 0.17 / 0.16 | 7.0–34.7% / 4.3–29.9% |
| Afro-Peruvian | 2.3% | 2.8% | 0.960 | 0.10 / 0.08 | |
| Aymara | 0.4% | 0.7% | 0.987 | 0.20 / 0.21 | |

Lowest Quechua: Miraflores and San Isidro 1.3%, Barranco and San Borja 2.2%; highest Pachacamac 16.6%,
Lurigancho 14.3%, Ate 14.1%, Cieneguilla 13.4%. Before, every Lima district had the same mix. Lima's
Quechua level falls from 16% to 8% because the 2025 census puts only 13.7% of the indigenous in the Lima
department.

**Not done.** Venezuelans (1.6 M) are placed by the overlay over urban cells nationally: 42% land in Lima
province (6.3% of its people), probably too few; there is no district source.

### 3.2 Ecuador

**Data.** INEC census 2010 person records aggregated by manzana (audit download) and INEC's 2022
anonymised sector polygons (52,946 sectors with 2022 population). P17 codes were not documented in the
audit: taken from the INEC 2010 dictionary (IHSN catalog 4403, variable P17: 1 Awa, 2 Achuar, 3 Chachi …
33 Puruhá, 34 Kañari, 35 Saraguro …), and checked against known 2010 totals (Shuar 79,709, Puruhá 136,141).

**Units and composition.** Sectors are the units, parroquia the rescale group. 36,531 of the 40,640 2010
sectors have a 2022 namesake; 2022 sectors without one (a third of 2022 people: renumbered or split)
take, in order, the zona's 2010 sectors that have no 2022 namesake (0.40 M), the zona (1.72 M), the
parroquia's unmatched sectors (3.42 M), the parroquia (0.04 M), the canton (0.08 M), the province (0.05 M);
11.2 M people sit in sectors with their own 2010 data.

**Totals.** Raked per parroquia to the 2022 shares. Largest groups against the previous build: mestizo
−0.4%, montubio 0.0, Afro-Ecuadorian +0.6, white +0.6, mulato +0.7, all indigenous +0.3. The indigenous split
now follows the 2010 pueblo table instead of the model's proportional guess: Kichwa of the Amazon 67k →
200k, Shuar +49%, Chachi ×3.5, Kayambi −69%, Saraguro −48%; `ind.other` 41k appears (code 88). Venezuelan
groups +7–9% (the overlay now tops them up to the full UN DESA stock, 488k). The Afro relocate rows
(`relocate_rest2.csv`, 2022 canton shares) now move 15.5k instead of 234k.

**Within cities** (final counts by 2022 sector against the 2010 sector table):

| City (sectors) | Group | Map share | 2010 | D map / 2010 | corr (matched sectors) |
|---|---|---:|---:|---|---:|
| Guayaquil (6,276) | Afro + negro + mulato | 6.9% | 10.8% | 0.23 / 0.31 | 0.96 |
| Guayaquil | Afro + negro | 4.5% | 7.0% | 0.26 / 0.36 | 0.96 |
| Quito (4,647) | indigenous | 5.3% | 4.1% | 0.43 / 0.49 | 0.98 |
| Quito | white | 2.3% | 7.1% | 0.29 / 0.31 | 0.97 |
| Esmeraldas (432) | Afro + mulato | 43.5% | 56.4% | 0.22 / 0.27 | 0.94 |

D is lower than 2010 because sectors without their own 2010 data take a zona or parroquia mix. Levels follow
2022 (Afro 4.8% and white 2.2% nationally, against 7.2% and 10.5% in 2010). Before, D was 0 inside every
model class.

### 3.3 Russia

**Source and check against Rosstat.** VPN-2020 (census day 2021) volume 5 municipal tables, compiled one
page per subject by pop-stat.mashke.org from the regional Rosstat sites (all unreachable here). The audit's
flattened copy had lost the row hierarchy, so the 80 pages were re-fetched (1 s apart) keeping each row's
level from the HTML markup (subject; municipal raion/okrug/urban okrug; settlement; town; city district;
village), with the SHA-256 of every page. The municipal rows of each subject sum to the subject exactly.

Spot-check against official figures:
- **All 83 subjects** (not only 10): total population and "stated nationality" equal Rosstat's own volume 5
  table 1 (`Tom5_tab1_VPN-2020.xlsx`, the file behind the current build) exactly, 83 of 83 (e.g. Moscow
  13,010,112 / 10,059,391; Tatarstan 4,004,809 / 3,903,367; Dagestan 3,182,054; Chechnya 1,510,824;
  Yakutia 995,686; St Petersburg 5,601,911). The three largest nationalities per subject are within 0.0–0.6%
  of table 1 (Moscow Russians 9,077,136 vs 9,074,375; Bashkortostan Bashkirs 1,269,806 vs 1,268,806;
  Dagestan Avars 957,165 vs 956,831): the compilation counts people who gave two nationalities under both.
- **Two cities from regional statistics offices** (cited on Wikipedia): Makhachkala total 623,254 equal,
  Avars 148,466 vs 148,244, Kumyks 94,633 vs 94,470, Lezgins 97,959 vs 97,814 (Dagestanstat); Kazan Tatars
  609,921 vs 608.5k, Russians 584,746 vs 584.2k (Tatarstanstat).

Each unit's nationality columns are scaled to its stated total (removing the double count). The compilation
has only top-level nationalities, so each is split into its census sub-groups (Kryashens and Siberian Tatars
in Tatars, Andi peoples in Avars, Cossacks and Pomors in Russians …) with the subject's own table 1 shares;
the crosswalk is unchanged.

**Polygons.** Overpass (all public instances) was unreachable or broken from here, so OSM boundaries come
from Kontur Boundaries RU 2023-06-28 (ODbL; HDX), keeping OSM admin levels 6, 8 (Moscow and St Petersburg
only) and 9, simplified to ~20 m (40 MB; the 155 MB archive was deleted after extraction).
- Municipal rows (2,341) are matched by normalised name inside their subject (Kontur gives the subject by
  position): 2,311 to OSM level 6; the rest to geoBoundaries ADM2 (2017, transliterated names) minus the
  area already used, plus a few manual pairs (Petrozavodsk, Prionezhsky and Kingisepp have only Finnish
  names in geoBoundaries; Sirius is pooled with Sochi, Gremyachinsk with Gubakha). Three small okrugs
  (Krasnobrodsky, Kudymkar, Kimry; 83k people) found no polygon and are handed to a neighbour.
- Moscow: all 146 districts and New Moscow poseleniya (OSM level 8). St Petersburg: 109 of 111 municipal
  okrugs, towns and poselki; Kronstadt and okrug No. 75 stay in the city's rest unit (107k).
- City districts: 266 districts in 58 cities (Kazan 7, Ufa 7, Novosibirsk 10, Nizhny Novgorod 8, Samara 9,
  Makhachkala 3 …; OSM level 9 inside the city's okrug). Where they do not cover the okrug, the rest of the
  okrug keeps okrug minus districts (26 rest units). Chelyabinsk, Magnitogorsk, Bratsk, Nazran and
  Tolyatti's Komsomolsky district have no level-9 polygons and stay whole.
- 2,798 units in all, rescale group = federal subject (D-014). GREG is no longer used inside Russia.

**Totals.** Before resolve, every group equals the subject build within 0.4% (Ukrainians +1.3%, Germans
+1.8%, Poles +5%: the double-count correction is proportional, while those nationalities are the second
answer more often). After resolve and overlays the national totals move: Russians +0.7%, Tatars −3.1%,
Bashkirs −2.5%, Chuvash −3.7%, Armenians −7.1%, Ukrainians −9.8%, Kazakhs −8.8%, Azerbaijanis −7.1%,
Udmurts −7.4%, Komi −20%; Chechens, Avars, Uzbeks, Tajiks, Kyrgyz, Ingush, Kabardians, Ossetians within 1%.
This is intended: resolve spreads the 16.4 M people who stated no nationality over their unit's stated mix.
They are concentrated in big Russian-majority cities (Moscow 23%, Syktyvkar, Vorkuta …), so fewer of them
now become minority people than when the whole subject's mix was used. Total 144,435,072 (grid).
A first build rescaled per municipality instead of per subject; that moved the same groups by up to 10%
before resolve (the grid and the census disagree by more than 15% in 1,061 units), so it was discarded.

**Within cities** (final counts by unit against the census rows; share of people who stated a nationality):

| City | Group | Map | Census | D map / census | Range map / census |
|---|---|---:|---:|---|---|
| Moscow (146) | Uzbeks + Tajiks + Kyrgyz | 1.80% | 0.69% | 0.26 / 0.23 | 0.2–7.4% / 0.2–2.5% |
| Moscow | Caucasus peoples (12) | 1.75% | 1.69% | 0.13 / 0.13 | 0.4–6.3% / 0.4–5.3% |
| Moscow | Azerbaijanis | 0.38% | 0.37% | 0.21 / 0.20 | |
| Moscow | Tatars | 0.89% | 0.85% | 0.14 / 0.11 | |
| Kazan (7) | Tatars (all sub-groups) | 48.3% | 49.0% | 0.025 / 0.027 | 43.5–50.1% / 44.8–51.1% |

Central Asians are higher than the census because the second-generation overlay raises Uzbeks, Tajiks and
Kyrgyz to the UN DESA migrant stock (as before, nationally unchanged); it adds them where each group already
lives, so the pattern holds: the highest shares are New Moscow's Novofedorovskoye and Shcherbinka, Strogino,
Moskvorechye-Saburovo, Rogovskoye, Sokolniki; the lowest Donskoye, Khoroshevskoye, Danilovskoye. Before, Moscow
was one GREG class with one mix. Kazan's districts follow the census: Vakhitovsky (centre) lowest, Kirovsky
and Privolzhsky highest; the contrast is small in Kazan itself.

**Cost.** 439 s (268 s before), peak RSS 4.0 GB (rasterising 2,798 polygons on the 432,000-column grid).

### 3.4 Morocco

**Source.** HCP, RGPH 2014 "Indicateurs communaux – Individus": for each commune and arrondissement
(1,538 leaf rows), the share of the population using each local language (Tachelhit, Tamazight, Tarifit,
Hassania; non-exclusive, rows above 100% scaled down). Tachelhit → `mena.shilha`, Tamazight →
`mena.central_atlas_amazigh`, Tarifit → `mena.riffian`, Hassania → `mena.sahrawi`, the rest
`mena.moroccan_arab`. Language stands for identity, as in the previous national targets (caveat in NOTES).

**Polygons.** OSM communes and arrondissements from Kontur Boundaries (HDX, 2023-06-28, ODbL), level 9;
provinces at level 5. Provinces matched by name (74 of 75), communes by name inside their province
(1,504 of 1,538). The 34 unmatched communes are pooled per province (the province polygon minus the
matched communes, 21 pools): 1,525 units. Each province is a `rescale_group` (D-014), so the 2014
pattern inside a province is kept and only the province total follows the grid (rescale ratio p5–p95
0.999–1.001).

**Totals.** OSM arrondissement polygons do not follow HCP's (Marrakech-Médina holds 120k people in
2014 but 16k grid people inside its OSM polygon), so the unit totals are the 2014 populations scaled to
the province's 2025 grid population, not the grid inside each polygon. Each Amazigh variety's (and
Hassania's) commune shares are then scaled **linearly**, Arabic being the residual:

- inside the regions where RGPH 2024 publishes a rate (Tachelhit: Souss-Massa 63.2%, Guelmim-Oued Noun
  48.1%, Drâa-Tafilalet 25.8%, Marrakech-Safi 24.5%, Béni Mellal-Khénifra 14.4%; Tamazight:
  Drâa-Tafilalet 46.2%, Béni Mellal-Khénifra 27.4%, Fès-Meknès 10.3%; Tarifit: Oriental 31.1%,
  Tanger-Tétouan-Al Hoceima 7.8%), one factor per region meets that rate;
- one factor for the rest of the country meets the national share in `national_targets.csv`; a unit's
  shares are capped at 100%, and what the cap removes is given to the rest of the country.

A first version used IPF (`rake_margins`) with the regional rates as margins. IPF keeps odds ratios, so the
decrease from 2014 to 2024 in Marrakech-Safi was taken almost entirely out of the mixed city units:
Marrakech's arrondissements fell from 15–20% Tachelhit to 4–6% while rural Haouz communes stayed near
95%. Linear scaling keeps the 2014 ratios between communes.

Foreigners: RGPH 2024 counts 148,152 (0.4%); the UN DESA 2024 origins (92k) are scaled to that total and
spread like the population (`place_chunks`). The southern provinces mapped as Western Sahara (ESH) have no
cells in Morocco's grid and get no counts (unchanged).

**Results** (build 27 s, 382,543 dots, 0 errors). National totals equal the targets: Moroccan Arab 74.40%,
Shilha 14.20, Central Atlas 7.40, Riffian 3.20, Sahrawi 0.40 (all within 0.1% of the previous build,
which already followed `national_targets.csv`). Regional rates, map vs RGPH 2024:

| Group | Region | Map | 2024 |
|---|---|---|---|
| Shilha | Souss-Massa | 62.9 | 63.2 |
| Shilha | Guelmim-Oued Noun | 47.8 | 48.1 |
| Shilha | Drâa-Tafilalet | 24.4 | 25.8 |
| Shilha | Marrakech-Safi | 24.4 | 24.5 |
| Shilha | Béni Mellal-Khénifra | **11.2** | 14.4 |
| Central Atlas | Drâa-Tafilalet | 46.0 | 46.2 |
| Central Atlas | Béni Mellal-Khénifra | 27.1 | 27.4 |
| Central Atlas | Fès-Meknès | 10.3 | 10.3 |
| Riffian | Oriental | 30.7 | 31.1 |
| Riffian | Tanger-Tétouan-Al Hoceima | 7.8 | 7.8 |

Béni Mellal-Khénifra misses its Tachelhit rate because 2014 counted few Tachelhit speakers there (the
2024 figure probably reflects a change in how Azilal's speakers named their variety); the communes that
have them reach the 100% cap, and the shortfall goes to the rest of the country.

**Within-city check** (Amazigh = the three varieties; D = dissimilarity index Amazigh vs the rest across
the city's units; "2014" = the census by the same units):

| City | Units | Amazigh map | 2014 | Range map | Range 2014 | corr | D map | D 2014 |
|---|---|---|---|---|---|---|---|---|
| Casablanca | 16 arrondissements | 11.9% | 11.1% | 8.5–21.2 | 7.9–19.7 | 1.00 | 0.098 | 0.097 |
| Marrakech (+ inner communes) | 19 | 14.0% | 17.4% | 1.5–18.0 | 1.7–22.3 | 1.00 | 0.149 | 0.159 |
| Agadir (Agadir-Ida-Outanane) | 13 | 61.3% | 65.6% | 52.0–93.1 | 55.5–99.8 | 1.00 | 0.274 | 0.313 |
| Rabat | 5 | 12.9% | 11.8% | 4.4–15.4 | 4.1–14.1 | 1.00 | 0.062 | 0.062 |
| Tanger (Tanger-Assilah) | 12 | 6.6% | 8.9% | 0.5–7.5 | 0.5–10.4 | 0.99 | 0.077 | 0.049 |

Casablanca: Sidi Othmane and Moulay Rachid lowest (8.5–8.7%), Al-Fida 15.8% and Mechouar 21.2% highest,
as in 2014. Marrakech: Gueliz 12.7%, Médina 9.7%, Sidi Youssef Ben Ali 16.2%; the city's level is
lower than in 2014 because Marrakech-Safi's 2024 rate (24.5%) is below what 2014 gives the region, and
linear scaling lowers every unit of the region by the same factor. Before, every city had the single
mix of the GREG homeland polygon under it, moved only by the regional circles.

**`relocate_rest.csv` Moroccan rows (10, removed).** They were the Tier 4 model's only sub-national
information: circles over Souss-Massa, Guelmim-Oued Noun, Drâa-Tafilalet, Marrakech-Safi, Béni
Mellal-Khénifra, Fès-Meknès, Oriental and Tanger-Tétouan-Al Hoceima asking for the same RGPH 2024 regional
rates. The adapter now meets those rates through the scaling above, and the commune data place the
speakers inside each region. Relocate is self-limiting (it moves only `wants − have_in`), so with the
rates already met the rows would mostly do nothing; where a circle does not coincide with the region
(circles are round, regions are not; Béni Mellal-Khénifra is short) they would pull speakers from all
over the country towards the circle centre, against the commune pattern. Hence removed; the original rows
are in git history.

### 3.5 Ukraine: not done

The 2001 raion table (pop-stat, ~1,380 rows, 65 nationality columns) is on disk, but it is not cheap:
pre-2020 raions and cities of oblast significance need polygons (geoBoundaries UKR ADM2 is a 2006 set of 495
units with English names, the census rows are Ukrainian names of raions *and* city councils that overlap
them), a second crosswalk for the 65 columns, and Crimea. The data are pre-war (2001); since 2014 and
especially 2022 the composition and the population of occupied and front-line raions have changed
beyond what a 2001 split inside the 2026 regional scaling can represent. Left as is.

## 4. Notes for the lead

1. **`pipeline/rake.py`** is new and could serve other modelled countries with an old district census and
   new national shares (BOL, GTM, ARG). `rake_to_final` assumes the overlay spreads post-census migrants
   like urban population, which is what it does when the country has none of their groups.
2. **Venezuelans in Peru and Ecuador** are placed by the second-generation overlay over all urban cells
   (42% of Peru's in Lima province). A cited city split (ENPOVE: most live in Lima-Callao) as `relocate`
   rows would fix it.
3. **Russia**: per-unit non-response spreading changes minority totals by up to −10% (Komi −20%), see 3.3.
   If the lead prefers the subject-wide spreading, `resolve` would need a group option (not changed here).
4. Overlay rows removed: PER (4, `relocate_cities.csv`), MAR (10, `relocate_rest.csv`). KGZ rows were
   removed from `relocate_cities.csv` by someone else at the same time.

## 5. Files

- New: `pipeline/rake.py`; `sources/PER/adapter.py`, `sources/PER/source.yaml`; `sources/ECU/adapter.py`,
  `sources/ECU/source.yaml`; `sources/MAR/adapter.py`, `sources/MAR/source.yaml`;
  `sources/RUS/municipal.py`; this report.
- Changed: `sources/RUS/adapter.py` (new `run()`, the subject model kept as `run_subjects()`), `NOTES.md` of
  PER, ECU, RUS, MAR; `sources/RUS/source.yaml`; `taxonomy/overlays/relocate_cities.csv` (PER rows),
  `taxonomy/overlays/relocate_rest.csv` (MAR rows).
- New raw data (not committed):
  - `data/raw/per/fine/cod/per_adm3_s20m.parquet` (+ `sha256.txt` of the HDX zip)
  - `data/raw/rus/fine/popstat_vpn2021_levels/` (80 pages with row levels, `sha256_html.txt`)
  - `data/raw/rus/fine/kontur/kontur_ru_sel.parquet` (OSM admin levels 4–9 needed, from Kontur Boundaries
    RU 2023-06-28; the 155 MB archive's SHA-256 in `sha256_kontur.txt`, archive deleted)
  - `data/raw/rus/fine/geo/adm2_simplified.geojson` (geoBoundaries RUS ADM2)
  - `data/raw/mar/fine/cod/k.gpkg` (Kontur Boundaries MA 2023-06-28, `sha256_kontur.txt`)
- Build outputs: `data/stats/{PER,ECU,RUS,MAR}.json`, `data/dots/…`, `data/interim/…`. Tiles not rebuilt.
