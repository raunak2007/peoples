# City detail, implementation G: China, Taiwan, Kazakhstan, Kyrgyzstan

Date: 4 December 2026. Plan: `docs/reports/city_detail/audit_asia.md`, ranked steps 1 (CHN), 6 (KAZ),
7 (TWN) and 11 (KGZ). Method and pitfalls as in `impl_a.md`, `impl_b.md` and `impl_bel.md`.
Nothing is committed.

## 1. Summary

| Country | Before | After | Placement now | Build (s, peak RSS) |
|---|---|---|---|---|
| CHN | 31 provinces + GREG | **2,854 units**: 2,706 counties (2000-2010 map), 147 current districts/rests inside 31 merged cities, Hainan rest | 2000 census county mix, IPF-fitted to 2020 province x nationality; GREG inside counties | 1,525 s (1,162 s), 10.7 GB |
| TWN | 368 townships, uniform inside | same counts; dots placed by **village** (7,701) | MOI indigenous peoples by village (Oct 2026) via `refine_fine` | 32 s, 1.4 GB |
| KAZ | 17 regions + GREG | **205 districts** / city administrations (census 2021 level 2) | settlement counts (4,720 located settlements, 88% of people) via `refine_fine` | 44 s, 1.2 GB |
| KGZ | Tier 4, national targets + GREG | **new adapter**: 40 rayons + 13 cities (census 2022 Book III) | uniform inside units | 17 s, 0.8 GB |

- National totals by group:
  - TWN: same stage total; finals unchanged except Vietnamese +6.6% (and Vietnam's minorities lower), which comes
    from Vietnam's origin mix changing since the baseline, not from this change.
  - KAZ: every group of 0.05% or more within ±1%, except Ingush, Armenians and Pontic Greeks (13-20k people,
    +1.6 to +2.3%: resolve dot noise).
  - CHN: province x nationality counts are exactly the 2020 census's, as before; every minority of 0.05% or more
    within ±0.5%; Han in all +0.004%, but Han sub-groups move by -5.3% to +3.9% because the Han convert overlays
    now see the Han where the 2000 counties put them (section 2.5).
  - KGZ: the census 2022 by rayon replaces the national shares: Kyrgyz +0.2%, Uzbeks +1.1%, Russians -0.7%,
    Tajiks -4.2% (rescaling by oblast); Ukrainians -7%, Koreans -5% and Belarusians (9,502) gone, because an adapter
    country gets the second-generation overlay for post-census origins only (section 5.4).
- Core change: one, small and backwards compatible, in `pipeline/regions_lean.py` (section 6).
- One overlay data change: the 7 KGZ rows of `taxonomy/overlays/relocate_cities.csv` were removed (section 5.3).

## 2. China (rank 1)

### 2.1 Data
- **Seed**: China Data Lab, *2000 Population Census Data Assembly*, table A0106 for the 31 provinces (Harvard
  Dataverse, CC0), already downloaded by the audit (`data/raw/chn/fine/J<pp>A0106.tab.gz`).
  2,859 counties x 58 categories in the same order as the 2020 table A0104 (checked by national sums: Zhuang
  16.15 M, Manchu 10.68 M, Hui 9.82 M in 2000).
  - Files are latin-1 text; a county is a 'Total' row plus its township rows. One Zhejiang township line is broken
    in the file (the audit's 3,149) and is dropped; county totals come from the 'Total' rows.
  - County names are aligned with the GB codes listed in each dataset's description (difflib on the two name
    sequences); 6 counties missing from the lists (Kangbao, Liulin, Nenjiang, Yucheng, Chao'an, Nandan) are found by
    name below; two garbled Hubei names (硚口区, 猇亭区) are set by hand.
  - **Hainan's table is empty for 14 counties** (11 with polygons: Dongfang, Ding'an, Tunchang, Chengmai, Lingao and
    the six Li/Miao autonomous counties, plus Xisha; 3.16 M people in 2000, most of Hainan's Li).
- **Polygons**: the audit's `county0010.gpkg` (China Data Lab county map 2000-2010, CC0): 2,751 polygons with GB
  codes and each polygon's 2000 census population.
- **District polygons** inside merged cities: geoBoundaries CHN ADM3 (OSM 2017, already in `data/raw/chn/`).

### 2.2 Matching 2000 counties to polygons (`match_counties`)
1. GB code: 2,442 counties.
2. Chinese or pinyin name within the province.
3. Population: each polygon's 2000 population equals the sum of the table counties it holds, exactly (2,427 of the
   2,434 direct matches are equal; the other 7 are polygons that absorbed a second county). The remaining counties
   are assigned to polygons whose remaining 2000 population equals the sum of a set of them (up to 5), or of all
   unmatched counties of one 2000 prefecture (Guangzhou's 10 districts = 8,524,826).
   Examples: Tianjin Tanggu + Hangu + Dagang = Binhai; Pudong + Nanhui; Chongzuo county = Jiangzhou district.

All 2,859 counties are placed; no table population is left over.

### 2.3 Units
- 2,706 county polygons.
- 32 polygons hold a whole city's districts ("市辖区", 75 M people in 2010: Guangzhou, Hangzhou, Suzhou, Changchun,
  Xiamen, Nanning, Hefei, Nanchang, Ürümqi, Yinchuan ...). In 31 of them the current districts (geoBoundaries ADM3
  whose representative point lies inside, clipped to the city polygon) are units, plus the uncovered rest: 116
  districts + 31 rests. A district is seeded with the 2000 district of the same name (normalised pinyin; aliases
  for renamings and mergers in `DISTRICT_ALIAS`, e.g. Shayibake = Saybagh, Ürümqi Dongshan = Midong, Yinchuan
  Chengqu = Xingqing), else with the city's 2000 mix: 89 of 116 are seeded.
- Hainan's 11 counties without 2000 data are one 'rest' unit.
- 2,854 units in all; every unit owns grid cells.

### 2.4 Fit (`fit`)
Per province, IPF (`pipeline.model_tier4.ipf`, 200 rounds):
- seed: 2000 county x nationality (a split city is one row: the sum of its 2000 districts), blended with 1% of the
  province's 2020 mix (every group may appear in every county; minority migrants since 2000);
- rows: each unit's 2025 grid population (what the build scales the unit to);
- columns: the province's 2020 counts (A0104), scaled to the province's grid population.
- Hainan's rest unit: seed = the province's 2020 mix at its 2000 size minus the counted counties' 2000 counts.
- Split cities: a second IPF shares the city's fitted counts among its districts (seed: district mix x district
  grid population).

