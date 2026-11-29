# Source verification: India, China, Pakistan, Bangladesh, Japan, South Korea, Myanmar

Checked 2026-11-29. Evidence labels:
- **fetched**: I opened the page or file and saw the fact.
- **search**: the fact comes only from a search-result snippet.
- **memory**: the fact is not verified here.

Reachability was tested with plain `curl -sS -m 20 -o /dev/null -w "%{http_code}"`, with no work-arounds. The one-row-per-country summary is in `asia_south_east.csv`.

## Summary of verdicts

| Country | Brief tier | Proposed | Main change |
| --- | --- | --- | --- |
| India | 3 | 3 | Confirmed. Tribe data reaches district level only. Census 2027 will count caste, but no results exist yet. |
| China | 2 | 2 (conditional) | County nationality data exist only in print provincial yearbooks. The national county volume splits only Han and minorities. Online data stop at province level. |
| Pakistan | 3 | 3 | Confirmed. The data are finer than the brief says (tehsil level) and come as XLSX, but there are only 16 language categories. AJK and GB are missing. |
| Bangladesh | 2 | 2 | Probably confirmed (upazila level, District Reports June 2024), but no primary file could be opened from here. |
| Japan | 3 | 3 | Confirmed. The basis is citizenship, not birthplace. All nationalities are given by municipality, and the licence is CC BY compatible. |
| South Korea | not listed | 3 | The data are better than the brief assumes. They include naturalised citizens by former nationality and children of immigrants by parent nationality. Ethnic Koreans from China are separated. |
| Myanmar | not listed | 2 (low confidence, stale) | Neither census published ethnicity. The GAD 2019 township reports are the only fine-grained source. |

---

## India (IND)

**Main source.** Census of India 2011, Table C-16 *Population by mother tongue*, published by ORGI.
- One catalogue entry per state, e.g. https://censusindia.gov.in/nada/index.php/catalog/10218 (Puducherry) (fetched).
- Levels: India, state, district, tahsil and town (fetched: study description).
- I downloaded the small Puducherry XLSX (66 KB) to check the structure (fetched). Rows give detailed mother tongues under each language, such as Awadhi, Bhojpuri, Marwari, Haryanvi and Gojri under Hindi, with numbered "Others" rows. They are given at taluk level.
- The counts of 270 mother tongues and 121 languages are from memory.
- Access: direct XLSX, no registration. Host returns 200.
- Licence: none found. The footer reads "© ORGI Digital Library, All Rights Reserved" (fetched).

**Tribe source.** A-11 Appendix *District wise scheduled tribe population*, one file per state, e.g. https://censusindia.gov.in/nada/index.php/catalog/43027 (Andhra Pradesh, ST-28-PCA-A11-APPENDIX.xlsx) (fetched).
- It gives individual tribes by district with total, rural and urban counts.
- A-11 proper (e.g. catalog 42948, Uttar Pradesh) gives individual tribes at state level only (fetched).
- I found no table of individual tribes by sub-district (search).

**Next census.** PIB backgrounder "Census 2027: India's First Digital Enumeration Exercise", 25 April 2026 (fetched, https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/apr/doc2026425856601.pdf):
- Phase I (houselisting) runs April to September 2026.
- Phase II (population enumeration) is in February 2027, with reference date 00:00 on 1 March 2027.
- Ladakh and the snow-bound areas of J&K, Himachal Pradesh and Uttarakhand are enumerated in September 2026, with reference date 1 October 2026.
- "Until the 2011 Census, the exercise included the systematic enumeration of only SCs and STs." The Cabinet Committee on Political Affairs decided on 30 April 2025 that Census 2027 will also enumerate caste.
- As of today no language or caste results exist, because population enumeration has not happened. I could not verify whether Phase I was completed on schedule.

**Secondary and fallback sources:**
- C-16 City series: mother tongue by town (search).
- PCA-ST: total ST population by sub-district and village (memory).
- The 2011 Language paper (PDF; search).
- SECC 2011 caste data were never published (memory).
- The Bihar caste survey 2023 gives state-level counts only (memory).

**Problems:**
- The data are 15 years old.
- Tribe counts and mother-tongue counts overlap, and no tribe-by-language table was found to separate them.
- Mother tongues with under 10,000 speakers fall into "Others".
- Census results for three sub-divisions of Senapati district, Manipur, were excluded or estimated in 2011 (memory).

## China (CHN)

