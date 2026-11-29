# Verification: Indonesia, Philippines, Vietnam, Thailand, Iran, Turkey, Egypt

Checked 2026-11-29. Companion table: `asia_se_mideast.csv`.

Evidence labels: **fetched** = I opened the page or file; **search** = search-result snippet only; **memory** = not checked online.

## Access problems found in this container

These hosts block or fail for a plain `curl`. Neither the data pipeline nor this check can fetch them, so their facts below are marked "search".

| Host | Result | Note |
| --- | --- | --- |
| bps.go.id (Indonesia) | 403 | Cloudflare `cf-mitigated: challenge`, on every page |
| psa.gov.ph, psada.psa.gov.ph, rsso*.psa.gov.ph, openstat.psa.gov.ph | 403 | Cloudflare challenge |
| nso.go.th (Thailand) | 403 | Cloudflare challenge. The old `web.nso.go.th` does not resolve (DNS) or returns 502 |
| nso.gov.vn (Vietnam) | 200, then connection reset | Intermittent. `gso.gov.vn` returns 502 |
| amar.org.ir (Iran) | connection reset / timeout | Unreachable |
| data.tuik.gov.tr, veriportali.tuik.gov.tr | 302, then timeouts | `biruni.tuik.gov.tr/medas/` returns 200 |
| censusinfo.capmas.gov.eg | DNS failure | Outside this session's allowed network. Needs allowing in network settings before it can be checked |
| capmas.gov.eg, international.ipums.org, erfdataportal.com, microdata.worldbank.org, dhsprogram.com, irandataportal.syr.edu, iranatlas.gcrc.carleton.ca | 200 | Reachable |

I did not try to get round the 403s. I made one attempt to read Wayback Machine copies of PSA pages, and the session's permission system refused it. I then stopped using archives.

---

## Indonesia (IDN): proposed Tier 2, brief Tier 2

**Best obtainable source:** SP2010 full-count ethnicity (`suku bangsa`, self-declared). At regency level it is only obtainable through the IPUMS International 10% sample.
- IPUMS `ETHNICID`: "indicates the respondent's ethnicity in the 2010 Indonesian sample, whether indigenous or foreign". It is available only for Indonesia 2010. The 2000 sample has ethnicity as source variable `ID2000A_0411`, with different coding. (fetched)
- The id2010a sample also has `ID2010A_LANG` (language spoken at home), `ID2010A_RELIG` and citizenship (fetched). `GEO2_ID` is the regency (kabupaten/kota), harmonised across years, with units under 20,000 people merged into neighbours. A GIS shapefile is provided (fetched).
- The sample density of 10% is from memory.
- BPS official publication: *Kewarganegaraan, Suku Bangsa, Agama dan Bahasa Sehari-hari Penduduk Indonesia* (catalogue 2102032, 23 May 2012, PDF about 4.5 MB). It gives province-level tables (search). URL: https://www.bps.go.id/id/publication/2012/05/23/55eca38b7fe0830834605b35/kewarganegaraan-suku-bangsa-agama-dan-bahasa-sehari-hari-penduduk-indonesia.html (from search results; returns 403 here).
- BPS says SP2010 has 1,331 ethnic codes, which BPS grouped into 633 groups. Javanese are 40.05% (search, BPS news 2015-11-18). Ananta et al., *Demography of Indonesia's Ethnicity* (ISEAS 2015), is the standard reclassification. It is built on BPS tabulations covering 236,728,379 individuals (search).

