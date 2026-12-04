# City detail, implementation H: India, Sri Lanka, Nepal, Pakistan, Japan

Date: 4 December 2026. Plan: `docs/reports/city_detail/audit_asia.md` (ranks 2, 5, 6, 8, 11). Not
committed. China, Taiwan, Kazakhstan and Kyrgyzstan belong to another agent and were not touched.

## 1. Summary

| Country | Before | After | Inside cities / regions | National totals | Build |
|---|---|---|---|---|---|
| IND | 5,960 sub-districts, one mix each | 9,115 rural and urban parts of sub-districts (C-16 and PCA by rural/urban); tribal villages placed by census village (540k villages, refine_fine) | ST dots in >80%-ST villages 67–97% vs 11–48% in <20%-ST villages; within-sub-district correlation of village ST share 0.63–0.93 (0 before); Malegaon urban 71% Urdu, rural 0.3% | all groups ≥ 0.2% within 1% except Nagpuri −2.7%, Mewari −1.9%, Malvi −1.2% | 457 s (188 s), peak 11.7 GB |
| LKA | national targets over GREG homelands | **new adapter**: CPH 2024 A6, 340 DS divisions on 330 polygons | Jaffna 93% Tamil, Kattankudy 99.8% Moor, Nuwara Eliya 69% Indian Tamil, Colombo DS 42% Moor | Sinhalese +0.7%, SL Tamil −2.3% (grid vs census in the north), Moor −0.6%, Indian Tamil −0.1% | 22 s, 1.6 GB |
| NPL | national targets over GREG homelands | **new adapter**: NPHC 2021 top-10 castes and mother tongues for 753 palikas, completed by IPF | Bhaktapur 73% Newar, Kathmandu 25%, Khumbu 58% Sherpa, Birgunj 83% Bhojpuri | ethnic leaves within ±1.5% (Thakali −4.6%); language-split pool: Urdu +5%, Hindi +37%, Angika −33% | 24 s, 0.8 GB |
| PAK | 384 units, 79.0 M people at district level | 438 units; Karachi in 19 units (2017 towns and cantonments), Hyderabad in 2, matched tehsils + remainder in 21 more districts; **39.6 M** at district level | Karachi: Orangi + Mominabad 30% Pashto, Landhi 87% Urdu, Bin Qasim 34% Sindhi; D Pashto 0.34 → 0.40 | within 0.4% except Urdu +1.4%, Baloch −2.3% | 78 s, 3.3 GB |
| JPN | census 2025, 24 nationalities + "other" (national mix) | **not changed**: 25-12-t2 cannot be read here (4.4) | – | – | – |

Core changes (small, backwards compatible, section 2): `pipeline/build.py` `refine_fine` accepts a
`"*"` weight row and computes its combos with less memory (same output, checked); `label_units`
no longer copies adapter labels. `overlay.py`, `resolve.py`, `origin.py` untouched.

## 2. Core changes

**`pipeline/build.py`, `refine_fine`.**

1. *`"*"` rows in `fine_counts`.* A row with `group_id == "*"` adds to its sub-unit's people (the fill
   target of groups the fine table does not name) without being a group. India gives each village
   its tribe weights plus `"*"` = non-ST population, so a village's total is its whole population
   while only tribe leaves have explicit weights; everyone else fills each village up to its share.
   Without it, India would need a weight row per village and per language (~26 M rows).
2. *Memory.* The (unit, sub-unit) combos were numbered with `np.unique(key, return_inverse=True)`
   on an int64 key per cell, plus int64 and float64 copies of the labels and the population. Now
   `pd.factorize` (hash) and a rank on the uniques give the same numbering; the population stays
   float32 in `bincount`. On a random test (200k cells, 300 units, 3,000 sub-units) the new function
   returns identical labels, counts and info to the committed one. `pytest tests/` passes (21).
3. `label_units`: `res.labels.astype(np.uint32, copy=False)` (no second 0.56 GB label array for India).

No other core file changed. **Found, not changed** (for the lead): with `rescale_group`, `rescale`
zeroes the grid population of every label without counts, including the pipeline's own rest label;
those people are not drawn at all (instead of the national mix or the Tier 4 fill). It cost PAK
5.28 M people (AJK and Gilgit-Baltistan) in my first build, so PAK keeps per-unit rescaling (4.3).
Today it also drops 18k people in IND, 14k in CAN, 2k in AUT and CHE. Fix: skip `rest_label` in the
loop that zeroes labels without counts.

