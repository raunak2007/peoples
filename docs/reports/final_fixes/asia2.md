# Final fixes, round 2: Asia (task `asia`)

Files written:

| File | Content |
|---|---|
| `taxonomy/overlays/relocate_idn.csv` | 121 relocate rows for 57 Indonesian groups (2010 census by province) |
| `taxonomy/overlays/convert_asia_han.csv` | 156 admin2 (county) convert rows: Han sub-groups for 2,273 of China's 2,391 gbOpen counties |
| `taxonomy/proposed/final2_asia_new_leaves.csv` | 14 new Han leaves (Wu, Gan, Xiang, Jin, Huizhou, Pinghua, eight Mandarin groups) |
| `taxonomy/overlays/displacement/camps_bgd2.csv` | 31 Cox's Bazar camp rows, replacing those in camps.csv |
| `taxonomy/proposed/final2_asia_overrides.csv` | MMR ← IND language mix, 9 rows (Census of Burma 1931) |

`convert_asia2.csv` (task 2) was **not** written. The lead's extra task asked for county-level Han placement, so
`convert_asia_han.csv` covers both the old core areas and the new Gan, Xiang, Jin, Hui-Chinese, Wu and Mandarin areas.
No code, build or `groups.yaml` change. I checked the work with dry runs of `stage → resolve → overlay.apply` in my
scratch directory (scripts `sim.py` and `sim_bgd.py`). They write nothing to the repository.

## Must-know before building

1. **Code bug in the new admin2 support (blocks every qualified admin2 row).** `pipeline/overlay.py` `_adm2_select`:
   `keep = reg["shapeName"].isin(plain).to_numpy()` returns a read-only array under the installed pandas
   (copy-on-write), so `keep |= ...` raises `ValueError: output array is read-only`. Fix: add `.copy()`.
   I checked my file with that fix: 156 rows select 2,273 polygons, and none is in two rows.
2. **gbOpen calls Guangdong "Guangzhou Province".** All Guangdong rows use that name. Several counties fall in the
   neighbouring ADM1 by representative point:
   - Yongding (Fujian) falls in "Guangzhou Province".
   - Lianshan (Guangdong) falls in Guangxi.
   - Qingpu (Shanghai) falls in Zhejiang.
   - Jingxing and She (Hebei) fall in Shanxi.
   - Feng, Suining and Weishan fall in the wrong province of Jiangsu, Anhui or Shandong.

   I qualified each county with the province the code actually computes, so they resolve correctly.
3. **Relocate changes other groups' national totals** (see §1.4). The size is +3.3M Betawi and −1.2M Minangkabau.
   The cause is `_give_back` in `relocate`, which hands a group's removed slots to *all* other groups outside the
   places. Suggested code fix: give them back to the row's donor groups.
4. **Overlapping places of one group cancel each other** (relocate and camps). `refine` gives a later place's cells
   new labels, so an earlier, overlapping place of the same group loses its labels and its cap drops to ~0. This
   is why only 0.56M Rohingya were in camps (fixed in §3), and why Dani moved only 86k (rows to delete in §1.5).

## 1. Indonesia: placement by province (relocate_idn.csv)

### 1.1 Sources