**Newer data:**
- **SP2020 Long Form DID collect `suku`.** It is self-declared: "Pengisian suku berdasarkan pengakuan responden" (SIRUSA metadata, search). It also collected regional language used in the family and with neighbours. The sample was about 4.29 million households in 268,431 census blocks (search, regional BPS source).
- The only published output is *Profil Suku dan Keragaman Bahasa Daerah Hasil Long Form Sensus Penduduk 2020* (catalogue 2102060, 12 Dec 2024). It profiles **ten** ethnic groups and looks at language diversity by island (search). No regency tables were found.
- A BPS SILASTIK microdata document says the language variables are classed as sensitive and "tidak didiseminasikan secara luas" (not widely disseminated) (search). Regency-level LF2020 ethnicity is not obtainable now. The next step is a request through BPS PST/SILASTIK.
- SUPAS 2015: I could not find an ethnicity item (search on the topic list found none). Could not verify.

**Fallbacks:** SP2010 province tables from BPS (full count), then IPUMS 2000 (`ID2000A_0411`, different coding).

**Licence:** IPUMS allows scholarly research and educational use only. It forbids redistribution and commercial use (search, terms page). BPS terms: not found.

## Philippines (PHL): proposed Tier 2, brief Tier 2

**Best source:** PSA, *Ethnicity in the Philippines (2020 Census of Population and Housing)*, released 3 July 2023 (search).
- Statistical table: "Household Population by Ethnicity, Region, Province, and Highly Urbanized City" (Excel), plus technical notes PDF (search).
- Household population 108,667,043. Tagalog 26.0%, Bisaya/Binisaya 14.3%, Ilocano 8.0%, Cebuano 8.0%, Ilonggo 7.9%, Bikol 6.5%, Waray 3.8%, Kapampangan 3.0%. Foreign ethnicities: 230,917, of which Chinese 102,577. People in NCIP-recognised Indigenous groups: 9.84 m (9.1%) (search).
- Question: each member's "ethnicity by descent/blood relation/consanguinity", asked of all household members on the common household questionnaire (search). The household respondent answers for everyone.
- Municipal figures exist only in some regional special releases: MIMAROPA (e.g. Bulalacao: Hanunuo Mangyan 35.9%; Bongabong special release), CAR (Baguio) and Bicol (search). I found no nationwide municipal table.

**Fallback for municipality level:** IPUMS PH 2010 sample.
- `ETHNICPH` covers 1995, 2000 and 2010 (fetched). It "aims to identify ethno-linguistic groups".
- `MTONGPH` (mother tongue) covers 1990 and 1995 (fetched).
- `GEO2_PH` is the municipality, harmonised, with units under 20,000 people merged (fetched).
- The 10% density is from memory.

**Other notes:**
- PSA also published "language generally spoken at home" for households in 2020 (search).
- 2024 POPCEN/CBMS: whether it collected ethnicity could not be verified.

## Vietnam (VNM): proposed Tier 2, brief Tier 2

**Best source:** *Kết quả toàn bộ Tổng điều tra dân số và nhà ở năm 2019 / Completed Results of the 2019 Viet Nam Population and Housing Census* (GSO, 2020; 842 pp.). I fetched the PDF and read its table of contents.
- Only **Table 1** (total population) goes down to district.
- **Table 2**, "Population by ethnic group, urban/rural, sex, socio-economic region and province/city", stops at **province**. It covers 54 groups plus "Người nước ngoài" (foreigners, 3,553) and "Không xác định" (not determined, 349). Kinh: 82,085,826 of 96,208,984.
- The publication page also says it gives "detailed data … at district" level. That is true only for Table 1.

**District level:** only from the IPUMS 2019 sample.
- `ETHNICVN` covers 1989, 1999, 2009 and 2019. In 2009, Kinh is the only group identified (fetched).
- `GEO2_VN` gives districts for 2009 and 2019, with units under 20,000 people merged (fetched).
- The World Bank catalogue 7107 copy of the same IPUMS subset has 8,236,773 person records and is licensed. It says the long form was an 8.5% sample (fetched).

**Boundary change:** Vietnam abolished the district tier and merged its 63 provinces into 34 on 1 July 2025 (search). Use 2019-vintage district polygons, for example the IPUMS GIS boundary files. Current geoBoundaries may already show the new structure.