Placement inside units stays GREG + urban cells (`regions_lean.model_regions`, D-020): 9,333 classes (was 1,675).
The adapter computes the unit labels once (it needs the units' grid population before fitting) and passes them to
`model_regions` (`ulab`, section 6).

Rows under one person (72% of 511,000 rows, 32,000 people: the 1% blend over 9,333 classes x 58 groups) are turned
into one person with probability equal to their count (seeded). Expected totals are kept. Reason: the first build
was OOM-killed (9.7 GB RSS) in the overlay/sampling phase while other jobs held 5 GB; the overlays split every row
of every label they touch (156 Han convert rows), so rows cost memory there.

### 2.5 Checks

**Totals** (final, after overlays; previous build of 3 Dec 22:03 against this one):
- Total 1,417,732,542 -> 1,417,736,387. Every minority of 0.05% or more within ±0.5% (Zhuang -0.01%, Uyghur
  -0.05%, Hui -0.06%, Tibetan -0.03%, Mongol -0.42%, Korean +0.00%, Li +0.03%); province x nationality counts at
  stage are the 2020 census's, as before.
- Han in all: +0.004%. Han sub-groups move because the Han are now placed by county inside provinces and the
  convert rows select by ADM2 polygon: Beijing Mandarin -5.3%, Xiang +3.9%, Teochew +2.7%, Lanyin +2.6%, Jin +1.8%,
  Southwestern and Northeastern Mandarin -1.4%, Foochow +1.3%, Cantonese +1.2%. Each convert row takes a share of
  the Han inside its ADM2 polygons, so a sub-group's total follows how many Han the new placement puts inside those
  polygons. 9 of 46 groups of 0.05% or more are outside ±1%, all of them Han sub-groups.
- The convert overlays still apply (1,168.6 M people converted, as before 1,168.3 M).

**Between counties.** D of a group against everyone else across a province's units: the 2000 table (counties with
data) | the fit (adapter counts before GREG) | the previous build's dots | this build's dots. Dots are assigned to units on a
0.01° grid.