**Online (fetched).** The online *China Population Census Yearbook 2020* (中国人口普查年鉴-2020) is at https://www.stats.gov.cn/sj/pcsj/rkpc/7rp/zk/indexce.htm.
- It has 464 XLS tables. Volume 2 is on nationality (第二卷 民族).
- Table 1-4 (各地区分性别、民族的人口, A0104.xls, 80 KB) gives the 56 nationalities by **province**.
- Copyright: © China Statistics Press.
- Host returns 200.

**County level.** *中国人口普查分县资料—2020*:
- Published July 2022, ISBN 978-7-5037-9772-9, RMB 510, print (fetched: NBS book listing).
- Fischer's paper in *EchoGéo* (journals.openedition.org/emscat/6283, fetched) states that this county volume "only presents the minzu data according to a binary of Han and minorities."
- Full 56-group county data are in the **provincial** 2020 census yearbooks: "Except for Sichuan, these include tabulated data for all 56 minzu populations at the county or district level." Sichuan's yearbook goes only to prefecture.
- These are print volumes from China Statistics Press (2022). The author could "only find and access [them] in 2023 and early 2024."
- I found no online copy of any provincial yearbook (search).

**Problems:**
- Getting to Tier 2 means buying or borrowing roughly 31 provincial volumes, and coverage is uneven.
- Minzu is a registered administrative category, not free self-report.
- Han sub-groups are not counted.
- Hong Kong, Macau and Taiwan are excluded.

**Fallbacks:**
- Prefecture-level 2020 communiqués, some of which give minority breakdowns (search).
- Xinjiang Statistical Yearbook: county by nationality, from household registration (memory).
- 2000 and 2010 county products: the 2010 UBC product shows only the minority share (fetched).
- IPUMS China 1990 and 2000 samples with ethnicity (memory).

## Pakistan (PAK)

**Main source.** PBS, 7th Population and Housing Census 2023, Table 11 *Population by mother tongue, sex and rural/urban*.
- XLSX index: https://www.pbs.gov.pk/result-excel/ (fetched). PDF index: https://www.pbs.gov.pk/census/ (fetched).
- Files exist for the national level, each province (KP, Punjab, Sindh, Balochistan) and Islamabad, e.g. `wp-content/uploads/2020/07/table_11_punjab_districts.xlsx` (HEAD 200, 244 KB).
- I extracted the KP district PDF. Each district block is followed by **tehsil** blocks, so the finest unit is tehsil.
- Columns: Urdu, Punjabi, Sindhi, Pushto, Balochi, Kashmiri, Saraiki, Hindko, Brahvi, Shina, Balti, Mewati, Kalasha, Kohistani, Others. KP total: 40,641,120; Others: 1,136,990.
- Licence: none found. The footer reads "© 2026. All Rights Reserved".
- The old `sites/default/files/population/2023/tables/...` URLs from search results now return 404. The site was restructured.

**Problems:**
- There is no Table 11 for Azad Jammu & Kashmir or Gilgit-Baltistan. Whether they were enumerated at all is disputed in secondary sources (search).
- The 15 named languages hide northern languages (Khowar, Gujari, Torwali and others) inside "Others".
- The census was politically contested (memory).

**Fallbacks:**
- 2017 census district tables (memory).
- 1998 IPUMS sample (memory).
- Wikipedia district language lists derived from Table 11 (search).

## Bangladesh (BGD)

**Main source.** BBS, PHC 2022 *District Reports*, published June 2024 (search).
- Search results list copies at `pcs.icms.gov.bd/Data/PHC2022/DistrictSeries/Report/<District>.pdf` (Bandarban, Brahmanbaria, Feni, Narail).
- Wikipedia's Rangamati page (fetched) cites "Population and Housing Census 2022 – District Report: Rangamati (BBS, June 2024)" for ethnicity by upazila. The percentages shown are for Bengali, Chakma, Marma, Tanchangya and others.
- One search snippet says union-level figures also appear. **Could not verify.** If true, Bangladesh would reach Tier 1 for the minority areas.

**Reachability.** I could not open a primary file:
- pcs.icms.gov.bd: proxy CONNECT 502, and DNS fails in WebFetch.
- bbs.gov.bd and bbs.portal.gov.bd: TLS certificate errors (000), and 503 in WebFetch.
- nsds.bbs.gov.bd: 503 over http, reset over https.
- web.archive.org cannot be fetched here.
- The host must be allowed, or someone must fetch the files manually.

**Content (search):**
- Ethnic total: 1,650,159 (2011: 1,586,141).
- Chakma 483,299, Marma 224,261, Tripura 156,578.
- 50 or 51 listed communities.
- Indigenous leaders say the true number is at least 3 million.

