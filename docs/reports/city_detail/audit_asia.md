# City detail audit: Asia

Date: 4 December 2026. Auditor: Claude. Owner's request: "uncoarsify everything", i.e. realistic distributions inside cities and regions everywhere. Companion to `audit.md` (Europe); the methods (A replace, B split within the coarse unit with `pipeline/finesplit.py`, C local mix, and `refine_fine` placement after the overlays) are those of `audit.md` section 2 and `impl_b.md` section 2.

**Scope and rules.** China, India, Pakistan, Bangladesh, Japan, South Korea, Taiwan, the Philippines, Vietnam, Thailand, Indonesia, Malaysia, Myanmar, Sri Lanka, Nepal, Afghanistan, Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan, Uzbekistan and Mongolia. No code, overlay, crosswalk or source file was edited and no build was run. Data went only into `data/raw/<iso3>/fine/` (65 MB in all; section 5). Scratch scripts are in the session scratchpad and are not needed again; what they did is described where the data are described.

**Current state.** 9 of the 22 countries have adapters; 13 are Tier 4 models with **national** targets only (`sources/<ISO3>/national_targets.csv` + GREG homeland polygons + overlays). South Korea has no source directory at all (Tier 4, 5 classes). So for most of Asia the coarse unit is a whole province, or the whole country.

**Reachability from this machine** (plain curl, 4 Dec 2026). Answer: censusindia.gov.in, stats.gov.cn, dataverse.harvard.edu, e-stat.go.jp, toukei.metro.tokyo.lg.jp, pbs.gov.pk, statistics.gov.lk, censusresults.nsonepal.gov.np + censusapi.cbs.gov.np, open.dosm.gov.my / storage.dosm.gov.my, data.gov.tw + opdadm.moi.gov.tw, stat.gov.kz, stat.gov.kg, siat.stat.uz, stat.tj (site, not the census page), geoboundaries.org, GitHub release downloads. Blocked: psa.gov.ph and all PSA regional sites (Cloudflare challenge), bps.go.id (403), nso.go.th (403), kosis.kr / mois.go.kr / data.go.kr / sgis.kostat.go.kr (reset), bbs.gov.bd and pcs.icms.gov.bd (reset/DNS), gso.gov.vn, ris.gov.tw, themimu.info (403), dop.gov.mm, stat.kg (old host), nsia.gov.af, sp2010.bps.go.id. Those sources are described from their documentation or from `docs/verification/asia_*.md`, and each one says so.

---

## 1. Summary

### 1.1 Summary table

Value = people now in coarse units (or modelled) × how much detail the fine source adds. Effort: S ≤ 1 day, M 2–4 days, L ≥ 1 week. "Downloaded" = fetched for this audit into `data/raw/<iso3>/fine/`.