**Newer surveys:** the 2024 intercensal survey and the 2024 survey of 53 ethnic minorities (CEMA/NSO, results Dec 2025). No district-by-ethnicity tables were found (search).

## Thailand (THA): proposed Tier 4, brief has no tier

**No census asks ethnicity.** What exists:
- **2010 census** (fetched form): household language is "Thai only / Thai mixed with other languages / Others", with "other languages (specify)". The person-level form records religion and nationality. Published provincial language tables were not found (search).
- **2000 census:** provincial final reports gave named minority languages by province: Malay, Chinese, Khmer, Lao, Vietnamese, Burmese/Mon, hill-tribe languages and others. They also gave religion for 1990 and 2000 and nationality for 1970 and 2000 (fetched: Wikipedia article citing `web.nso.go.th/pop2000/finalrep/*.pdf`). That host no longer resolves.
  - IPUMS `TH2000A_LANGHH`, "the language usually spoken among members of the household", is in the 1% sample (fetched variable page; the 1% density is from memory).
  - A search snippet says the specific "other" languages are only at national level in that source.
  - `GEO2_TH` gives districts for 1990 and 2000 (fetched).
- **2020 census:** postponed because of COVID-19. NSO moved partly to register-based methods (search).
- **2025 census:** held with reference date 1 April 2025. Preliminary results came out in January 2026: 70.3 m population, 26.3 m households (fetched, Nation Thailand). Whether it asked language, ethnicity or nationality could not be verified, because nso.go.th returns 403.
- **Non-census:** *Ethnolinguistic Maps of Thailand* (Suwilai Premsrirat et al., Ministry of Culture and Mahidol, 2004). It surveyed about 65,000 villages in 1992-95 and reports about 89-90% village-level match accuracy (search). It is the best spatial source for ethnolinguistic groups. A PDF copy is on New Mandala. The licence was not found.

Why Tier 4: the large sub-national groups (Isan/Lao, about a third of the population; Northern Thai; Southern Thai; Thai of Chinese descent) are not counted by any source. Only small minorities have proxies: Malay through language or Muslim religion in the deep south, Khmer and Kuy through 2000 language, hill tribes through highland surveys.

## Iran (IRN): proposed Tier 4, brief Tier 4

**Official data:**
- The 2016 census form (IPUMS English copy, fetched and text extracted) asks Q31 Citizenship and Q42 Religion. It has **no language or ethnicity question**.
- IPUMS Iran 2006 and 2011 have no ethnicity or language variable. `RELIGION` and `NATION` exist for 2006. `GEO2_IR` gives sub-provinces (fetched).
- A register-based census is planned for 1405 (2026-27). Its content is unknown (search).

**Best non-state sources:**
1. *Atlas of the Languages of Iran* (ALI, Carleton GCRC; Anonby et al.).
   - Settlement-level language distribution maps, published for about 10 of 31 provinces (search).
   - Page metadata says "Materials are under copyright. Contact admin@gcrc.carleton.ca" (fetched). No bulk download was found.
   - Example: Esfahan 2022, Lori-Bakhtiari 330,000 and Persian 3,900,000 (search).
2. *National Survey of Iranian Values and Attitudes*, wave 3 (1394/2015). Ministry of Culture and Islamic Guidance with the Ministry of Interior, 14,906 face-to-face interviews in all 31 provinces (search). The report PDF (20.8 MB) is on the Iran Data Portal. I did not download it, so whether it has mother-tongue tables by province is unverified.
3. Cultural Council / Va'ezi study, 2008-10: ethnic composition of each of the 31 provinces (search, cited by UNU-WIDER WP 2016/117 and FDD 2021).
4. GAMAAN online surveys: language at home is collected, but no province-by-ethnicity tables were found (search). They are non-probability online samples.

All of these give province shares at best. The basis is `modelled`, with `confidence: low`.

## Turkey (TUR): proposed Tier 4, brief Tier 4