**Problems:**
- 99% of the population is the Bengali residual.
- Small groups are likely undercounted.
- Whether Rohingya camps (about 1 million, UNHCR registration by camp) were in the census is **not verified**.
- PDF-only data need extraction.

**Fallbacks:**
- BBS "Ethnic Population Structure of Bangladesh, 2022" (search).
- 2011 Community/Zila series (memory).
- UNHCR camp factsheets at data.unhcr.org (search).

## Japan (JPN)

**Main source.** Immigration Services Agency, *在留外国人統計* (Statistics on Foreign Residents), on e-Stat (statistic code 00250012). File list: https://www.e-stat.go.jp/stat-search/files?page=1&toukei=00250012 (fetched).
- The latest is the end-December 2025 release, updated 2026-07-10.
- Table **25-12-t2** gives nationality × residence status × **municipality** as XLSX table data (6.7 MB; HEAD 200).
- Usage notes (fetched):
  - Taiwan has been counted separately since end 2012.
  - 韓国 and 朝鮮 have been separate since end 2015. 朝鮮 "is not used to indicate a nationality".
  - Municipal codes were added from end 2021.
  - Municipal mergers are reflected at each date.
- About 196 nationalities (search, ISA press release for June 2025).
- Licence: e-Stat terms are based on the Government Standard Terms v2.0. Content "can also be used by following CC BY", and plain numeric data are not copyrighted (fetched).

**Fallback.** 2025 Census basic tabulation, released 2026-09-29 (fetched: stat.go.jp results page). It covers foreign population by nationality for municipalities, with coarser groups (municipal coverage per the 2020 FAQ, search). Small-area (町丁・字) tables are due by May 2027 and give Japanese and foreign totals only (memory).

**Problems:**
- Citizenship only: naturalised Japanese, Ainu, Ryukyuans and the children of mixed marriages are invisible.
- Brazilian and Peruvian nationals are largely Nikkei (Japanese descent) (memory).

## South Korea (KOR)

**Main source.** MOIS, *지방자치단체 외국인주민 현황* (approved statistic 110025). Statistic description: https://www.mois.go.kr/pdf/04statistics-description.pdf (fetched).
- It is built from Statistics Korea's register census and refers to 1 November each year.
- It covers foreign nationals staying over 90 days by nationality, **naturalised citizens by former nationality**, and **children of immigrants by parent nationality**, by local government.
- Cells under 5 people are blinded (*).
- Short-term and irregular stayers are apportioned to si-do and si-gun-gu by ratio.
- The 2025 data were released 2026-10-28: 2,662,967 people, of whom 2,109,057 are foreign nationals, 256,491 naturalised and 297,419 children (fetched: KDI copy of the press release).
- KOSIS lists the series (fetched search page), but I could not resolve its table ID.
- Ages come only in 10-year bands (search: KOSIS Q&A).

**Fallbacks:**
- **Ministry of Justice registered foreigners by region and nationality.** Monthly XLSX, e.g. https://www.moj.go.kr/bbs/immigration/227/597211/artclView.do (fetched, June 2025). It also has an eup-myeon-dong by age file. Licence: **KOGL Type 4** (attribution, non-commercial, no derivatives) (fetched).
- **Statistics Korea migration-background population (이주배경인구), 2024.** It counts migrants' second generation, 397k people (search).
- The census has no ethnicity question (memory).

**Reachability.** kosis.kr, mois.go.kr and moj.go.kr all reset the connection from the container (000). WebFetch worked.

**Problems:**
- Chinese nationals include many ethnic Koreans (조선족, shown separately as 한국계 중국인 in MOJ data; search).
- The licence on the fallback data is restrictive.

## Myanmar (MMR)

**2014 census.** Ethnicity was withheld "indefinitely", while religion was released in 2016 (search; also International IDEA 2022, chapter 1, fetched). I found no evidence of a later release. Respondents had to choose from the official 135-group list (search).

**2024 census.** Ministry of Immigration and Population; final Union Report October 2025 (fetched: DVB article, 27 October 2025):
- Coverage was complete in only 145–152 of 330 townships and absent in 58–62.
- 19.2 million people were imputed.
- The results are "indicative".
- Township data are not widely accessible, and I found no ethnicity tables.
- Rohingya were excluded from both censuses (search, Reuters via the Star).
- Whether the 2024 form asked ethnicity: **could not verify** (68 household questions, search).