## 3. India (rank 2)

### 3.1 Method

- **Rural and urban parts as units.** C-16 has every mother tongue by rural and urban population per
  sub-district, and the PCA total and ST population by rural and urban. Both are read by part (keys
  `<dt>_<sd>|R` and `|U`); R16 (tribes override language) runs per part, each tribe's district count
  spread over the parts by ST population. Statutory towns outside sub-districts without polygons
  (`dt_99999`) go to the district's urban parts.
- **Cells.** Sub-district polygon as before (SHRUG); inside it the densest WorldPop cells holding the
  2011 urban share of its grid people are the urban part. Towns have no open geometry here (the SHRUG
  town/village polygons are CC BY-NC-SA and were not downloaded; the census village points have no
  towns), so density stands in for the town boundary: 6.5 M cells, 421.6 M grid people (28.9%;
  census 2011 urban 31.1%). Units are passed as labels (`AdapterResult.labels`), rescale group = the
  sub-district (D-014), so the census rural/urban split is kept and the grid sets the sub-district total.
- **Villages (refine_fine).** Inside rural parts each cell takes the nearest inhabited 2011 village
  point (540,244; KD-tree, 4 M cells per query block). Village ST = village population × SHRUG shrid
  ST share (96.4% joined by census village code; the point layer uses post-2011 state/district codes
  in Telangana, Andhra and new districts, so the join is by the nationally unique village code only;
  the rest take the nearest joined village). Weights: each tribe leaf of the rural part by village ST
  (split by the part's tribe mix; 7.06 M rows), non-ST as `"*"`. Urban parts have no sub-units.

### 3.2 Checks

**Totals** (`data/stats/IND.json`, before = 1 Dec build): total 1,457.42 M (grid). Hindi +0.21%,
Bengali 0.00, Marathi −0.21, Telugu 0.00, Tamil 0.00, Urdu +0.46, Gujarati −0.24, Bhil +0.10, Gond
+0.10, Santal +0.09, Oraon +0.28, Chhattisgarhi −0.74, Khortha −0.36; larger: Nagpuri −2.7%, Mewari
−1.9%, Malvi −1.2% (tribes are now taken pro rata from the rural part's languages, where they live,
instead of the whole sub-district's). The 2011 counts before rescaling differ from the old adapter's
by less than 1% for every leaf above 1 M except Surgujia (−6.4%), Nimadi (−3.3%), Nagpuri (−2.7%).

**Tribal villages.** Dots of the new build, assigned to the nearest village (villages with 5+ dots);
"before" had one ST share per sub-district by construction:

| District | ST dots in villages >80% ST | in villages <20% ST | within-sub-district correlation, village ST share (dots vs census) |
|---|---|---|---|
| Gumla (JH) | 90% | 16% | 0.90 (12 sub-districts) |
| Ranchi (JH) | 67% | 22% | 0.81 (18) |
| Pashchimi Singhbhum (JH) | 88% | 23% | 0.81 (18) |
| Surguja (CG) | 75% | 13% | 0.88 (19) |
| Bastar (CG) | 97% | 47% | 0.63 (12) |
| Mayurbhanj (OD) | 86% | 19% | 0.90 (29) |
| Koraput (OD) | 69% | 17% | 0.82 (17) |
| Jhabua (MP) | 93% | 48% | 0.76 (5) |
| Nashik (MH) | 93% | 11% | 0.93 (13) |

The share in low-ST villages stays well above the census there because ST dots also come from towns
and neighbouring sub-districts inside the bounding box, from overlay additions (e.g. `dsa.dangi_kunbi`,
`dsa.kotwalia`, which have no village weights) and from dot noise (5–20 dots per village).

**Urban and rural.** Share of urban vs rural people: Urdu 7.1% vs 2.4%, Sindhi 0.33 vs 0.03, Gujarati
5.1 vs 3.8, Punjabi 3.0 vs 2.4, Gond 0.34 vs 1.55, Bhil 0.33 vs 1.92, Santal 0.15 vs 0.87, Bhojpuri
1.5 vs 5.4. Malegaon (MH): urban part 71% Urdu, rural part 0.3%; Aurangabad (MH) urban 22% Urdu,
rural 10%; Lucknow urban 10% Urdu, rural 5%.

**Cost.** 457 s (188 s before), `maxrss` 11.7 GB for the whole build process (adapter: cell labels,
density ranking and the village KD-tree on 139 M cells; finish: overlays, refine_fine on 11.8 M rows,
sampling). Stage files: `stage_fine_labels.npz` 31 MB, `stage_fine_counts.parquet` 56 MB.
A profile of the finish stage alone (stage files → resolve → overlays → refine_fine → sample; RSS
sampled every 0.2 s): loaded 3.3 GB, resolve peak 4.4, overlays peak 9.0, refine_fine below that,
sampling peak 9.7 GB. So refine_fine does not set the peak; overlays and sampling on 139 M cells do
(both unchanged code). The remaining ~2 GB of the full build are the adapter's two label arrays, which
`build_country` keeps referenced (in `res`) until the end; releasing them after `label_units` /
`save_stage` would be an easy saving for the lead. The adapter was not profiled separately; by its
arrays it needs roughly 6–8 GB (the existing `fill_unlabelled` builds coordinate arrays for all
139 M cells; the density ranking needs about 4 GB on top of the cells).

### 3.3 Town-level C-16 (not done)

The NADA "C-16 City" tables (mother tongue for the 7,933 towns) exist, but no open town point or
polygon layer was found here (the census village points have no towns; the ramSeraph release has
village and sub-district layers; SHRUG town polygons are non-commercial). Without town geometry the
tables cannot be placed. The rural/urban split of the sub-district C-16 already separates towns from
villages within each sub-district; what is missing is the difference between towns of the same
sub-district (one or two in most). Path: town points from GeoNames or OSM matched by name within the
district, then the urban parts split by nearest town as the rural parts are by village.

## 4. Other countries

### 4.1 Sri Lanka (new adapter)

- **Source.** DCS Census 2024 table A6, ethnicity by DS division (340, 25 districts), exact; national
  21,781,800 = the Table 6.1.8 total that `national_targets.csv` cites.
- **Units.** geoBoundaries LKA ADM3 (330, OCHA/Survey Department 2020). Names matched within the
  district (exact, 8 aliases, without brackets, difflib ≥ 0.75; all 51 fuzzy pairs checked). Ten
  divisions created since 2020 are merged with their parent polygon; the grid confirms the parents
  (Hikkaduwa polygon 111k grid people vs Hikkaduwa + Madampagama + Rathgama 101k census; Nuwara Eliya
  220k vs Nuwara Eliya + Thalawakele 218k; Ambagamuwa 213k vs + Norwood 204k). Rescale group = district.
- **Checks.** Sinhalese 74.5% (census 74.1), SL Tamil 12.0 (12.3), Moor 10.4 (10.5), Indian Tamil 2.75
  (2.76). Tamils −2.3% against the old build: the 2025 grid has relatively fewer people than the 2024
  census in Mannar, Mullaitivu, Kilinochchi and Batticaloa (0.83–0.94 of the national ratio). By DS
  division: Jaffna 92.8% SL Tamil, Manmunai North 89.9%, Kattankudy 99.8% Moor, Kinniya 96.8%, Colombo
  DS 42.0% Moor / 33.2% Tamil / 22.1% Sinhalese, Nuwara Eliya + Thalawakele 68.9% Indian Tamil,
  Maharagama 96.0% Sinhalese. D across units: Indian Tamil 0.80, SL Tamil 0.70, Moor 0.61.
- **Side effect.** As an adapter country, LKA no longer gets the UN DESA migrant floor (34,700 people
  of 38 origins, mostly India-born); the census already counts everyone by ethnicity.
- Files: `sources/LKA/{adapter.py, source.yaml, NOTES.md}`; `data/raw/lka/bound/` (ADM3 as parquet,
  simplified 0.0003°; ADM2 simplified).

### 4.2 Nepal (new adapter)

- **Source.** The NSO census API (top 10 castes/ethnicities and mother tongues per district and per
  palika, exact counts) and the Statistical Year Book 2023 Tables 1.5/1.6 (all 142 castes and 124
  mother tongues by province), which I downloaded and parse from the PDF text.
- **The 0.8% gap.** Every district's palikas sum to less than the district (Kathmandu −47,032, Kaski
  −10,517, Manang −13%, Mustang −22%), and the 239,098 missing people are 83% men: the institutional
  population (barracks, police, hostels, monasteries), counted only at district level. Kept as a row of
  each district's IPF and spread over its palikas by population.
- **Completion.** District: categories outside the top 10 get at least what the palikas list, the rest
  by IPF against the province table. Palika: each category's district pool goes to palikas that do
  not list it, by IPF ending on the columns. National caste totals match Table 1.5 within 1% (except
  "Others"); palika totals are off by 0.6% median.
- **Mapping.** As `national_targets.csv`, but local: hill castes → Nepali, or Doteli up to the palika's
  Doteli-cluster speakers; the 60-category Madhesi pool → the palika's own Tarai mother tongues.
  **No new leaves needed**; `taxonomy/proposed/nepal_new_leaves.csv` was not written.
- **Units.** geoBoundaries NPL ADM3 (777) by name within the district; 28 aliases for palikas renamed
  since 2020 (Dalome → Lo Ghekar Damodarkunda, Duikholi → Pariwartan …); Saipal merged with Bungal;
  parks join the nearest palika. 752 units, rescale group = district.
- **Checks.** Newar share: Bhaktapur 73.4%, Lalitpur 36.7%, Madhyapur Thimi 31.6%, Kirtipur 30.8%,
  Kathmandu 24.5%, Kageshwori Manahara 8.7%; Tamang: Shankharapur 35.5%, Gokarneshwor 29.0%. Khumbu
  Pasanglhamu 58% Sherpa, Birgunj 83% Bhojpuri, Janakpurdham 84% Maithili, Dhangadhi 34% Tharu and 25%
  Doteli. D across palikas: Doteli 0.93, Limbu 0.84, Maithili 0.82, Tharu 0.71, Newar 0.59. The
  Kathmandu relocation overlays now move 18k Tamang instead of 739k people.
- **Totals.** Ethnic leaves within ±1.5% except Thakali −4.6%, other Tibetic −2.7%. The Madhesi pool
  now follows local languages: Urdu +5.3%, Magahi +1.7%, Hindi +37% (Madhesi castes in hill towns),
  Angika −33%. **Tibetan −74% (16.8k → 4.4k)**: the modelled build's UN DESA floor (China-born 18,757 ×
  0.9) no longer applies to an adapter country; Tibetans now come only from resolving "Foreigner"
  with the stock mix. Suggestion for the lead: a `refugees_by_country_2026` row NPL/CHN 13,500 (CTA
  Tibetan Demographic Survey, as cited in `diaspora_overrides.csv`).