**Official data:**
- 1965 is the last census with mother tongue, published by province. A later ban on publishing such data is cited (search). Mother tongue or second language Kurdish was about 7.5% (MRG, search).
- IPUMS Turkey 1985, 1990 and 2000 carry only citizenship (`TR2000A_NATION`: "the person's country of citizenship", fetched).
- `GEO2_TR` has only 255 confidentialised district groups in 2000, out of more than 900 districts (fetched).

**Non-state sources:**
- **KONDA 2006**, *Biz Kimiz / Social Structure Survey*: 48,000 face-to-face interviews in 79 of 81 provinces. Results are by region. It found 15.7% identifying as Kurdish. A critic argues the core figure is 7.67%, the difference being the definition used (search). The old PDF URL `konda.com.tr/uploads/2006-09-konda-social-structure-…pdf` now returns **404** (fetched), and the report page redirects to the KONDA home page. KONDA 2010 has a regional Kurdish-share map (Wikimedia, search).
- **Turkey DHS** (Hacettepe): the 2013 microdata has mother tongue (World Bank catalogue 3453, search). The 2018 report FR372 exists, but I could not open it (403 via fetch tool). The DHS Program API lists TR surveys up to 2013 only, none with GPS (fetched).
- **Mutlu (1996)**, *Ethnic Kurds in Turkey: a demographic study*, IJMES: province estimates for 1990 built from the 1965 census (search).
- **Zeyneloğlu, Sirkeci & Civelek (2016)**, *Kurdish Studies* 4(1): maps 1945-1965 census language data and uses TDHS 2003 and Census 2000 (search).

**Official proxy:** ADNKS publishes population by province of registration (`nüfusa kayıtlı olunan il`) against province of residence (search). This is the most useful tool for spreading regional Kurdish shares to western cities.

**Other figures:** Syrians under temporary protection are listed by province by the Presidency of Migration Management. Its page returned 500 when tested.

## Egypt (EGY): proposed Tier 3 (majority residual plus modelled minorities), brief has no tier

**Census data:**
- No census asks ethnicity or language. IPUMS `ETHNICEG` exists only for the historical 1848 and 1868 samples (fetched).
- 2017 census: religion (five options: Muslim, Christian, Jewish, Other, N/A) and nationality (search). The 10% microdata is with ERF, licensed for scholarly, research and educational use only, with no commercial use and a required citation of OAMDI 2022 and CAPMAS (fetched).
- IPUMS Egypt 1986, 1996 and 2006 have `RELIGION`, `NATION` and districts (`GEO2_EG`) (fetched).

**Minority estimates, all non-state:**

| Group | Estimate | Source |
| --- | --- | --- |
| Nubians | 200,000 to "3-5 million" | Ethnologue, MRG (MRG says no official figures exist) |
| Siwi Amazigh | 27,000-40,000 | various |
| Beja (Bishari/Ababda) | about 126,000 | Joshua Project |
| Sinai Bedouin | about 340,000 | Joshua Project |
| Awlad Ali | about 609,000 | Joshua Project |

All are from search. Joshua Project is a missionary source.

**What to do:**
- Treat "Egyptian (Arab)" as a residual.
- Place Nubians in Aswan and Kom Ombo, Siwi in the Siwa oasis, and Beja in the Red Sea south as modelled overlays.
- Add foreign nationals from the census, and Sudanese refugees from UNHCR as a displacement overlay.

---

## Brief claims checked