**Best obtainable source.** *GAD Township Reports/Profiles 2019*, General Administration Department. The ethnic population section is per township, about 330 townships.
- International IDEA (2022) calls these "the only source of fine-grain ethnicity data" and OCR'd them (fetched). It published no spreadsheet (search).
- Copies are on Open Development Myanmar, e.g. https://data.opendevelopmentmekong.net/th/library_record/township-profiles-of-myanmar-magwe-region (fetched: 25 township PDFs, 2019, "Other (Public Domain)").
- MIMU's site returns 403 from here.
- Data source and method are undocumented (IDEA).

**Proposed tier.** Tier 2 by unit, with `confidence: low`, `stale: true` and basis `official_category`. Fall back to Tier 4 modelling where GAD gives no data, such as Rohingya and conflict townships.

---

## Brief claims about these countries, checked

| # | Claim (section) | Verdict | Evidence |
| --- | --- | --- | --- |
| 1 | China counts "officially recognised nationalities (56)" (§3) | CONFIRMED | Yearbook vol. 2, 56 groups (fetched) |
| 2 | India and Pakistan count "language, religion or caste category only" (§3) | PARTLY | India 2011 counted language, religion and SC/ST only; caste comes in 2027 (fetched PIB). Pakistan counts language and religion, with no caste table (fetched table list). Caste is not a Pakistan variable. |
| 3 | Japan: "birthplace or citizenship only" (§3) | CONFIRMED | Citizenship (fetched) |
| 4 | Japan and Korea majority has no ethnic data, so residual (§5) | CONFIRMED | No ethnicity question (memory). Korea publishes more than citizenship: see claim 5. |
| 5 | Second generation is invisible "elsewhere" (§5) | WRONG for Korea | MOIS counts children of immigrants by parent nationality, and the migration-background statistics count the second generation (fetched, search) |
| 6 | "India has no ethnic census. Use mother tongue" (§5) | CONFIRMED | C-16 (fetched) |
| 7 | "Use detailed mother tongues, not the grouped Hindi total" (§5) | CONFIRMED (feasible) | C-16 rows list Bhojpuri, Awadhi and others at taluk level (fetched) |
| 8 | "Scheduled Tribes override language. Where tribe tables name a group…" (§5) | PARTLY | Named tribes reach district level only (A-11 Appendix, fetched). There is no sub-district tribe table (search) and no tribe-by-language table (could not verify). |
| 9 | "No nationwide caste count has been published since 1931" (§5, §13) | CONFIRMED | PIB 2026: only SC/ST until 2011. Census 2027 enumerates caste from February 2027 and has no results yet (fetched). |
| 10 | "Pakistan … census mother tongue by district" (§5, §6) | PARTLY | Exists, and is finer (tehsil). Only 16 categories. Excludes AJK and GB (fetched). |
| 11 | China Tier 2: "2020 census tabulation by nationality, county" (§6, §13) | PARTLY | The national county volume is Han/minority only. 56 groups by county only in print provincial yearbooks (Sichuan: prefecture). Online data are at province level (fetched). |
| 12 | Bangladesh Tier 2: "2022 census ethnic minority tables, upazila, self-ID" (§6) | PARTLY (likely confirmed) | District Reports June 2024 by upazila (search, Wikipedia citation fetched). Primary not opened. |
| 13 | Japan Tier 3: "foreign residents by nationality, municipality; residual, birthplace" (§6) | CONFIRMED, with a correction | Basis is citizenship, not birthplace (fetched) |
| 14 | Rohingya in Myanmar not counted by the state (§5) | CONFIRMED | Excluded in 2014 and 2024 (search) |
| 15 | Myanmar census shares predate displacement, so `stale` (§5) | CONFIRMED, and worse | 2014 ethnicity was never published. The 2024 census is partial and has no ethnicity tables (fetched, search). |
| 16 | Han sub-groups only where counted (Taiwan, Malaysia, Singapore) (§5) | CONFIRMED for China | No sub-group tables in the yearbook (fetched TOC) |
| 17 | Hui get own leaf, being an official nationality (§5) | CONFIRMED | 56-group tables (fetched) |

## Rules in sections 3–5 that the data make unworkable, with proposed changes

1. **The `basis` list has no `citizenship`** (§4). Japan's and Korea's sources are citizenship, not birthplace, and so are many others such as Gulf statistics.
   - **Change:** add `citizenship` to the basis enum.
   - Label the Japan and Korea crosswalks `citizenship`, not `birthplace`.