### 4.3 Pakistan (re-match)

- **What geoBoundaries ADM3 has.** Not the 2023 sub-divisions (contrary to the audit's expectation):
  Pathways Data 2017 has Karachi's 18 former towns and 6 cantonments, Lahore's two old tehsils (City,
  Cantt) and Hyderabad's 2017 talukas. COD-AB (2022) has the same Karachi towns without cantonments.
  Overpass/OSM is not reachable from here; HDX has no newer COD-AB.
- **Karachi** (7 census districts, 30 sub-divisions, 20.4 M): 19 units, each a set of sub-divisions on a
  set of 2017 towns/cantonments, by name and location (`KARACHI` table in the adapter): e.g. Orangi +
  Mominabad → Orangi Town; SITE + Manghopir → SITE Town; Gulzar-e-Hijri + Gadap + Murad Memon + Shah
  Mureed → Gadap Town; Lyari + Garden + Aram Bagh + Saddar → Lyari + Saddar Towns; Civil Lines →
  Clifton Cantonment. Grid/census ratios 0.67–1.48 relative to Karachi's, except Civil Lines (2.5).
  Before: four whole-district units and three district remainders.
- **Hyderabad**: two units on the 2017 talukas (census 1.29 M vs grid 1.26 M; 1.14 M vs 1.30 M); before,
  one district unit (COD-AB's Latifabad polygon holds 63k grid people for 801k census people).
- **Over-full rule.** Where a district's unmatched tehsils have no polygon left, they now join only the
  matched polygons that hold > 1.3× the district's grid/census ratio, instead of merging the whole
  district. Lahore: City (4.12 M census, 4.95 M grid) separate from Cantt + Model Town + Raiwind +
  Shalimar on the old Cantt polygon (8.85 M, 8.37 M): little gain, both ~74% Punjabi. Also Quetta,
  Bahawalpur, Gujranwala, Muzaffargarh, Chakwal and 15 more districts now have tehsils + a remainder.
- **Result.** People in district remainders or whole districts: 79.0 M → 39.6 M; 384 → 438 units.
  The rest of Lahore, Peshawar (7 tehsils on 2022 "Town I–IV"), Quetta (5 sub-divisions on 3 polygons)
  remain coarse: no polygons of the 2023 tehsils were found.
- **Rescaling unchanged** (per unit): a first build with `rescale_group` = census district dropped the
  5.28 M people of AJK and Gilgit-Baltistan (section 2), so it was reverted.
- **Totals** (`data/stats/PAK.json` vs 1 Dec): Punjabi +0.08%, Pashto +0.19%, Sindhi −0.36%, Saraiki
  +0.15%, Urdu +1.43%, Baloch −2.31% (Lyari's Baloch now sit in the Lyari–Saddar unit, which the grid
  makes smaller than the census), Brahui −0.41%, Mewati −1.7%, `sas.unspecified` −5.9%.
- **Karachi** (share of the unit, post-overlay counts): Landhi 87% Urdu, New Karachi 84%, Gulberg 82%,
  Liaquatabad + Nazimabad 82%; Keamari + Mauripur 35% Pashto, Baldia 30%, Orangi + Mominabad 30% (56%
  Urdu), SITE + Manghopir 22%; Bin Qasim + Ibrahim Hydri 34% Sindhi, Gadap cluster 31%; Lyari cluster
  14% Balochi. Dissimilarity over Karachi (census counts): Urdu 0.37 over the 7 districts → 0.40 over
  the 19 units (0.45 if every sub-division had its own polygon), Pashto 0.34 → 0.40 (0.43), Sindhi
  0.37 → 0.44 (0.47), Balochi 0.43 → 0.43 (0.51; Lyari shares its unit).
- Build 78 s, peak 3.3 GB.

### 4.4 Japan: 25-12-t2 (not changed)

The ISA table holds its data only in an Excel Power Pivot model (`xl/model/item.data`, VertiPaq,
XPress9-compressed); the sheet has municipal totals only, and e-Stat offers the table only as this
workbook (no DB/API version for 25-12-t2; checked the 2025-12 listing). Reading it needs `pbixray`
(and its native `xpress9` dependency); installing it, even into the scratchpad, was refused by the
permission system. What it would add: the census's "その他" is 7.4% of foreign residents (257,041),
concentrated in Kawaguchi (12,219: Turkish citizens, mostly Kurds), Ōta (11,588), Shibuya, Shinjuku,
Amagasaki; today it takes the national mix. **Owner action:** allow installing `pbixray`, or export
the pivot to CSV once in Excel.

## 5. What remains

- **IND**: town-level C-16 with town points (3.3); tribes are placed by total ST per village, so
  Bhil and Gond in one rural part share the same villages (a village-level tribe table does not exist
  in open form); the urban/rural boundary is a density proxy.
- **PAK**: polygons of the 2023 tehsils for Lahore, Peshawar, Quetta and the 10 whole districts;
  Lyari's own polygon (it shares a unit with Saddar, Garden and Aram Bagh); the rest-label fix in
  `rescale` (section 2) would let PAK use district rescale groups.
- **NPL**: Tibetans (4.2); the API also has religion by palika (saved, unused).
- **LKA**: GN-division tables (not found).
- **JPN**: 25-12-t2 needs the owner (4.4).
- Tiles were not rebuilt; `pipeline.validate` was not run (conservation checked by hand: counted =
  grid and dots × 100 = people within 0.03% for LKA, NPL, PAK; IND draws 18k fewer people than the
  grid, its rest label under rescale groups).

## 6. Files

- Core: `pipeline/build.py` (section 2).
- India: `sources/IND/adapter.py`, `NOTES.md`, `source.yaml`.
- Sri Lanka: `sources/LKA/adapter.py`, `source.yaml` (new), `NOTES.md`.
- Nepal: `sources/NPL/adapter.py`, `crosswalk.csv`, `source.yaml` (new), `NOTES.md`.
- Pakistan: `sources/PAK/adapter.py`, `NOTES.md`, `source.yaml`.
- Japan: `sources/JPN/NOTES.md` (one paragraph on 25-12-t2).
- Raw data (not committed): `data/raw/lka/bound/`, `data/raw/npl/bound/geoBoundaries-NPL-ADM3.geojson`,
  `data/raw/npl/yb/` (year book PDF + text, 11 MB), `data/raw/pak/gb/geoBoundaries-PAK-ADM3.geojson`.
  Disk at the end: 3.6 GB free.
- Build outputs: `data/stats/{IND,LKA,NPL,PAK}.json`, `data/dots/…`, `data/interim/…`. Tiles not rebuilt.