| # | Claim (section) | Verdict | Evidence |
| --- | --- | --- | --- |
| 1 | Vietnam counts 54 officially recognised nationalities (s.3 table) | CONFIRMED | Table 2 of the 2019 results lists 54 groups, plus foreigners and not determined (fetched) |
| 2 | Vietnam and Indonesia are Tier 2 examples (s.6) | CONFIRMED with caveat | District or regency data exist only as IPUMS samples. Official published tables are province level (fetched for VN; search for ID) |
| 3 | Iran and Turkey are Tier 4 examples (s.6) | CONFIRMED | Iran 2016 form has no language or ethnicity item (fetched). Turkey's last language data are from the 1965 census (search). IPUMS Turkey has citizenship only (fetched) |
| 4 | Indonesia: 2010 census ethnicity, possibly through IPUMS; regency; self-ID (s.6) | CONFIRMED | `ETHNICID` 2010 with `GEO2_ID` regency (fetched). Self-declared (search). The regency figures are a 10% sample, not full count |
| 5 | "Indonesia's latest ethnicity data is from 2010" (s.13) | **WRONG** | The SP2020 Long Form collected `suku` and regional language. BPS published a profile of 10 ethnic groups in Dec 2024 (search). 2010 remains the best *obtainable* regency source because LF2020 regency tables are not published |
| 6 | Philippines: Tier 2, 2020 census ethnicity, municipality, self-ID (s.6) | **PARTLY** | 2020 ethnicity was collected for all members (search). The national table stops at province/HUC, and municipal figures appear only in some regional releases. The question asks descent, answered by the household respondent, so the basis is closer to `ancestry` than `self_id`. Municipal level is reachable through IPUMS 2010 (fetched) |
| 7 | Vietnam: 2019 census, 54 groups, district, official category (s.6) | **PARTLY** | 54 groups confirmed. The official ethnicity table is **province** only (fetched TOC). District is possible only through the IPUMS 2019 sample (fetched). Districts were abolished on 1 Jul 2025 (search) |
| 8 | Iran, Turkey: surveys and provincial estimates, province, modelled (s.6) | **PARTLY** | Iran CONFIRMED: province estimates exist (search). Turkey: modern surveys (KONDA, TDHS) report by **region** (12 NUTS1), not province. Province-level data are from 1965 or Mutlu's estimates (search) |
| 9 | Kurds in Turkey are a group the state does not count (s.5) | CONFIRMED | As in row 3 |
| 10 | Amazigh in parts of North Africa not counted (s.5); Egypt's Arabs get a country L3 "Egyptian" | CONFIRMED | No ethnic census item in Egypt. Siwi and Nubian counts are estimates only (search) |
| 11 | IPUMS International has ethnicity, language and religion by second-level unit for many Tier 2 countries (s.6 global datasets) | **PARTLY** | For these seven countries: ID, PH and VN have ethnicity with second-level geography. TH has only a 3-class household language (2000). IR, TR and EG have no ethnicity or language; IR and EG have religion; TR has citizenship only (all fetched). Second-level units under 20,000 people are merged, and the samples are 1-10% |
| 12 | IPUMS allows publishing derived aggregates (s.13) | **PARTLY** | Terms allow publishing research results but restrict use to "scholarly research and educational purposes" and forbid commercial use and redistribution (search). Whether a public dot map counts as allowed is unclear and needs a ruling from IPUMS |
| 13 | DHS surveys have ethnicity with cluster coordinates (s.6) | COULD NOT VERIFY for these countries | DHS Program API: GPS data exist for EG 1992-2014, ID 2003, and PH 2003, 2008, 2017 and 2022. There are no DHS surveys for VN after 2005 or TH after 1987. TR is listed up to 2013, without GPS (fetched). Whether these surveys carry an ethnicity variable was not checked |

---

## Rules in brief sections 3-5 that these countries make unworkable, with proposed changes

1. **Tier 2 definition hides a sample/full-count split** (s.6 tiers).
   - Problem: for Indonesia, the Philippines and Vietnam, official full-count tables stop at province. District or regency counts come only from census microdata samples (1-10%), with small units merged.
   - Proposed change: split Tier 2 into **2a**, official district tables, and **2b**, district estimates from census samples. Add `sample_fraction` and `unit_merging` to `source.yaml`. Treat 2b counts under about 1,000 people as unreliable.