| Province | Group | Units | 2000 table | Fit | Dots before | Dots after |
|---|---|---:|---:|---:|---:|---:|
| Xinjiang | Uyghur | 96 | 0.72 | 0.70 | 0.50 | 0.70 |
| Xinjiang | Kazakh | 96 | 0.71 | 0.69 | 0.74 | 0.69 |
| Guangxi | Zhuang | 109 | 0.72 | 0.67 | 0.58 | 0.66 |
| Qinghai | Tibetan | 43 | 0.69 | 0.71 | 0.63 | 0.71 |
| Sichuan | Tibetan | 182 | 0.95 | 0.93 | 0.75 | 0.92 |
| Yunnan | Tibetan | 128 | 0.93 | 0.91 | 0.69 | 0.91 |
| Ningxia | Hui | 23 | 0.47 | 0.44 | 0.49 | 0.44 |
| Gansu | Hui | 87 | 0.71 | 0.68 | 0.69 | 0.68 |
| Jilin | Korean | 59 | 0.67 | 0.69 | 0.87 | 0.69 |
| Inner Mongolia | Mongol | 101 | 0.54 | 0.50 | 0.51 | 0.50 |
| Yunnan | Yi | 128 | 0.49 | 0.48 | 0.30 | 0.48 |
| Guizhou | Miao | 87 | 0.48 | 0.46 | 0.48 | 0.46 |
| Hainan | Li | 12 | 0.57 | 0.47 | 0.55 | 0.46 |

The fit keeps the 2000 pattern (slightly lower D: the 1% blend and the 2020 margins); the dots follow the fit.
The GREG model under-segregated Uyghurs, Tibetans, Zhuang and Yi and over-concentrated Koreans in Yanbian.

**Places** (share of the group: 2000 table | fit | dots before | dots after):

| Place | Group | 2000 | Fit | Before | After |
|---|---|---:|---:|---:|---:|
| Kashgar city | Uyghur | 77.4 | 75.3 | 54.5 | 74.5 |
| Hotan city | Uyghur | 82.4 | 80.5 | 57.5 | 80.6 |
| Yining city | Uyghur | 45.5 | 43.8 | 15.3 | 43.3 |
| Ürümqi (city districts) | Uyghur | 13.1 | 12.1 | 18.1 | 12.1 |
| Shihezi | Uyghur | 1.2 | 1.5 | 15.7 | 1.5 |
| Yanji | Korean | 53.5 | 49.1 | 37.5 | 49.1 |
| Longjing | Korean | 65.4 | 61.2 | 63.1 | 61.4 |
| Linxia city | Hui | 45.2 | 45.6 | 29.0 | 45.4 |
| Tongxin (Ningxia) | Hui | 82.9 | 84.7 | 74.5 | 84.7 |
| Yinchuan districts | Hui | 19.1 | 22.4 | 23.4 | 22.4 |
| Baise (Youjiang) | Zhuang | 71.8 | 69.9 | 20.2 | 69.7 |
| Nanning districts | Zhuang | 57.7 | 50.5 | 35.5 | 50.5 |
| Liuzhou districts | Zhuang | 19.1 | 22.4 | 15.7 | 22.6 |
| Xining districts | Tibetan | 2.0 | 2.6 | 6.2 | 2.6 |
| Kangding | Tibetan | 63.5 | 72.0 | 62.6 | 71.7 |
| Shangri-La (Zhongdian) | Tibetan | 40.3 | 42.5 | 43.2 | 42.4 |
| Xilinhot | Mongol | 24.9 | 27.0 | 34.7 | 27.1 |
| East Ujimqin banner | Mongol | 57.8 | 60.1 | 35.9 | 60.1 |
| Hohhot districts | Mongol | 10.9 | 12.4 | 5.4 | 12.4 |
| Wuzhishan (Tongshen) | Li | 58.9 | 59.0 | 49.7 | 58.8 |
| Hainan rest unit | Li | – | 20.4 | 21.8 | 20.6 |