- **Province counts.** BPS, *Kewarganegaraan, Suku Bangsa, Agama, dan Bahasa Sehari-hari Penduduk Indonesia*
  (Na'im & Syaputra 2011), province tables pp. 36–41. The counts are taken from the "Suku bangsa" sections of the
  Indonesian Wikipedia province articles (id.wikipedia.org/wiki/Jawa_Barat, …), which cite that table. bps.go.id
  answers 403, sp2010.bps.go.id resets the connection, and web.archive.org is unreachable from here.
- **Aceh.** The Aceh table is from Ananta et al. 2015 p. 98, via the same article.
- **East and North Kalimantan.** These use the 2010 census by regency regrouped after the 2012 split (Gunawan
  2024, *Jurnal Ilmu Sosial dan Humaniora*).
- **East Nusa Tenggara sub-groups.** Atoni, Manggarai, Sumba, Solor/Lamaholot, Ngada, Tetun, Rote, Lio, Alor and
  Sawu come from the NTT article, which cites BPS 2011 and Ananta et al. 2015 pp. 62–64.
- **National totals.** These use the same classification as the province tables (the BPS initial classification:
  Javanese 95,217,022; Batak 8,466,969 …). New-classification totals (Ananta et al. 2015 pp. 119–122) are used for
  Malay, Acehnese, Lampung and the homeland groups.
- **Home areas for circles.** Badan Bahasa, Peta Bahasa.
- **Not reachable:** the 2020 long-form census profile (BPS 2024, *Profil Suku dan Keragaman Bahasa Daerah*).

### 1.2 Method

- **Migrant groups get admin1 rows.** These are Javanese, Malay, Madurese, Minangkabau, Banjar, Balinese, Batak
  (Toba and unspecified), Chinese, Bugis (outside South Sulawesi), Dayak, Acehnese and Gorontalo. A row is written
  only for a province where the census share is ≥ 0.01 and the group is currently below it.
  `share_of_group_in_place` = province count / national count, exactly as the brief defines it.
  - **Why only deficit provinces:** if all provinces were listed, the group would already be "inside" and
    `need = Σwants − have_in` would be about 0.
- **Homeland groups get point+radius rows** on their home area, because their province is shared with other
  homeland groups. Examples: Sasak on Lombok, not Sumbawa; Atoni in West Timor; Manggarai, Ngada, Lio and
  Lamaholot along Flores; Karo, Simalungun, Pakpak, Angkola and Mandailing in their Batak home areas; Makassarese
  in the south-west peninsula. One group's places never overlap (see item 4 above).
- **Donors** are the groups whose current count in that province exceeds 1.05 × their census-based target there.
  - Groups without province figures count as donors where their location quotient is < 1.5.
  - Up to 200 donors per row.
  - Osing and Kerinci also take Javanese, Madurese, Malay and Minangkabau as donors. Reason: the census counts
    Osing as Javanese in East Java and Kerinci inside "asal Jambi", so those slots stand in for them.
- **Order:** the big migrant groups first, then homeland groups.

### 1.3 Result (dry run of the full IDN overlay chain)

"misplaced" is ½ Σ_province |map share − census-based share of the group|. "before" is the current map and
"after" includes these rows. National totals are in millions.

| group | total before | total after | misplaced before | misplaced after |
|---|---|---|---|---|
| Javanese | 109.17 | 107.90 | 0.17 | 0.06 |
| Malay | 11.84 | 13.63 | 0.37 | 0.11 |
| Madurese | 9.14 | 9.16 | 0.18 | 0.04 |
| Minangkabau | 8.19 | 7.04 | 0.36 | 0.13 |
| Banjar | 5.29 | 5.40 | 0.49 | 0.12 |
| Balinese | 5.05 | 4.97 | 0.36 | 0.07 |
| Batak Toba | 4.28 | 4.40 | 0.49 | 0.08 |
| Batak (unspecified) | 1.76 | 1.60 | 0.73 | 0.11 |
| Chinese (Han) | 3.68 | 3.19 | 0.41 | 0.33 |
| Bugis | 8.18 | 8.07 | 0.38 | 0.15 |
| Dayak (unspecified) | 1.77 | 1.60 | 0.87 | 0.06 |
| Acehnese | 4.39 | 4.51 | 0.43 | 0.04 |
| Gorontalo | 1.67 | 1.65 | 0.51 | 0.07 |
| Palembang | 2.57 | 2.83 | 0.63 | 0.10 |
| Sasak | 4.07 | 4.01 | 0.47 | 0.02 |
| Atoni | 1.24 | 1.12 | 0.69 | 0.02 |
| Manggarai | 0.97 | 0.88 | 0.64 | 0.09 |
| Sumba | 0.88 | 0.79 | 0.66 | 0.09 |
| Makassarese | 3.43 | 3.53 | 0.31 | 0.05 |
| Mandar | 0.90 | 0.77 | 0.65 | 0.07 |
| Minahasa | 1.61 | 1.56 | 0.36 | 0.08 |
| Nias | 1.37 | 1.19 | 0.59 | 0.23 |
| Karo | 1.33 | 1.12 | 0.47 | 0.16 |
| Mandailing | 1.44 | 1.23 | 0.42 | 0.28 |
| Kaili | 1.02 | 0.92 | 0.53 | 0.11 |
| Kutai | 0.36 | 0.26 | 0.93 | 0.02 |
| Bangka | 0.88 | 0.62 | 0.84 | 0.10 |
| Buton | 1.22 | 1.03 | 0.40 | 0.18 |
| Osing | 0.38 | 0.31 | 0.83 | 0.03 |
| Kerinci | 0.39 | 0.27 | 0.84 | 0.19 |
| Sundanese (rows in relocate_asia) | 41.85 | 41.83 | 0.19 | 0.11 |
| Betawi (rows in relocate_asia) | 8.36 | 11.62 | 0.14 | 0.10 |

All 57 groups improve, and the median "misplaced" share falls from 0.53 to 0.09. Residual gaps:

- **Chinese in Jakarta** (0.11 against 0.23). Jakarta's donor room is used up by the groups placed before them.
- **Sangir, Muna, Gayo and the Batak sub-groups.** The home circles have little map population, so the capacity
  cap of 0.95 × donors binds.

### 1.4 Side effect: national totals drift (please read)

About 7.6M people (2.7% of IDN) change group nationally. The largest changes are Betawi +3.3M (+39%), Malay
+1.8M, Cirebonese +0.5M, Minangkabau −1.2M, and −25 to −31% for Kerinci, Ogan, Bangka, Komering, Kutai, Luwu
and Sangir.

The cause is in the code. Every relocation (including the existing relocate_asia rows) has two effects:

- `_give_back` hands the slots it frees *outside* its places to all other groups there. Betawi in Jakarta, West
  Java and Banten absorb the surplus Javanese, Minangkabau, Batak and Chinese removed from those provinces.
- The named donors lose inside the places.

I tuned the donor lists to reduce the drift. A cap of 30 donors and a 0.1% threshold gave 11.3M with small
groups at +35%; the final setting gives 7.6M. It cannot be removed with rows. The fix belongs in `relocate`:
give the freed slots back to that row's donor groups, so each swap is closed and every total is preserved.
Otherwise, re-scale each group to its pre-overlay national total after `relocate`.

### 1.5 Rows in relocate_asia.csv to change (not duplicated in my file)

- **Delete the overlapping "rest" rows.** Each covers the same group's home circle, so the home circle loses its
  labels and moves almost nobody. Dani moved only 86k (6% of the total), and 10% of Dani are in Papua.
  - `pma.dani` "Papua (rest)"
  - `pma.yali` "Papua (rest)"
  - `pma.asmat` "Southern Papua (rest)"
  - `pma.yapen` "Papua (rest)"
  - `pma.waropen` "Papua (rest)"
  - `pma.wandamen` "West Papua (rest)"
  - `pma.amungme` "Timika": its 45 km circle overlaps the 20 km Tembagapura circle; move it or drop it.

  Without them, the home circles take the whole need.
- **Sundanese (optional replacement, census figures).** Replace the 5 West Java circles with these admin1 rows,
  using 30,889,910 / 2,402,236 / 1,395,025 / 901,087 / 451,271 of 36,701,670:

  | Province | Share |
  |---|---|
  | West Java | 0.8417 |
  | Banten | 0.0655 |
  | Jakarta Special Capital Region | 0.0380 |
  | Lampung | 0.0246 |
  | Central Java | 0.0123 |

  Donors: the surplus groups. The dry run already moves Sundanese from 0.19 to 0.11 misplaced without this
  change, because they are donors outside West Java.
- **Betawi "Tangerang (Banten)" 0.15 → 0.2006.** The census has 1,365,614 Betawi in Banten.
- **Bantenese 0.85 → 0.928.** The census has 4,321,991 of 4,657,784 in Banten. Optional.

### 1.6 Not done or not sourced

| Item | Reason |
|---|---|
| Tomini, Sama-Bajau, Massenrempulu, "other eastern Indonesia" (each ≥ 300k on the map) | No province figure and no single home area. Left as they are. |
| Lampung | Already 0.82 in Lampung against a census share of 0.75. No rows. |
| Musi, Rawas, Enim, Rambang, Lembak, Daya, Mamasa, Selayar (< 300k) | Not placed. |
| Census categories "asal Sulawesi lainnya", "asal Sumatera Selatan" etc. | The split into Toraja, Buton, Tolaki, Muna, Mongondow, Sangir, Kaili, Ogan, Komering, Bangka and Kerinci is not in the province tables. Those rows use the category's home share or judgement (confidence low; notes say so). |
| Gorontalo province | No table. 0.70 is the residual after North Sulawesi, Central Sulawesi and North Maluku. |
| East Nusa Tenggara table | It has an odd row "Asal Kalimantan 678,090" that I ignored. The sub-group counts match the national new-classification totals. |
| Regency-level placement | Would need the BPS regency tables, which are not reachable. I did not use IDN admin2 (item (c) of the extra task). Without regency figures, county polygons would not add accuracy over the circles. |

## 2. China: Han sub-groups by county (convert_asia_han.csv)

### 2.1 Sources

- **Dialect areas.** Language Atlas of China, 2nd ed. (CASS & City University of Hong Kong, 2012). The dialect
  areas, sub-areas (片) and speaker totals are from Xiong Zhenghui & Zhang Zhenxing, "Hanyu fangyan de fenqu",
  *Fangyan* 2008(2):97–108 (PDF, ling.cass.cn). Speaker totals, in 10k:

  | Area | Speakers (10k) |
  |---|---|
  | Northeastern Mandarin | 9,802 |
  | Beijing Mandarin | 2,676 |
  | Jilu Mandarin | 8,942 |
  | Jiaoliao Mandarin | 3,495 |
  | Central Plains Mandarin | 18,648 |
  | Lanyin Mandarin | 1,690 |
  | Jianghuai Mandarin | 8,605 |
  | Southwestern Mandarin | 26,000 |
  | Jin | 6,305 |
  | Wu | 7,379 |
  | Min | 7,500 |
  | Hakka | 4,220 |
  | Yue | 5,882 |
  | Xiang | 3,637 |
  | Gan | 4,800 |
  | Hui | 330 |
  | Pinghua/Tuhua | 778 |

  The paper gives county *counts* per sub-area but not the county names. I assigned counties to the named
  sub-areas, which are named after places, from the Atlas's standard geography.
- **Mixed counties.** Where a county straddles two areas it gets a judgement mix, for example Bobai and Luchuan
  Hakka 0.55 / Cantonese 0.45, or Shaoguan Hakka/Cantonese. These rows are marked low confidence.
- **Shares (the part of Han converted).**

  | Where | Share |
  |---|---|
  | Rural counties | 0.9 |
  | Provincial capitals | 0.8–0.85 |
  | Xinjiang | 0.75 |
  | Qinghai, Inner Mongolia | 0.85 |
  | Beijing city | 0.55 |
  | Shanghai city | 0.45 |
  | Guangzhou | 0.5 |
  | Shenzhen | 0.25 (Cantonese/Hakka/Teochew mix) |
  | Dongguan | 0.3 |
  | Suzhou, Kunshan | 0.45 |
  | Xiamen | 0.5 |
  | Hangzhou, Ningbo | 0.6 |

  The source is the 7th census (2020), residents registered in another province (NBS census yearbook table 7‑2;
  Guangdong 29.62M = 23.5%). The rest stays "Han, sub-group not reported".
- **Special counties.**
  - Hainan's Lingao and Chengmai (Be speakers) and Danzhou (Danzhou dialect) get lower Hainanese shares.
  - The Li autonomous counties get 0.7.

### 2.2 Expected result (current dots, Han in the covered counties)

About 82% of China's Han (1.06bn of 1.29bn) get a sub-group. The table below compares the expected result with
the Atlas speaker totals.

| Leaf | Expected (M) | Atlas speakers (M) |
|---|---|---|
| Southwestern Mandarin | 203.5 | 260 |
| Central Plains Mandarin | 191.2 | 186 |
| Jilu Mandarin | 100.6 | 89 |
| Northeastern Mandarin | 72.1 | 98 |
| Jianghuai Mandarin | 71.1 | 86 |
| Wu + Shanghainese | 69.0 + 12.1 | 74 |
| Jin | 60.1 | 63 |
| Cantonese | 56.4 | 59 (incl. HK/Macao) |
| Gan | 43.1 | 48 |
| Hakka | 32.1 | 42 (incl. overseas) |
| Xiang | 31.2 | 36 |
| Jiaoliao Mandarin | 27.4 | 35 |
| Beijing Mandarin | 21.1 | 27 |
| Lanyin Mandarin | 16.6 | 17 |
| Hokkien | 14.9 | — |
| Teochew | 14.0 | — |
| Foochow | 7.2 | — |
| Hainanese | 5.4 | — |
| Pinghua | 5.1 | 7.8 |
| Henghua | 2.7 | — |
| Huizhou | 2.5 | 3.3 |
| Hokchia | 1.5 | — |

The Min leaves together come to 45.6M against 75M for Min in the Atlas. The Atlas figure includes Taiwan, Min Bei
and Leizhou.

**Left unconverted:**

- Tibet, Taiwan, Hong Kong and Macao polygons (other countries, or Han migrants only).
- Min Bei, Min Zhong and Shaojiang counties of Nanping and Sanming (Fujian).
- The Leizhou peninsula (Leizhou Min).
- Kinmen.

### 2.3 New leaves (taxonomy/proposed/final2_asia_new_leaves.csv, parent eas.han)

- **Non-Mandarin:**
  - `eas.han.wu` Wu. Shanghainese stays the leaf for Shanghai only.
  - `eas.han.gan`
  - `eas.han.xiang`
  - `eas.han.jin`
  - `eas.han.huizhou`, Huizhou (Hui Chinese). Named Huizhou so it is not confused with `eas.hui`.
  - `eas.han.pinghua`
- **Mandarin:** `eas.han.mandarin_northeastern`, `_beijing`, `_jilu`, `_jiaoliao`, `_central_plains`, `_lanyin`,
  `_jianghuai`, `_southwestern`. Beijing and Jilu are separate, as in the Atlas. Merge them if the owner prefers
  one leaf.

Until these leaves are merged, `convert` silently drops them from `to_mix` (it keeps only leaves present in
`groups.yaml`).

### 2.4 Rows the lead must delete from convert_asia.csv

All 28 CHN rows are Han rows, and this file replaces them:

| Line | place_type | place_name | Old row |
|---|---|---|---|
| 2 | point | Chaoshan core | Teochew |
| 3 | point | Meizhou | Hakka |
| 4 | point | Heyuan | Hakka |
| 5 | point | Huizhou | Hakka |
| 6 | point | Shaoguan | Hakka |
| 7 | point | Guangzhou and Foshan | Cantonese |
| 8 | point | Zhongshan | Cantonese |
| 9 | point | Jiangmen (Siyi) | Cantonese |
| 10 | point | Zhaoqing | Cantonese |
| 11 | point | Yunfu | Cantonese |
| 12 | point | Maoming | Cantonese |
| 13 | point | Yangjiang | Cantonese |
| 14 | point | Quanzhou | Hokkien |
| 15 | point | Xiamen | Hokkien |
| 16 | point | Zhangzhou | Hokkien |
| 17 | point | Fuqing | Hokchia |
| 18 | point | Fuzhou | Foochow |
| 19 | point | Ningde (Funing) | Foochow |
| 20 | point | Putian and Xianyou | Henghua |
| 21 | point | Western Fujian | Hakka |
| 22 | point | Southern Jiangxi (Ganzhou prefecture) | Hakka |
| 23 | point | Wuzhou | Cantonese |
| 24 | point | Yulin (Guangxi) | Cantonese |
| 25 | point | Beihai and Hepu | Cantonese |
| 26 | point | Qinzhou | Cantonese |
| 27 | point | Nanning | Cantonese |
| 28 | admin1 | Hainan Province | Hainanese 0.55 |
| 29 | admin1 | Shanghai Municipality | Shanghainese 0.4 |

Keep the HKG and MAC Cantonese rows (lines 30–31) and all non-Han rows.

## 3. Rohingya camps (camps_bgd2.csv)

- **Coverage.** The camps.csv BGD rows already hold every UNHCR settlement figure: 31 Cox's Bazar camps plus
  Bhasan Char, 1,163,074 in total (31 Oct 2026, from the cached portal crawl
  `data/raw/displacement/camps/unhcr_portal_sublocations_2026-12-01.json`). The only portal item without a row is
  "Other Camp", with 369 people. Camp 23 (Shamlapur), Kutupalong RC and Nayapara RC are not listed separately on
  the portal any more, so no camp is missing.
- **Problem.** Every row had a 1 km radius, but neighbouring camp centres are 0.5–0.8 km apart. The circles
  overlap, so:
  - `adjust_camps` rescales shared cells again for each camp;
  - `overlay.camps` re-labels earlier camps' cells, which leaves later camps without donors.
- **Fix.** New radius = min(the area a camp needs at 25,000 people/km², 0.49 × the distance to the nearest camp
  centre). This gives 0.24–0.84 km, and the circles no longer overlap.
- **Dry run of BGD:** 1,120,740 placed in camps, against 556,141 now. 1.21M Rohingya on the map, so about 88k
  remain outside the camps.
- **Delete from camps.csv:** the 31 rows named "Cox's Bazar Rohingya Camp 1E, 1W, 2E, 2W, 3, 4, 4 Extension, 5, 6,
  7, 8E, 8W, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 20 Extension, 21, 22, 24, 25, 26, 27". My file carries
  the same names and figures with the new radii. Keep "Bhasan Char" (3 km, no overlap).
- `pipeline/cells.camp_rows` reads `camps_*.csv`, so without the deletions every camp would be counted twice.

## 4. Indians in Myanmar (final2_asia_overrides.csv)

- **Source.** Census of India 1931, Vol. XI Burma, Report ch. XII (marginal table 5 and para 142), read from the
  burmalibrary.org scan. This is the last census to break Indians down by race or language. No modern breakdown
  was found:
  - the 2014 census did not publish ethnicity;
  - community sources only say that Tamils are now the largest group.
- **1931 counts:** Tamil 149,888 + Chulia (Tamil Muslims) 31,992; Telugu 159,759 + Narsapuri 5,049; Hindustani
  174,967; Bengali 65,211; Oriya 62,585; Malayalam (Kaka 9,441 + Malabari 3,205); Sikhs 10,896 (standing for
  Punjabis); Gujarati 6,469; Deccani (Urdu) 1,190.
- **Excluded:**
  - Chittagonians (252,152), most of whom lived in Akyab and are now counted as Rohingya or Rakhine.
  - Gurkhas (39,532), who are from Nepal.
  - About 45k unidentified others.
- **Shares:**

  | Group | Share |
  |---|---|
  | Tamil | 0.2672 |
  | Hindi | 0.2571 |
  | Telugu | 0.2421 |
  | Bengali | 0.0958 |
  | Odia | 0.0919 |
  | Malayali | 0.0186 |
  | Punjabi | 0.0160 |
  | Gujarati | 0.0095 |
  | Urdu | 0.0017 |

  Confidence is low to medium (1931 composition; the 1960s exodus).
- **No MMR–IND rows existed** in diaspora_overrides.csv, so nothing is replaced.

## Summary for the lead

- **New files:**
  - taxonomy/overlays/relocate_idn.csv
  - taxonomy/overlays/convert_asia_han.csv
  - taxonomy/overlays/displacement/camps_bgd2.csv
  - taxonomy/proposed/final2_asia_new_leaves.csv
  - taxonomy/proposed/final2_asia_overrides.csv
  - this report
- **Delete:**
  - convert_asia.csv lines 2–29 (all 28 CHN Han rows).
  - camps.csv: the 31 "Cox's Bazar Rohingya Camp …" rows (not Bhasan Char).
  - Recommended: relocate_asia.csv's overlapping Papuan rows (§1.5).
- **Code:** `_adm2_select` needs `.copy()` (read-only array). Optionally, change `relocate`'s give-back so
  national totals stay fixed (§1.4).
- **Merge:** the 14 Han leaves before building CHN.