2. **Licence conflict with IPUMS and ERF.**
   - Problem: IPUMS, ERF and World Bank licensed microdata allow scholarly and educational use only, with no redistribution or commercial use. The project's own licence is undecided (s.13).
   - Proposed change: make the owner decide on the project licence before milestone 1. Ask IPUMS whether a public map of aggregated, randomly placed dots is allowed. Until then, mark IPUMS-derived countries `licence_status: pending`.
3. **"Prefer the national statistics office" and "cache raw downloads" (s.6 rules)** cannot be automated for BPS, PSA or NSO Thailand, which use Cloudflare challenges, or for Iran's and Turkey's sites, which reset or time out.
   - Proposed change: add a `manual_fetch: true` field. A person downloads in a browser and records URL, date and SHA-256. The pipeline reads from the cache only.
4. **Majority-as-residual (s.5 "Majority with no ethnic data")** works for Egypt but **fails for Iran, Turkey and Thailand**. Their "majority" hides large uncounted groups: Azeri, Kurd and Lur in Iran; Kurds and Zaza in Turkey; Isan/Lao and Northern and Southern Thai in Thailand.
   - Proposed change: allow the residual rule only where the state counts foreign-origin people and independent sources put the majority above about 85%. Otherwise use the Tier 4 model, even for the majority.
5. **Rule 1 (self-identification) and `basis`.** The Philippines asks ethnicity "by descent", answered by the household respondent.
   - Proposed change: use `basis: ancestry` for the Philippines, not `self_id`. Add a `reporter` field (`self`, `household_proxy`, `enumerator`) to the crosswalk or source metadata.
6. **Generic umbrella categories** such as Philippine "Bisaya/Binisaya" (14.3%), which overlaps Cebuano, Boholano and others, and Indonesian codes that BPS groups as "lainnya".
   - Proposed change: add an explicit "unspecified Visayan" leaf (Rule 7). Do **not** split it by Cebuano or Hiligaynon shares (Rule 8). State this in s.5 so crosswalk authors do not split it.
7. **Religion as proxy:**
   - In Thailand, Muslim religion proxies Malay only in Pattani, Yala and Narathiwat (and parts of Songkhla and Satun). Elsewhere Thai Muslims are mostly Thai-speaking.
   - In Egypt, Copts are a large religious minority, sometimes described as ethnoreligious, and s.5 does not mention them.
   - Proposed change: add Copts to the s.5 ethnoreligious list for an owner decision. The default is no separate leaf, an L4 hidden tag as with Lebanon. Add a rule that a religion proxy must have an explicit geographic scope in the crosswalk.
8. **Contested labels for majority subgroups.** Isan people may call themselves Thai, Lao or Isan, and the Thai state counts none of these.
   - Proposed change: add Thailand to s.5 "Contested and undercounted groups". The default is an "Isan (Lao)" leaf under Lao, modelled by region, with `confidence: low`.
9. **Displacement (s.5)** lists origin countries only. Host countries need the same flag: Turkey (Syrians), Iran (Afghans, with mass deportations in 2024-25) and Egypt (Sudanese since 2023).
   - Proposed change: apply `stale: true` and a displacement overlay to host countries too, using UNHCR or government counts by province.
10. **Boundary vintage.** Vietnam's 2019 districts no longer exist after the 2025 reform. Indonesia's 2010 regencies (497) have since been split to 514 (memory).
    - Proposed change: the `units` table must carry a boundary vintage matching the source year. Prefer source-supplied GIS (IPUMS boundary files) over current geoBoundaries for ingestion, then distribute onto the grid.
11. **"Reference year: latest available"** (s.13) conflicts with obtainability. Indonesia's newest data (LF2020) exist but cannot be used at regency level.
    - Proposed change: "latest *obtainable* at the chosen unit level, with newer national shares used to rescale where published". For example, rescale SP2010 regency patterns to LF2020 national or provincial shares where those are published. This is allowed under Rule 8 because it does not split categories.