**Ürümqi districts** (Uyghur share: 2000 district | fit | dots, dots in district): Tianshan 20.9 | 18.8 | 18.4
(6,559); Saybagh 12.7 | 11.5 | 11.9 (8,499); Shuimogou 13.3 | 12.1 | 12.1 (5,153); Xinshi 10.9 | 9.9 | 9.8
(10,959); Toutunhe 11.0 | 9.9 | 9.7 (3,892); Dabancheng 7.6 | 7.0 | 7.2; Ürümqi County 6.0 | 5.0 | 4.8. Before,
the whole city had one mix (18%).

**Limits.**
- 2000 shape: where a group grew mostly by migration since 2000 into counties that had none of it (e.g. Uyghur and
  Tibetan migrants in eastern cities), it is spread by the 1% blend only.
- The 2000 Uyghur share of Ürümqi (13%) is kept; the city grew by Han migration, so the fit gives 12% (2020 census
  for the city: not in hand).
- Hainan's Li counties have no 2000 table; the rest unit's Li are placed by GREG inside it.

**Cost.** Build 1,525 s (1,162 s before), 9,333 classes (1,675), peak 10.7 GB for the whole build tree. A first
build with all 511,000 rows was OOM-killed at 9.7 GB while other jobs ran; the second, with rows under one person
thinned (175,000 rows), finished.

## 3. Taiwan

**Data.** The audit's MOI village table (data.gov.tw 77052, 7,781 villages x 16 peoples + Pingpu peoples + not
declared, October 2026; 644,686 indigenous people) and the register's village population (ODRP014, same month,
already used). Village polygons: taiwan-atlas 2021.9.20 `villages-10t.json` (7,701 villages, MOI/NLSC via
jsDelivr, the same package as the township file; the NLSC/TGOS download was not tried again: it answered 403 to
the township request).

**Method** (`village_fine`): counts are unchanged (townships). After the overlays, `refine_fine` places each
township's people on its villages:
- indigenous peoples by the village table (Pingpu peoples -> `CIP|平埔原住民`, as the township crosswalk);
- the non-indigenous registered population (village population minus indigenous) for the residual groups (Hoklo,
  Hakka, Mainlander and the marriage-migrant shares of the crosswalk);
- migrant workers have no village table: they fill each village up to its share of the register.
- Matching: 7,675 of 7,781 register villages by 11-digit code. The 106 villages created since 2021 (0.46 M
  people: Linkou, Zuoying, Taoyuan, Zhongli, Taitung City ...) are spread over their township's 2021 villages that
  left the register, else over all its villages by population.
- 22.6 M people are placed by the village table, 0.6 M filled (migrant workers, overlay additions).

**Checks.**
- Group totals: identical to the previous build except Vietnamese +6.6% (348k -> 371k), Khmer, Muong and other
  Vietnamese minorities lower: that is Vietnam's origin mix (`origin_mix('VNM', destination='TWN')`), which changed
  since the baseline (3 Dec 21:40) through other work; the adapter expands it at run time, so the change is already
  in the stage counts, whose total is identical.
- Indigenous share by village, dots vs table, in townships with 3,000+ indigenous people and 10+ villages:

| Township | Villages | Indigenous | Correlation of village shares | D (table / dots) |
|---|---|---|---|---|
| Taitung City | 35 | 21,720 | 0.93 | 0.28 / 0.29 |
| Hualien Ji'an | 18 | 16,443 | 0.91 | 0.22 / 0.19 |
| Hualien Yuli | 15 | 7,166 | 0.96 | 0.47 / 0.45 |
| Hualien Guangfu | 14 | 6,433 | 0.94 | 0.49 / 0.43 |
| Nantou Ren'ai | 15 | 12,593 | 0.90 | 0.57 / 0.65 |
| Nantou Xinyi | 14 | 8,549 | 0.97 | 0.66 / 0.57 |
| Chiayi Alishan | 12 | 3,403 | 0.95 | 0.64 / 0.67 |
| Hualien City | 44 | 13,511 | 0.54 | 0.16 / 0.19 |
| Taoyuan Guishan | 32 | 8,171 | 0.84 | 0.20 / 0.24 |
| New Taipei Banqiao | 124 | 5,530 | 0.07 | 0.21 / 0.69 |

  Before, every village of a township had the same mix (D = 0 up to dot noise). Where indigenous people are 1-3%
  of a township (New Taipei, Taoyuan, Kaohsiung, Taichung), a village holds 0-5 indigenous dots and the comparison is
  dot noise; the placement weights there are the table's by construction.

## 4. Kazakhstan

**Data.** The census 2021 table 2.1 already in `data/raw/kaz/` (level 2 = 218 districts and city administrations,
level 4 = 7,049 settlements, 45 groups + not stated + other). GeoNames KZ dump (CC BY 4.0, downloaded,
`data/raw/kaz/fine/geonames_KZ.zip`, 2.7 MB) for settlement points. No district polygons with KATO codes exist and
geoBoundaries ADM2 (OSM 2017, 174) predates the 2018-2021 reforms and lacks most city administrations, so it was
not used.

**Method** (`sources/KAZ/adapter.py`):
- Units: the level-2 rows with their own counts; Nur-Sultan, Almaty and Shymkent (whose level-2 rows are city
  districts without settlements) one unit each: 205 units. Labels path (no polygons).
- Settlements are located in GeoNames: normalised name (type prefixes, "им.", ё) inside the settlement's region;
  the candidate nearest the district's anchor (median of its uniquely matched settlements; <= 150 km); second pass
  with similar names (ratio >= 0.8) within 60 km. 4,720 of 7,049 settlements, 87.8% of the settlement population;
  every district has located settlements. Aliases: Байконыр -> Байконур, Косшы -> Тайтобе.
- Every populated cell takes the located settlement of its region (geoBoundaries ADM1 2017) with the smallest
  distance minus radius (0.6 km x sqrt(population/1000), at most 20 km, doubled on built-up cells for towns); the
  unit is that settlement's district. Nur-Sultan and Almaty: their ADM1 polygons.
- `rescale_group` = region (D-014): district areas hold the census population only roughly (grid/census median
  0.97; Karaganda city 0.72 against Bukhar-Zhyrau 2.7), so counts are kept between districts and only regions are
  scaled.
- Fine placement: settlement x group counts as `fine_counts`; 15.8 M people placed by settlement, 4.9 M filled
  (the three big cities, overlay additions).

**Checks.**
- Totals: every group of 0.05% or more within ±1% of the previous build, except Ingush +1.6%, Armenians +1.8%,
  Pontic Greeks +2.3% (13-20k people: 3 dots of resolve noise).
- D across the 205 districts (census table | previous build's dots | new dots): Russians 0.445 | 0.485 | 0.444;
  Germans 0.468 | 0.559 | 0.466; Ukrainians 0.503 | 0.583 | 0.501; Kazakhs 0.363 | 0.417 | 0.363; Uzbeks
  0.786 | 0.769 | 0.783; Uyghurs 0.769 | 0.756 | 0.769.
- District shares (census | before | after): Uzbeks in Sairam district 65.9 | 15.4 | 66.3%; in Kentau 26.0 | 46.8 |
  26.1%; Uyghurs in Uygur district 55.4 | 72.8 | 56.0%, in Enbekshikazakh 17.6 | 14.1 | 17.8%; Russians in Karaganda
  city 32.8 | 43.0 | 33.0%, Ust-Kamenogorsk 45.9 | 61.2 | 46.0%, Petropavl 54.3 | 57.3 | 54.5%.
- Inside districts, share of the district's group by settlement (settlements with 20+ dots), dots vs table:
  Sairam (Uzbeks) correlation 1.00, D 0.68 / 0.68; Saryagash 0.98; Keles 0.98; Uygur district (Uyghurs) 1.00;
  Panfilov 1.00; Enbekshikazakh 1.00, D 0.63 / 0.62; Kostanay district (Russians) 0.99.

## 5. Kyrgyzstan

### 5.1 Data
- NSC *Census 2022, Book III* (9 volumes). The audit had text for Bishkek and Osh oblast. The other 7 volumes were
  fetched from the stat.gov.kg publication archive (5-12 MB PDFs, text extracted with `pdftotext -layout`, gzipped
  text kept, PDFs deleted; hashes in `data/raw/kgz/fine/SOURCES.txt`). On the publication page each caption sits
  next to the following item's link; volumes were identified by their title pages (two of the links are Book II
  parts 1 and 3).