| Rank | Country | Now (unit level) | Finest public source found | Fine unit (count, typical pop) | Group detail | Year | Licence | Data | Approach | Effort | Value |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | CHN | province (31, mean 45 M) + GREG | China Data Lab, *2000 Population Census Data Assembly*, table A0106 (31 provincial datasets, Harvard Dataverse) | **township** (52,735, median ~20k) inside 2,859 counties (median ~350k) | all 56 nationalities + unidentified + naturalised, by sex | 2000 | CC0 | **downloaded** (3.5 MB) + 2000/2010 county polygons with GB codes (CC0, 7 MB) | county: A with IPF (2000 seed, 2020 margins); township: refine_fine via points | M (county), L (township) | **very high** |
| 2 | IND | sub-district (5,960, ~245k) | (a) PCA 2011 Scheduled Tribe/Caste by village/town (SHRUG 2.0 `pc11_pca_clean_shrid`); (b) C-16 *City*: mother tongue by **town**; (c) PCA REL: religion by town | (a) 576,158 villages/towns (median ~1,100); (b) 7,933 towns; (c) same towns | (a) total ST, SC; (b) all ~270 mother tongues; (c) 6 religions | 2011 | SHRUG CC0 on Dataverse (keys/polygons CC BY-NC-SA); Census: GODL-India | (a) **downloaded** + village points; (b), (c) not (35 state files each, ~30 MB) | refine_fine (village labels for ST groups; town labels for languages) | M | **very high** (104 M ST people, 377 M urban) |
| 3 | PHL | national targets (Tier 4) | PSA *Ethnicity in the Philippines* (2020 CPH), table "Household Population by Ethnicity, Region, Province and HUC" | province + highly urbanised city (~117, ~1 M) | ~150 ethnicities incl. foreign | 2020 | not found (PSA blocked) | **blocked** (Cloudflare); manual download | new adapter (A) | M | **very high** (116 M from national to province) |
| 4 | IDN | national targets (Tier 4) | BPS SP2010 *Kewarganegaraan, Suku Bangsa, Agama dan Bahasa* (province); IPUMS-I 2010 10% sample `ETHNICID` × `GEO2_ID` (regency) | province (33) / regency (~497) | 1,331 codes → 633 groups | 2010 | BPS not found; IPUMS no redistribution | **blocked** (BPS 403); IPUMS needs registration | new adapter (A) | L | **very high** but hard |
| 5 | NPL | national targets (Tier 4) | NSO Nepal census API (`censusapi.cbs.gov.np/api/v1/population/{caste,mother-tongue,religion}`) | local level (753, ~39k) | top 10 castes/ethnicities, top 10 mother tongues and religions per palika, with counts; 142 groups nationally | 2021 | not stated (government) | **downloaded** (API) | new adapter (A with district remainder) | M | **high** |
| 6 | LKA | national targets (Tier 4) | DCS *Census of Population and Housing 2024*, tables A6 (ethnicity) and A7 (religion) by DS division | DS division (340, ~64k) | Sinhalese, SL Tamil, Indian Tamil, Moor, Burgher, Malay, Chetty, Bharatha, Vedda, other | 2024 | not stated (government) | **downloaded** | new adapter (A) | S | **high** |
| 7 | KAZ | region (16) + GREG | BNS census 2021 table 2.1 (**in hand**) | district/city (235, ~85k) and settlement (~7,000) | 45 groups + other | 2021 | not stated | in hand | A (districts, polygons by name) or refine_fine (settlement points) | M | **high** |
| 8 | PAK | tehsil, but 79 M (33%) at district or district remainder | same PBS Table 11 (in hand); geoBoundaries PAK ADM3 (Pathways 2017 tehsils, 554, ODbL) | tehsil (591) | 14 mother tongues | 2023 | PBS: none stated | in hand; polygons not fetched | fix unit matching (Karachi, Lahore, Hyderabad, Quetta, Peshawar) | M | **high** (Karachi's towns are strongly segregated) |
| 9 | VNM | province (63) + GREG | IPUMS-I 2019 sample (`ETHNICVN` × `GEO2_VN`), 8.5% long form | district (~705, ~135k) | 54 groups | 2019 | IPUMS: no redistribution | not downloaded (registration) | B within province | M | medium-high |
| 10 | TWN | township (368) | MOI *現住原住民人口按性別、身分、原住民族別分* (data.gov.tw 77052) | village (7,781, ~3k) | 16 Indigenous peoples + unstated | Oct 2026 | Open Government Data License | **downloaded** | refine_fine (village polygons from NLSC) | S | medium |
| 11 | JPN | municipality incl. wards (1,892) | (a) ISA 25-12-t2: ~196 nationalities × municipality (**in hand**, unparsed); (b) 2025 census small-area Japanese/foreign totals (due by May 2027) | (a) same units; (b) 町丁・字 (~200k) | (a) all nationalities; (b) Japanese / foreign | 2025 | CC BY compatible | (a) in hand | (a) better mix; (b) B split | S (a), M (b) | medium |
| 12 | KOR | national model (5 classes, no adapter) | MOIS *지방자치단체 외국인주민 현황* (KOSIS) | si-gun-gu (~250, ~200k) | foreign nationals by nationality (incl. ethnic Korean Chinese), naturalised by former nationality, children of immigrants | 1 Nov 2025 | not found | **blocked** (KOSIS reset); manual | new adapter (A) | M | medium |
| 13 | KGZ | national targets (Tier 4) | NSC census 2022, Book III (one volume per region), table 3.2 | rayon / city (~50, ~140k) | 7–10 largest groups + other per rayon | 2022 | not stated | **partly** (Bishkek and Osh oblast text extracts) | new adapter (A) | M | medium |
| 14 | MYS | district (160), 6 categories | (a) OpenDOSM `population_dun` (citizen / non-citizen); (b) DOSM *MyCensus 2020: Mukim/Town/Pekan* (ethnic group by mukim) | (a) DUN (600, ~55k); (b) mukim (1,756) | (a) 2; (b) Bumiputera/Chinese/Indian/other (assumed) | 2020 | OpenDOSM CC BY 4.0 | (a) **downloaded**; (b) publication not downloadable here | B | S (a), M (b) | medium |
| 15 | MMR | national targets (Tier 4) | GAD Township Profiles 2019 (ethnic section); 2014 census religion by township | township (330) | named "races" per township (undocumented) | 2019 | ODM: public domain | not downloaded (PDF/OCR) | new adapter, low confidence | L | medium-low |
| 16 | BGD | national targets (Tier 4) | BBS PHC 2022 District Reports (upazila tables) | upazila (~495) | ~50 ethnic communities | 2022 | not found | **blocked**; manual | targets by upazila (minorities only) | M | low-medium (1.65 M minorities) |
| 17 | THA | national targets (Tier 4) | no ethnicity question; 2000 census household language by province; DSDHS highland village survey; DOE migrant workers by province | province (77) | proxies | 2000–2025 | various | **blocked** (NSO 403) | targets by province | L | low-medium |
| 18 | UZB, TJK, TKM, MNG, AFG | national targets (Tier 4) | MNG 2020 census aimag tables and NSO microdata; TJK 2020 census volumes (not found online); UZB no national-composition table found in SIAT; TKM, AFG none | aimag (22) / – | – | – | – | not downloaded | targets by region where found | M each | low |

### 1.2 What the gain looks like

Today every province of China is one well-mixed blob in the counts. The GREG homelands move groups inside it, but from a 1960s ethnographic map. The 2000 township table shows how much real segregation there is inside provinces, and inside counties. D is the index of dissimilarity between a group and everyone else.

| Province (units) | Group | Province share | D across counties | D across townships |
|---|---|---|---|---|
| Xinjiang (96 counties, 1,336 townships) | Uyghur | 45.2% | 0.72 | 0.79 |
| Xinjiang | Han | 40.6% | 0.59 | 0.69 |
| Xinjiang | Kazakh | 6.7% | 0.71 | 0.80 |
| Guangxi (110, 1,435) | Zhuang | 32.4% | 0.70 | 0.76 |
| Qinghai (43, 499) | Tibetan | 22.5% | 0.69 | 0.77 |
| Jilin (60, 1,113) | Korean | 4.3% | 0.67 | 0.73 |
| Inner Mongolia (101, 1,824) | Mongol | 17.1% | 0.54 | 0.60 |
| Ningxia (25, 358) | Hui | 33.9% | 0.47 | 0.65 |
| Yunnan (128, 1,603) | Yi | 11.1% | 0.49 | 0.59 |
| Guizhou (87, 1,541) | Miao | 12.2% | 0.48 | 0.59 |

Inside cities (2000 townships/streets): in Ürümqi's Tianshan district (16 streets) the Uyghur share ranges from 1.3% to 47.5% (D 0.41). In Beijing's old Xuanwu district (9 streets) the Hui share ranges from 1.4% to 19.7% (Niujie), D 0.26.

For India, a sub-district of 245k people is now one blob for its tribes. In the tribal belt the Scheduled Tribe share varies between villages of the same block from 0 to 100% (PCA). With the village table the ST groups land on the tribal villages, and the plains castes' languages on the others.

---

## 2. Implementation approach

### 2.1 Which tool fits which country

| Country | Approach | Coarse counts kept | Fine table → mapping |
|---|---|---|---|
| CHN | **A with IPF**: the 2,859 counties of 2000 become units. Seed: county × 58 nationalities (2000). Margins: 2020 province × nationality (A0104, in hand) and the county's current total population (grid, or the 2020 分县资料). Inside each county, optionally refine_fine by township. | province × nationality (2020), exactly | same 56 categories, no mapping |
| IND | **refine_fine**: fine labels = village Voronoi cells from the census village points (clipped to the sub-district), plus town cells. Fine counts: each ST leaf weighted by village `P_ST`; every other leaf by `TOT_P − P_ST`. Later: town-level C-16 weights for languages, PCA REL for Urdu/Punjabi. | sub-district × leaf, exactly | ST leaves → `P_ST`; rest → non-ST |
| PAK | re-match Table 11 tehsils to polygons (geoBoundaries ADM3 2017 from Pathways has the Karachi and Lahore tehsils) | – | same 14 languages |
| KAZ | A: level-2 units (235 districts/cities) from the same table, polygons = geoBoundaries KAZ ADM2 (OSM 2017, 174) matched by name, unmatched districts merged into their 2017 parent; or refine_fine with settlement points (OSM/GeoNames) | region totals | same 45 groups |
| VNM | B within province (`disaggregate`, fcat = the same group) on geoBoundaries VNM ADM2 (OCHA 2020, 708) | province × group | same 54 groups |
| TWN | refine_fine inside townships: village labels; Indigenous peoples by village; everyone else by village population minus Indigenous (ODRP014 in hand) | township × group | 16 peoples |
| MYS | B: non-citizens split over DUNs by `noncitizen`; citizens by `citizen` | district × category | 2 categories |
| JPN | (a) parse 25-12-t2 to replace the national mix of その他; (b) B split of each municipality's foreign nationals over 町丁・字 by the 2025 small-area foreign count | municipality × nationality | foreign → foreign total |
| PHL, IDN, NPL, LKA, KGZ, KOR, MMR, BGD | **new adapters** (Tier 2/3), units from geoBoundaries: PHL ADM2 + HUCs, IDN ADM1/ADM2, NPL ADM3 (777, Open Knowledge Nepal 2020, CC BY), LKA ADM3 (330 DS, OCHA 2020, CC BY IGO), KGZ ADM2 (41, 2010), KOR ADM2 (229), MMR ADM3 (330), BGD ADM3 (544). The GREG model stays the fallback for groups the table does not name (as now for the national residual). | – | crosswalks to leaves |

### 2.2 Code needed

- **Nothing new in the core.** `finesplit.disaggregate` / `replace_units` (B), `AdapterResult.fine_labels` / `fine_counts` + `build.refine_fine` (placement), and the usual adapter path cover every case above.
- **CHN: an IPF helper per province** (seed county × group, two margins). `model_regions` already does a similar fit at province level. Unit and province totals by group stay exact; the 2000 seed only shapes the distribution. Groups with zero seed in a county stay zero there; overlays (second generation, minorities) work on counties as on provinces now.
- **Point-labelled fine units (IND villages, CHN townships, KAZ settlements).** `gridlabels.grid_units` labels WorldPop cells by a fine *grid*. Here the fine units are points: label each WorldPop cell with the nearest village point of the same coarse unit (a KD-tree per sub-district; 645,828 points, about 2 s). Cells within a town's extent take the town label (towns have no point in the village layer: use the SHRUG town shrids, or label cells above an urban density threshold with the nearest town of the PC11 directory). About 60 lines in `pipeline/gridlabels.py` next to `grid_units`.
- **Checks** as in `audit.md` 2.3: unit invariant, `dots validate`, a D-index report for the largest city or province, `fine_level` / `fine_source` + SHA-256 in each `source.yaml`.

### 2.3 Caveats

- **Old fine tables.** China's seed is from 2000 and India's from 2011. B and IPF only take shapes from them, never totals, so drift blurs but cannot inflate. The big risk is China's coastal cities: 2000 counts few minority migrants in Shenzhen or Dongguan. IPF to the 2020 province margin moves the missing migrants to whichever counties had some in 2000, roughly where they are now. Where a county had none, they stay out. Use the 2020 county Han/minority totals (分县资料, print only) as a third margin if they can be obtained.
- **Census categories.** China's minzu is registered nationality, not self-identification. India's ST is an official category, not a tribe; the village table has only the ST total, so tribes are placed among the villages by total ST. In a district with Bhil and Gond, both go to the same tribal villages.
- **Top-10 truncation (NPL).** The API returns only the ten largest groups per palika (with counts). The ten cover a median 96.3% of a palika's people (minimum 60.4%). The rest is spread by the district's own top-10 remainder, and by the national table below that.
- **Disclosure and rounding.** Sri Lanka 2024 and Kyrgyzstan 2022 are exact counts. Nepal's counts are exact for the top 10. IPUMS-based tables (VNM, IDN, PHL municipalities) are 8.5–10% samples: use them only as B weights inside the coarse unit, never as counts.

---

## 3. Country sections

### 3.1 China (CHN), rank 1

- **Now.** `tier: 2a`, province (31, mean ~45 M), NBS 2020 census yearbook table 1-4 (A0104, in hand). Placement inside provinces by GREG homelands (D-020).
- **2020 county tables (分县资料).** *中国人口普查分县资料—2020* (China Statistics Press, July 2022, print, 510 CNY). The NBS page lists "population size, structure and household living" but no nationality detail (fetched: stats.gov.cn/zs/tjwh/tjkw/tjzl/202302/t20230220_1913738.html). `docs/verification/asia_south_east.md` (29 Nov) found that the county volume splits Han and minorities only. Copies on tjnj.net / tjnjdata.com are paid mirrors. **Not obtained.**
- **2010 township tabulations (分乡、镇、街道资料).** Print. No open copy found.
- **Found and downloaded: the 2000 census by township, all 56 nationalities.** China Data Lab, *2000 Population Census Data Assembly, <PROVINCE>*, 31 datasets on Harvard Dataverse (e.g. doi:10.7910/DVN/SJ4ZNA for Guizhou), **CC0**. Table `J<pp>A0106.tab` = 分性别、民族的人口 per county (a "Total" row) and per township/street:
  - columns: county (pinyin), township (pinyin), then total, Han, 55 minorities, unidentified and naturalised foreigners, each × (persons, male, female); 179 columns;
  - 2,859 county rows and 52,735 township rows; sum 1,239,449,700 (census civilian total), Zhuang 16.16 M, Manchu 10.68 M, Hui 9.82 M: matches the published 2000 figures;
  - checked: in every province the township rows sum to the county rows (Zhejiang differs by 3,149) and groups sum to totals;
  - the dataset descriptions give each county's name, Chinese name and 6-digit GB code (saved in `chn2000_township_nationality_meta.json`).
- **Boundaries, downloaded.** China Data Lab / Spatial Data Lab, *China County Map with 2000–2010 Population Census Data* (doi:10.7910/DVN/VKGEBX, **CC0**): 2,751 county polygons with `GBCounty` codes and the 2000 and 2010 census populations (1,242.6 M / 1,332.8 M). Saved as `county0010/county0010.gpkg` (simplified by 0.002°). 2,440 of the 2,863 codes in the table descriptions match a polygon directly; most of the rest are county→district renamings (Tianjin's Tanggu/Hangu/Dagang → Binhai, Beijing's Daxing/Pinggu/Huairou counties → districts) and are matched by Chinese name within the prefecture, or merged.
- **Townships.** No open 2000 township polygons. Township seats can be located from OSM `place=town/village` or admin_level 8 boundaries by pinyin name within each county; a nearest-seat labelling (section 2.2) then gives refine_fine sub-units. Do the county step first.
- **Approach.** A with IPF (section 2.1), units = 2000 counties, rescale groups = provinces. Effort M (county matching about a day, IPF and checks a day or two). Township refinement: L.
- **Value.** Very high: 1.41 bn people, from 31 units to 2,859 (and 52k with townships), every group observed instead of modelled.

### 3.2 India (IND), rank 2

- **Now.** `tier: 3`, Census 2011 sub-district (5,960 with SHRUG polygons), C-16 mother tongue + A-11 tribes by district + PCA ST by sub-district.
- **C-16 at sub-district** is already used. **C-16 City: population by mother tongue (town level)** exists for every state (NADA catalog 10227–10248 range, e.g. catalog 10234 Rajasthan, file `DDW-C16-TOWN-STMT-MDDS-0800.XLSX`, 1.2 MB, fetched). It covers **all towns** (Rajasthan: 297 towns, statutory and census towns, median 22k people), with every mother tongue. Not downloaded (35 files, ~30 MB); fetch with the adapter's existing C-16 code.
- **PCA REL** (catalog 11358 for UP, file `RL-0900.xlsx`): religion by state, district, sub-district and **town**. Useful as a proxy for Urdu (Muslim) and Punjabi (Sikh) placement between towns and villages. Not downloaded.
- **PCA by village/town/ward**: per district on NADA ("PCA TV", e.g. catalog 6306, `DDW_PCA0817_2011_MDDS with UI.xlsx`, 0.4–1.3 MB each, 640 files). The **town/ward** file for all India is catalog 42560 (`2011-IndiaStateDistSbDistTwnWrd-0000.xlsx`, 57 MB). Wards have SC/ST only, no language or religion, and no open 2011 ward polygons for most cities, so ward data add little.
- **Downloaded instead (compact):**
  - `shrug_pc11_pca_shrid_st_sc.parquet`: SHRUG 2.0 (Development Data Lab, Harvard Dataverse doi:10.7910/DVN/DPESAK, **CC0** on Dataverse) `pc11_pca_clean_shrid` reduced to shrid, total, SC, ST: 576,158 villages/towns; 1,198 M people, 101.0 M ST, 198.9 M SC.
  - `shrug_pc11r_shrid_key.tab.gz`, `shrug_pc11u_shrid_key.tab.gz`: shrid ↔ census state/district/sub-district/village or town codes.
  - `census_villages_pc11_points.parquet`: 645,828 census 2011 village points with codes and 2011 population (828.9 M rural), from the ramSeraph `indian_admin_boundaries` release `census-2011` (`Census_Villages.geojsonl.7z`; source layer by Survey of India/BharatMaps, licence not stated).
  - `PC11_TV_DIR.csv.7z`: census 2011 town and village directory (codes, names).
  - Village polygons exist too (`shrug-village-pc11.geojsonl.7z`, 205 MB, CC BY-NC-SA); not downloaded, points suffice.
- **Approach.** refine_fine with point-labelled villages (section 2.2). ST leaves by village `P_ST`; other leaves by village non-ST population; towns by town totals. Second step: C-16 town tables as fine weights for languages (towns vs the rural rest of the sub-district). Effort M.
- **Value.** Very high: 104 M ST people placed on tribal villages; 377 M urban people get their town's own language mix.

### 3.3 Philippines (PHL), rank 3

- **Now.** Tier 4, national targets, GREG.
- **Source.** PSA, *Ethnicity in the Philippines (2020 CPH)*, released 3 July 2023: Excel table "Household Population by Ethnicity, Region, Province and Highly Urbanized City" (search; `docs/verification/asia_se_mideast.md`). Municipal figures exist only in some regional releases (CAR, MIMAROPA, Bicol). Fallback for municipalities: IPUMS-I PH 2010 (`ETHNICPH`, `GEO2_PH`).
- **Reachability.** psa.gov.ph and every rsso*.psa.gov.ph host answer with a Cloudflare challenge (403). **The owner must download the Excel file manually** into `data/raw/phl/`.
- **Boundaries.** geoBoundaries PHL ADM2 (87 provinces, NAMRIA/PSA/OCHA 2020, CC BY IGO) + ADM3 (1,647) to cut out the HUCs.
- **Approach.** New adapter (A), ~117 units, crosswalk of ~150 ethnicities. Effort M. Value very high.

### 3.4 Indonesia (IDN), rank 4

- **Now.** Tier 4, national targets (134 groups).
- **Sources.** BPS 2012 *Kewarganegaraan, Suku Bangsa, Agama dan Bahasa Sehari-hari Penduduk Indonesia* (province level, PDF, bps.go.id 403 here). IPUMS-I Indonesia 2010 10% sample: `ETHNICID` with regency `GEO2_ID` (registration; no redistribution of microdata, published aggregates allowed with citation). SP2020 long form collected *suku* but BPS has published only a 10-group profile (verification doc).
- **Boundaries.** geoBoundaries IDN ADM2 (519, BPS/OCHA 2020).
- **Approach.** New adapter: province counts from BPS as A; regency split by IPUMS shares as B. Effort L (1,331 codes to crosswalk). Value very high, data access is the blocker.

### 3.5 Nepal (NPL), rank 5

- **Now.** Tier 4, national targets.
- **Source, downloaded.** The NSO's census results site (censusresults.nsonepal.gov.np, Next.js) reads `https://censusapi.cbs.gov.np/api/v1/population/{caste,mother-tongue,religion}?province=P&district=D&municipality=M` (municipality = index within the district). Each answer gives the ten largest categories with percentages and counts (`countSeries`), by sex. District and local-level answers for all 77 districts and all 753 local levels were saved as JSON lines (`nphc2021_api_caste_mt_religion_local.jsonl.gz`, 2,490 answers, no errors). The local levels sum to 28,925,480 people, against 29,164,578 nationally (−0.8%; to check). The full 142-group tables by district are in the *Caste/Ethnicity* report (PDF, same site).
- **Names.** The API answers carry no names. The site's own list of the 753 local levels (district number, index, name, number of wards) is in its JS bundle and was saved as `nphc2021_locations.json`; district numbers follow the CBS order (28 = Kathmandu).
- **Boundaries.** geoBoundaries NPL ADM3 (777 = 753 local levels + parks/lakes, Open Knowledge Nepal 2020, CC BY 4.0), matched by name within the district.
- **Approach.** New adapter: local level × top-10 caste/ethnicity (exact); remainder from the district's own top 10, then national. Mother tongue as a check (Newar, Tharu, Maithili). Effort M. Value high: Kathmandu valley Newar/Tamang/Brahman-Chhetri pattern, Terai Madhesi castes vs hill groups.

### 3.6 Sri Lanka (LKA), rank 6

- **Now.** Tier 4, national targets (10).
- **Source, downloaded.** DCS *Census of Population and Housing 2024*: A6 *Population by ethnicity and district according to DS divisions* and A7 (religion), served as XLSX at `statistics.gov.lk/Population/StaticalInformation/CPH2024/PopulationA/A6` and `/A7`. 366 rows: Sri Lanka, 25 districts, 340 DS divisions; national 21,781,800 = Sinhalese 16,144,037 + SL Tamil 2,681,627 + Indian Tamil 600,360 + Moor 2,283,246 + Burgher 31,721 + Malay 26,650 + Chetty 2,443 + Bharatha 1,183 + Vedda 1,373 + other 9,160. Also saved: the 2024 final report (district tables 2012 and 2024).
- **GN divisions** (14,000): the 2012 district reports show only maps (dependency ratio). No GN ethnicity table found.
- **Boundaries.** geoBoundaries LKA ADM3 (330 DS, OCHA/Survey Dept 2020, CC BY IGO); 10 DS added since are merged by name.
- **Approach.** New adapter (A). Effort S. Value high (Colombo's Moor and Tamil DS divisions, the north and east, the hill-country Indian Tamils).

### 3.7 Kazakhstan (KAZ), rank 7

- **Now.** `tier: 2a`, 16 regions + GREG; the raw file already has district (235) and settlement levels (`data/raw/kaz/kaz_ethnos_settlements_2021.xlsx`, KATO codes).
- **Boundaries.** No open 2021 district polygons with KATO codes. geoBoundaries KAZ ADM2 (OSM 2017, 174) by name, with districts split since 2017 merged back. Settlement points from OSM/GeoNames would allow refine_fine at settlement level instead.
- **Approach.** A at district level. Effort M. Value high (Russian north, Uzbek villages in Turkestan oblast, Uyghur districts of Almaty oblast).

### 3.8 Pakistan (PAK), rank 8

- **Now.** `tier: 3`, PBS 2023 Table 11 by tehsil, but 79 M people (Lahore, Karachi, Hyderabad, Quetta, Peshawar, Gujranwala …) are drawn at district level because 2023 tehsils did not match the OCHA 2022 polygons.
- **Fix.** geoBoundaries PAK ADM3 (554 tehsils, Pathways Data 2017, ODbL) has the Karachi sub-divisions and Lahore tehsils of the 2017 census; Table 11's 2023 tehsils map onto them better. Also check HDX COD-AB PAK for a 2023 update.
- **Approach.** Re-match (no new data). Effort M. Value high: Karachi's sub-divisions differ sharply (Urdu-speaking Gulberg/Liaquatabad, Pashtun Orangi/Sohrab Goth, Baloch Lyari, Sindhi Malir).

### 3.9 Vietnam (VNM), rank 9

- **Now.** `tier: 2a`, 63 provinces + GREG. The *Completed Results* PDF stops at province for ethnicity (Table 2); only Table 1 goes to district.
- **Source.** IPUMS-I Vietnam 2019 (8.5% long form, 8.2 M records; `ETHNICVN`, `GEO2_VN` districts with small ones merged). Also the World Bank Microdata Library copy (catalog 7107, licensed). Registration needed; aggregate shares can be published.
- **Boundaries.** geoBoundaries VNM ADM2 (708, OCHA 2020), already in `data/raw/vnm/`.
- **Approach.** B within province (sample shares as weights only). Effort M. Value medium-high (upland/lowland split inside northern provinces; Khmer and Cham districts in the south).

### 3.10 Taiwan (TWN), rank 10

- **Now.** `tier: 2`, township (368): village population (ODRP014) + CIP Indigenous by township + migrant workers by county.
- **Source, downloaded.** MOI Department of Household Registration, *現住原住民人口按性別、身分、原住民族別分（新增區域代碼）* (data.gov.tw dataset 77052, monthly CSV from opdadm.moi.gov.tw): 7,781 villages (村里) × 16 peoples + unstated, October 2026 (115/10); 644,686 Indigenous people. Saved as `moi_village_indigenous_11510.csv.gz`.
- **Finer.** data.gov.tw 18645 *統計區原住民人口統計*: Indigenous population by statistical area (最小統計區, ~450 people), via segisws.moi.gov.tw. Not downloaded.
- **Boundaries.** NLSC village boundaries (data.gov.tw *村(里)界*, Open Government Data License); not downloaded.
- **Approach.** refine_fine within township. Effort S. Value medium (urban Amis in New Taipei/Taoyuan villages; mountain villages).

### 3.11 Japan (JPN), rank 11

- **Now.** `tier: 3`, 1,892 municipalities and designated-city wards; census 2025 tables 49-1/55 + ISA foreign residents.
- **(a)** ISA table 25-12-t2 (in hand, 6.7 MB Power Pivot model): ~196 nationalities by municipality. The adapter could not parse it, so the census's 24 named nationalities + a national "other" mix are used. Parsing it (the xlsx holds the pivot cache as `xl/pivotCache/*.xml` or an embedded data model) gives every nationality per municipality. Effort S–M.
- **(b) Inside cities.** The 2020 census small-area tables on e-Stat GIS (statsId T001100–T001109, checked for Tokyo) have **no** Japanese/foreign split. The 2025 small-area release (due by May 2027) is expected to have Japanese/foreign totals only (verification doc, memory). Tokyo's register statistics by 町丁目 (toukei.metro.tokyo.lg.jp, `jy26qv0500.csv`) give totals only. Individual wards (Shinjuku, Toshima, Edogawa, Osaka Ikuno) publish 町丁別 foreign counts as PDFs; not systematic.
- **Approach.** (a) now; (b) B split when the 2025 small-area tables appear, with e-Stat small-area boundaries. Value medium (3.9 M foreign residents; Shin-Ōkubo, Nishi-Kasai, Kawaguchi Shiba-zono, Ōizumi).

### 3.12 South Korea (KOR), rank 12

- **Now.** No source directory; Tier 4 model (5 classes); 228 targets, overlays add Japanese and second generation.
- **Source.** MOIS *Foreign Residents by Local Government* (statistic 110025), 1 November 2025: 2,662,967 people (foreign nationals by nationality incl. ethnic Korean Chinese, naturalised by former nationality, children of immigrants) by si-gun-gu, on KOSIS (`docs/verification/asia_south_east.md`). MOJ registered foreigners by eup-myeon-dong exist but are KOGL Type 4 (no derivatives).
- **Reachability.** kosis.kr, mois.go.kr, data.go.kr, sgis.kostat.go.kr all reset from here. **Owner download needed.**
- **Boundaries.** geoBoundaries KOR ADM2 (229, 2020).
- **Approach.** New adapter: Korean residual + foreign nationals per si-gun-gu; Chinese (ethnic Korean) → Korean leaf. Effort M. Value medium (Ansan, Seoul Daerim/Guro, Gimhae).

### 3.13 Kyrgyzstan (KGZ), rank 13

- **Source.** NSC *Census of Population and Housing 2022, Book III: Regions* (one volume per oblast, Bishkek and Osh city; stat.gov.kg publication archive). Table 3.2 gives the largest ethnic groups (persons, by sex, urban/rural) for the region and **each rayon**. Example: Osh oblast 1,439,633 = Kyrgyz 988,312, Uzbek 417,040, Tajik 8,512, Turk 8,430, Uyghur 7,850 …; Alay rayon 99.8% Kyrgyz.
- **Downloaded.** Text extracts (pdftotext) of the Bishkek and Osh oblast volumes, with source URLs and SHA-256 in `SOURCES.txt`. The other seven volumes are in the same archive (11–13 MB PDFs each).
- **Boundaries.** geoBoundaries KGZ ADM2 (41 rayons, 2010) + cities.
- **Approach.** New adapter (A), ~50 units. Effort M. Value medium (Uzbek Osh/Jalal-Abad/Batken).

### 3.14 Malaysia (MYS), rank 14

- **Now.** `tier: 2`, district (160), 6 categories.
- **(a) Downloaded.** OpenDOSM `population_dun` and `population_parlimen` (2020–2024, citizen/non-citizen by sex and age; CC BY 4.0). No ethnicity at DUN level.
- **(b)** DOSM *MyCensus 2020: Mukim/Town/Pekan* (26 Feb 2024): population, households, ethnic group by mukim (1,756). The release page links a publication (document id 8514) that answers "page no longer exists"; probably sold through DOSM's e-store. Not obtained.
- **Boundaries.** DUN polygons: not checked (Tindak Malaysia's open electoral maps are the usual source); mukim polygons: not found openly.
- **Approach.** (a) B for non-citizens (2.7 M). (b) A/B by mukim if the tables can be bought or requested. Value medium.

### 3.15 Myanmar (MMR), rank 15

- **Now.** Tier 4, national targets.
- **Sources.** 2014 census ethnicity withheld; religion by township published (Census Report vol. 2-C). GAD *Township Profiles 2019* have an ethnic section per township (Open Development Myanmar, public domain; PDFs needing OCR and translation). 2024 census: incomplete coverage, no ethnicity tables. All per `docs/verification/asia_south_east.md`.
- **Boundaries.** geoBoundaries MMR ADM3 (330 townships, MAP/USAID 2019).
- **Approach.** Township targets with `confidence: low`, `stale: true`. Effort L. Value medium-low.

### 3.16 Bangladesh (BGD), rank 16

- **Source.** BBS PHC 2022 *District Reports* (June 2024): ethnic population by upazila (cited by Wikipedia for Rangamati); `pcs.icms.gov.bd/Data/PHC2022/DistrictSeries/Report/<District>.pdf`. Unreachable here (DNS/reset); **owner download** of the CHT and northern districts (Rangamati, Khagrachhari, Bandarban, Sylhet division, Rajshahi division) would cover almost all minorities.
- **Boundaries.** geoBoundaries BGD ADM3 (544 upazilas, BBS/OCHA 2020).
- **Approach.** Upazila targets for the ~50 communities; Bengali residual. Value low-medium (1.65 M), the camps overlay already places the Rohingya.

### 3.17 Thailand (THA), rank 17

- No ethnicity question in any census. Proxies: 2000 census household languages by province (old NSO host dead), IPUMS TH 2000 (1%), Department of Social Development highland community survey (hill-tribe villages), Department of Employment migrant workers by province (monthly). nso.go.th 403 here. Value low-medium; effort L.

### 3.18 Uzbekistan, Tajikistan, Turkmenistan, Mongolia, Afghanistan (rank 18)

- **UZB.** No census since 1989. SIAT (siat.stat.uz, reachable, open API with CSV/XLSX export) has no nationality indicator; the 2025 demographic yearbook PDF did not download. Regional national composition (as of 1 January) has been published in past yearbooks; not confirmed. Boundaries: geoBoundaries UZB ADM2 (199, OCHA 2020).
- **TJK.** 2020 census volumes (national composition by region/district) not found online; stat.tj census page 404.
- **MNG.** 2020 census national report (ethnic groups by aimag; Kazakhs in Bayan-Ölgii) and microdata at nada.nso.mn (licensed). geoBoundaries MNG ADM2 (339 soums, NSO/OCHA 2021).
- **TKM, AFG.** No ethnic data.
- Value low; effort M each where a table is found.

---

## 4. Ranked implementation plan

1. **CHN county IPF** (M). Parse the 31 A0106 tables; match the 2,859 counties to `county0010.gpkg` (code, then Chinese name within the prefecture); IPF per province to the 2020 margins; units = counties, `rescale_group` = province. Check: D for Uyghur/Zhuang/Tibetan by county against the 2000 table; province totals unchanged.
2. **IND village ST placement** (M). Point labels (section 2.2) + `fine_counts` from `shrug_pc11_pca_shrid_st_sc.parquet`. Check: ST share by village in a few blocks of Jharkhand/Odisha/MP; national totals unchanged by construction.
3. **LKA adapter** (S). A6 by DS division on geoBoundaries ADM3.
4. **NPL adapter** (M). Local-level top-10 castes from the saved API answers.
5. **PAK re-match** (M). geoBoundaries ADM3 (2017 tehsils) for the 79 M now drawn at district level.
6. **KAZ districts** (M). Level-2 rows already in hand.
7. **TWN village Indigenous** (S). refine_fine with NLSC village polygons.
8. **IND town languages** (M). Download C-16 City (35 files) and use towns as fine units.
9. **JPN 25-12-t2 parse** (S–M).
10. **PHL adapter** (M), as soon as the owner downloads the PSA table.
11. **KGZ adapter** (M). Fetch the 7 remaining Book III volumes.
12. **VNM district B** and **IDN regency B** (M, L) after IPUMS registration; **KOR adapter** (M) after a KOSIS download.
13. **MYS DUN non-citizens** (S); mukim tables if purchasable.
14. **MMR, BGD, THA, MNG**: targets by township/upazila/province where data can be obtained (L).

Owner actions needed: download the PSA ethnicity Excel (PHL), the MOIS foreign-resident table from KOSIS (KOR), the BBS district reports for CHT/Sylhet/Rajshahi (BGD); register with IPUMS-I (VNM, IDN, PHL municipalities); optionally ask DOSM for the mukim tables (MYS).

---

## 5. Downloads made for this audit

All under `data/raw/<iso3>/fine/` (not committed). 65 MB in all; disk had 4.4 GB free at the end.

| Path | Size | Content | Source | SHA-256 (first 16) |
|---|---|---|---|---|
| `chn/fine/J<pp>A0106.tab.gz` (31 files) | 3.5 MB | 2000 census, county and township × 56 nationalities × sex | Harvard Dataverse, China Data Lab, CC0 (DOIs in the meta file) | per file in `chn2000_township_nationality_meta.json` |
| `chn/fine/chn2000_township_nationality_meta.json` | 0.1 MB | dataset DOIs, titles, county names/codes, file ids, SHA-256 | same | – |
| `chn/fine/county0010/county0010.gpkg` | 7 MB | 2,751 county polygons with GB codes, 2000 and 2010 populations | doi:10.7910/DVN/VKGEBX, CC0 | a53e5b9eac4eb1d8 |
| `ind/fine/shrug_pc11_pca_shrid_st_sc.parquet` | 5.3 MB | PCA 2011 total/SC/ST by shrid (576,158) | SHRUG 2.0, doi:10.7910/DVN/DPESAK (file 10742704), CC0 | 44fd018248ff47bf |
| `ind/fine/shrug_pc11{r,u}_shrid_key.tab.gz` | 6.7 MB | shrid ↔ census village/town codes | same (files 10742612, 10742790) | 8359d37593781f04, a8ea3aa8e37ed2cd |
| `ind/fine/census_villages_pc11_points.parquet` | 17.8 MB | 645,828 census village points with codes, 2011 population | ramSeraph/indian_admin_boundaries release `census-2011`, `Census_Villages.geojsonl.7z` | 74cb821edc289d1f |
| `ind/fine/PC11_TV_DIR.csv.7z` | 3.1 MB | census 2011 town/village directory | same release | 9a8ee60c695ae65b |
| `lka/fine/CPH2024_A6_ethnicity_by_DS.xlsx`, `…A7_religion_by_DS.xlsx` | 0.1 MB | 2024 census ethnicity and religion by DS division | statistics.gov.lk CPH2024 PopulationA/A6, A7 | 1b27e53e0c37d760, e0012c7c463f737e |
| `lka/fine/CPH2024_Final_Eng.pdf` | 21 MB | 2024 census final report (district tables 2012/2024) | statistics.gov.lk | – |
| `npl/fine/nphc2021_api_caste_mt_religion_local.jsonl.gz` | 0.3 MB | top-10 caste/ethnicity, mother tongue, religion by district and local level (one JSON answer per line) | censusapi.cbs.gov.np | – |
| `npl/fine/nphc2021_locations.json` | 0.1 MB | names and ward counts of the 753 local levels, keyed as the API | censusresults.nsonepal.gov.np JS bundle | – |
| `twn/fine/moi_village_indigenous_11510.csv.gz` | 0.3 MB | Indigenous peoples by village, Oct 2026 | data.gov.tw 77052 (opdadm.moi.gov.tw) | f93fd3451df0f2e2 |
| `mys/fine/population_{dun,parlimen}.parquet` | 0.06 MB | citizens / non-citizens by DUN and parliament seat, 2020–2024 | OpenDOSM, CC BY 4.0 | 756e1eaa6f93c5be, 9087771088e00298 |
| `kgz/fine/census2022_book3_*.txt.gz` + `SOURCES.txt` | 0.3 MB | text of Book III for Bishkek and Osh oblast | stat.gov.kg publication archive | in `SOURCES.txt` |

---

## 6. Short summary

- Asia is far coarser than Europe was: 13 of 22 countries are national-target models, and China (1.41 bn) is counted by province.
- **China:** an open CC0 copy of the 2000 census gives all 56 nationalities for 52,735 townships in 2,859 counties, with matching CC0 county polygons. Both are downloaded. Raking them to the 2020 province counts would replace homeland modelling with observed distributions. Within-province D is 0.5–0.8 for the main minorities.
- **India:** village-level ST counts (576k shrids) and village points are downloaded and allow refine_fine placement of 104 M tribal people. Town-level mother tongue (C-16 City, all 7,933 towns) is the next step.
- **New adapters with data in hand:** Sri Lanka (2024 census, 340 DS divisions), Nepal (2021, 753 local levels, top-10 groups via the NSO API), Kazakhstan districts (raw file already has them), Kyrgyzstan rayons (2 of 9 volumes extracted), Taiwan villages (Indigenous, Oct 2026).
- **Blocked here, owner action needed:** the Philippines (PSA, Cloudflare), Indonesia (BPS 403, IPUMS), Korea (KOSIS), Bangladesh (BBS), Vietnam districts (IPUMS).
- **Little to gain:** Thailand, Myanmar, Central Asia apart from KAZ/KGZ, Mongolia and Afghanistan, where no usable ethnic table exists.