2. **"Assign immigrants the ethnic mix of their origin country"** (§5) gives wrong answers for co-ethnic return migrants, who are a large share of these two countries' foreign populations:
   - Joseonjok (ethnic Korean Chinese) and Koryo-saram (Uzbek, Kazakh and Russian nationals) in Korea.
   - Nikkei Brazilians and Peruvians in Japan.
   - 朝鮮 and 韓国 Zainichi in Japan, who are Korean by any source.
   
   **Change:**
   - Where a source separates a co-ethnic category (e.g. MOJ "한국계 중국인"), map it straight to the ethnic leaf.
   - Otherwise ship default `diaspora_overrides.csv` rows for co-ethnic migration (Nikkei in Japan; Koryo-saram and F-4 visa holders in Korea), each with a citation.

3. **"Scheduled Tribes override language"** (§5) has no algorithm. Tribe counts (district) and mother-tongue counts (sub-district) overlap, and no tribe-by-language table was found.
   - **Change:** within each district, assign each named tribe's count first.
   - Remove the same number of people from that tribe's own language where one exists (Bhili, Gondi, Santali, Mundari, Kurukh and so on), then pro rata from the remaining languages.
   - Distribute to sub-districts using PCA total-ST shares.
   - Record the method as `basis: official_category` with `confidence: medium`.

4. **China Tier 2 depends on print acquisition.** The §6 rule "if the best source cannot be obtained, drop a tier" gives no sensible fallback, because China has full data at province level but nothing usable in between.
   - **Change:** add an interim method. Use province 56-group totals online. Use the county Han/minority split if the CPCC volume is bought. Allocate minorities within a province to counties using GeoEPR or homeland polygons, labelled `modelled`.
   - Replace province by province as provincial yearbooks are obtained.
   - Owner decision: budget for buying around 31 provincial yearbooks plus the CPCC volume.

5. **Tiers mix data type and resolution.** Pakistan is Tier 3 (a proxy) yet reaches tehsil level. Myanmar's best source is a Tier 2 type but is administrative and stale.
   - **Change:** record `tier` (what is measured) separately from `unit_level` (resolution) and `confidence`.

6. **Disputed areas** (§12 and §6). Pakistan's tables exclude AJK and GB; India 2011 covers J&K and Ladakh only on the Indian side.
   - **Change:** use a per-territory source table, so a disputed area can take its data from whichever census covered it. Areas with no coverage (AJK and GB mother tongue; Chinese-administered Aksai Chin is uninhabited) fall back to Tier 4.

7. **Uncounted large populations inside Tier 2 countries.** These are Rohingya in Bangladesh's camps (census treatment not verified) and Rohingya and conflict townships in Myanmar.
   - **Change:** allow a Tier 4 "overlay" population inside a Tier 1–3 country, e.g. UNHCR camp counts by camp, with `basis: modelled` or a new `registration` value. Dots go only inside camp polygons.

8. **Licences** (§12). Korea's MOJ data are KOGL Type 4 (non-commercial, no derivatives). India and Pakistan say "All Rights Reserved" with no reuse terms. China's yearbook is © China Statistics Press.
   - **Change:** add a `licence_risk` flag to `source.yaml`. The owner should decide whether published dot positions, which are derived aggregates, count as derivatives. Prefer the MOIS/KOSIS series over MOJ for Korea if its terms are more open (not found).

9. **Rule 9 and "never adopt a state's relabelling"** will be needed for Myanmar. GAD reports use state labels for Rohingya (memory, to be checked during OCR).
   - **Change:** list such label mappings explicitly in the Myanmar crosswalk with `confidence: low`.

## Reachability log (plain curl, 2026-11-29)

| URL | Result |
| --- | --- |
| censusindia.gov.in/nada/... | 200; XLSX HEAD 200 |
| stats.gov.cn/sj/pcsj/rkpc/7rp/zk/... | 200; XLS HEAD 200 |
| pbs.gov.pk/result-excel/ | 200; XLSX HEAD 200 |
| pbs.gov.pk old `/sites/default/files/...` table URLs | 404 |
| bbs.gov.bd, bbs.portal.gov.bd | 000 (TLS "unable to get local issuer certificate" or "self-signed certificate") |
| pcs.icms.gov.bd | 000 (proxy CONNECT 502; not resolvable in WebFetch) |
| nsds.bbs.gov.bd | 503 over http; reset over https |
| e-stat.go.jp | 200; XLSX HEAD 200 |
| kosis.kr | 302 on the first HEAD, then reset (000) on later tries |
| mois.go.kr, moj.go.kr | 000 (reset) |
| data.opendevelopmentmekong.net | 200 |
| themimu.info | 403 |
| dop.gov.mm | 000 (TLS) |