- Licence: the site's terms page: CC BY-NC-SA 4.0 for all materials (licence_risk medium: non-commercial).
- Table 3.2 (largest groups per rayon and city). Parser `parse_volume`; all 7 oblasts add up from their rayons and
  cities; national sum 6,936,156 (census resident population).
- Boundaries: geoBoundaries KGZ ADM2 (2010, 41: 40 rayons + Tokmok; Ait-Matov = Kara-Buura) and ADM1, downloaded.
  City points: GeoNames KG.

### 5.2 Units and counts
- 40 rayons + Tokmok (polygons) and 12 cities as circles around their GeoNames point (radius from population at
  4,000 per km²: Bishkek 9.4 km, Osh 5.3 km, small towns 1.4-2.6 km), drawn after the rayons.
- `rescale_group` = oblast (Bishkek with Chuy, Osh city with Osh oblast).
- "Other" in a rayon is spread over the oblast's groups not listed for that rayon, by what the oblast table leaves
  after its rayons' listed counts (plus the oblast's own "other"). Bishkek's and Osh's "other" ->
  `unk.other_unspecified`.
- "Peoples of India and Pakistan" (students, 2,443): IND and PAK origin mixes 2:1 (an assumption; stated).

### 5.3 Overlay rows removed
The first build moved 237,286 Uzbeks (`overlay_relocate`): the KGZ rows of `relocate_cities.csv` (written for the
national model) want 96% of Uzbeks inside three circles around the Osh, Jalal-Abad and Batken belts, more than the
census rayons put there, and swapped Uzbeks in from elsewhere (D across units 0.72 against the census's 0.63).
With rayon counts from the same census these rows are redundant; all 7 KGZ rows were removed (the four other rows
already missing from that file in the working tree are another agent's).

### 5.4 Checks
Second build (without the relocate rows): 17 s, 0.8 GB.

National totals (previous build = national shares x grid population + overlays):

| Group | Before | After | Change | Why |
|---|---:|---:|---:|---|
| Kyrgyz | 5,606,572 | 5,615,418 | +0.2% | |
| Uzbek | 1,026,021 | 1,037,383 | +1.1% | grid/census ratio differs by oblast (rescale by oblast) |
| Russian | 295,256 | 293,260 | -0.7% | |
| Dungan (`eas.hui`) | 68,467 | 67,806 | -1.0% | |
| Tajik | 62,471 | 59,851 | -4.2% | Batken has a lower grid/census ratio than the country |
| Kazakh | 29,587 | 28,989 | -2.0% | same, plus second generation (below) |
| Ukrainian | 22,031 | 20,443 | -7.2% | the national model got the second-generation overlay for 23 origins (42,700 added from UN DESA stock); an adapter country gets it only for post-census origins (1 origin, 17,400 added) |
| Korean | 6,272 | 5,942 | -5.3% | same |
| Belarusian | 9,502 | 0 | | only from that overlay; the census rayon tables fold Belarusians into "other" |

D across the 54 units (census table | previous dots | new dots): Uzbeks 0.629 | 0.688 | 0.628; Russians 0.597 |
0.635 | 0.598; Dungans 0.836 | 0.486 | 0.834; Uyghurs 0.545 | 0.437 | 0.547; Tajiks 0.695 | 0.594 | 0.686.

| Unit | Group | Census | Dots before | Dots after |
|---|---|---:|---:|---:|
| Bishkek | Russians | 10.0% | 7.5% | 10.0% |
| Osh city | Uzbeks | 38.2% | 44.3% | 38.3% |
| Aravan rayon | Uzbeks | 57.9% | 52.9% | 57.7% |
| Suzak rayon | Uzbeks | 35.7% | 44.5% | 35.8% |
| Alay rayon | Uzbeks | 0.0% | 1.4% | 0.0% |
| Tokmok | Dungans | 12.4% | 0.0% | 12.5% |
| Ysyk-Ata rayon | Dungans | 15.3% | 2.5% | 15.2% |
| Karakol | Russians | 12.4% | 1.7% | 12.1% |
| Batken rayon | Tajiks | 0.2% | 6.6% | 0.1% |
| Leilek rayon | Tajiks | 6.5% | 7.7% | 6.4% |

## 6. Core change

`pipeline/regions_lean.py`:
- new `unit_labels(cells, units, max_km=50, block_rows=512)`: the unit rasterisation and lean fill of
  `model_regions`, as a function;
- `model_regions(..., ulab=None)`: optional precomputed unit labels; when given, rasterisation and fill are skipped
  (checked against the cells and units). Default behaviour unchanged. Used by CHN, which needs each county's grid
  population before fitting. `pytest tests/` passes (22).

Not touched: `overlay.py`, `resolve.py`, `origin.py`, `build.py`, `finesplit.py`.

## 7. What remains
- **CHN townships**: 52,735 townships are in hand (same files) but have no polygons. Township seats from OSM
  (Overpass is not reachable from here) or a township boundary set would allow `refine_fine` inside counties.
- **CHN 2010/2020 county tables** (print only) would replace the 2000 shape; the IPF leaves migration since 2000
  to the county growth (e.g. Ürümqi's Uyghur share stays at its 2000 level, 12%).
- **CHN Hainan**: the 11 empty counties (Li areas) are one unit placed by GREG; another 2000 table (A0101 or the
  2010 county map's attribute table) might give at least their Li counts.
- **KAZ**: 2,329 settlements (12% of people) not located; a Kazakh-name pass or OSM points would add them.
  Nur-Sultan, Almaty and Shymkent districts have counts but no polygons.
- **KGZ**: city polygons (OSM) instead of circles; Bishkek's four districts (in the table) need polygons; within
  rayons placement is uniform (GREG could be added with `model_regions` and a rescale group per class).
- **TWN**: statistical-area table (data.gov.tw 18645, ~450 people) for the cities' indigenous residents.
- Disk: 3.8 GB free at the end; new raw data of this step about 10 MB.

## 8. Files
- Changed: `sources/CHN/{adapter.py, NOTES.md, source.yaml}`, `sources/TWN/{adapter.py, NOTES.md, source.yaml}`,
  `sources/KAZ/{adapter.py, NOTES.md, source.yaml}`, `sources/KGZ/NOTES.md`, `pipeline/regions_lean.py`,
  `taxonomy/overlays/relocate_cities.csv` (KGZ rows).
- New: `sources/KGZ/{adapter.py, crosswalk.csv, source.yaml}`, this report.
- New raw data (not committed): `data/raw/twn/fine/taiwan-atlas-2021.9.20-villages-10t.json` (4.2 MB),
  `data/raw/kaz/fine/geonames_KZ.zip` (2.7 MB), `data/raw/kgz/geoBoundaries-KGZ-ADM{1,2}.geojson` (2.1 MB),
  `data/raw/kgz/fine/census2022_book3_*.txt.gz` (7 new volumes, 1 MB), `data/raw/kgz/fine/geonames_KG.zip`.
- Build outputs: `data/stats/{CHN,TWN,KAZ,KGZ}.json`, `data/dots/*.parquet`, `data/interim/*`. Tiles not rebuilt.
