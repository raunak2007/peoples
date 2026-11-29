# Verification: Africa (Nigeria, Ethiopia, DR Congo, Tanzania, South Africa, Kenya, Sudan, Uganda)

Checked 2026-11-29. Evidence codes: **F** = fetched (I opened the page or file), **S** = search snippet only, **M** = memory.
Reachability means a plain `curl -sS -m 20 -o /dev/null -w "%{http_code}"` from this container. I did not work around any block.
Licence details for the cross-country datasets (DHS, SIDE, GeoEPR, IPUMS, Afrobarometer, Murdock) are in `global.md`. This file covers only what matters for these eight countries.

## Summary of tier changes

| Country | Brief | Proposed | Why |
|---|---|---|---|
| Nigeria | 4 | 4 | Confirmed. But the 2023-24 DHS has **307 coded ethnic groups** with GPS, far richer than the brief assumes. |
| Ethiopia | 2 (woreda) | 2 (zone) | Published 2007 tables stop at **zone or special wereda**. Woreda data exists only in the IPUMS 10% microdata. |
| DR Congo | 4 | 4 | Confirmed, with the weakest survey categories: only **9 macro-clusters**, and the 2023-24 DHS dropped ethnicity. |
| Tanzania | not listed | 4 | No census ethnicity, no DHS ethnicity, SIDE has religion only, and EPR codes religion blocs. Lowest-confidence country. |
| South Africa | 1 (2022, small area) | 1, but **2011 SAL base** | 2022 small-area data is not released. 2022 undercount was 31%. 2022 asked household language, not first language. |
| Kenya | 2 to 4 | 4 | The census publishes national totals only (S; KNBS unreachable). There are no public county tables, and no ethnicity in the IPUMS samples. |
| Sudan | not listed | 4, stale | The 2008 census deleted the ethnicity question. No DHS since 1990, no SIDE. War displacement since 2023. |
| Uganda | implied 2 | 2 | Published tables are national only. **IPUMS 2014 has ethnicity by sub-county**, which is the only sub-national route. |

---

## Nigeria (NGA): Tier 4 (brief 4, unchanged)

**Best source:** Nigeria DHS 2023-24 (`NG2024DHS`). Women's variable `v131` "Ethnicity" has **307 categories**; men's `mv131` has 221 (F: World Bank DDI export 8029). GPS cluster data exists (F: DHS API, characteristic 26).
- The earlier NDHS 2018 coded only 12 groups (Ekoi, Fulani, Hausa, Ibibio, Igala, Igbo, Ijaw/Izon, Kanuri/Beriberi, Tiv, Yoruba, Other, Don't know) (F).
- The DHS API also lists an `NG2025DHS` released 2026-11-20. I did not examine it.

**Fallbacks**
- **SIDE:** ethnic layers for 2008 (11 groups), 2010 (36 groups, from the 2010 MIS) and 2013 (24 groups) (F, metadata CSV).
- **GeoEPR 2021:** 6 groups. "Hausa-Fulani and Muslim Middle Belt" is a single group at 29% (F).
- **Afrobarometer:** Round 9 includes Nigeria (S).
- **Murdock** (Nunn v2, Feb 2025) and GREG for polygons.

**Census:** Ethnicity and religion were left off the 1991 census. In 2005 the National Council of State resolved to keep them off the 2006 census "as it was not on the questionnaire for the 1991 census" (S: IRIN, NBC, wwrn). No census has been held since 2006. As of July 2026 the NPC says only the president can set a date (S).

**Access and licence:** DHS registration with project approval, plus extra terms for GPS. No redistribution of micro data, no commercial use, and no results that identify communities (F: dhsprogram.com terms page via curl).

**Reachable:** dhsprogram.com 200; microdata.worldbank.org 200; nigerianstat.gov.ng 200; nationalpopulation.gov.ng **000 (TLS certificate verification failed)**.

**Brief claims**

| Claim | Verdict | Evidence |
|---|---|---|
| Sec. 3: "Nigeria (no ethnic count since 1963)" | **PARTLY** | 1991 and 2006 omitted ethnicity (S). I did not verify that 1963 was the last census to publish ethnicity (M: 1963 published ethnic tables; 1973 results were annulled). |
| Sec. 5: "No data at all (Nigeria…)" | **WRONG in spirit** | No census data, but DHS 2023-24 has self-reported ethnicity with 307 codes and GPS (F). This is survey data, not "nothing". |
| Sec. 6 table: Tier 4; DHS, GeoEPR, SIDE; modelled | **CONFIRMED** | All three cover Nigeria (F). |

---

## Ethiopia (ETH): Tier 2 (brief 2; unit corrected from woreda to zone)

**Best source:** CSA, *2007 Population and Housing Census, Statistical Report* for each region, Part I. Table 3.1 is "Population by Urban-Rural Residence, Sex, and Ethnic Group: 2007". It is printed once for the region and once for **each zone and special wereda**.
- I downloaded and parsed the Oromia Part I (530 pp.; region plus 20 zone panels) and the SNNPR Part I (442 pp.; region plus zones and 8 special weredas) (F).
- There is **no woreda (wereda) ethnicity table**.
- The PDFs are the CSA's own reports, hosted by the World Bank Microdata Library: https://microdata.worldbank.org/catalog/2747/related-materials. That page lists Part I to IV for Amhara, Oromia and SNNPR, plus single reports for the other regions and the national report (F).
- The tables are text PDFs; `pdftotext -layout` extracts them cleanly.
- About **90 categories**: the Oromia region panel has 91 rows, including "Other Foreigners" (F).
- Basis: self-identification. The question was "What is (NAME'S) ethnic group?", coded from a list of nations and nationalities (F, report text).

**Woreda level:** IPUMS International 2007 sample, 10% of households, 7,434,086 persons. It has the source variable `ET2007A_ETHNIC` "Ethnic group" and `GEO3_ET2007` "Wereda 2007" (F: IPUMS sample variable list and World Bank DDI 2747).
- Note in the DDI: only one-fifth of households got the long form, so most variables cover 20% of people. Ethnic group was on the short form (S, World Bank catalog), so it should cover the full 10%. I did not confirm this from codes.
- Licence: IPUMS terms (scholarly use only, non-commercial, no redistribution).

**Other inputs**
- DHS 2016: `v131` has 92 categories, 645 clusters, GPS (F).
- DHS 2024-25: `v131` is **"NA"**, so ethnicity was dropped (F).
- SIDE: ethnic layers for DHS 2000, 2005 and 2011. The metadata labels them 1992, 1997 and 2003 in the Ethiopian calendar (F).
- MTONGET (mother tongue) is available in IPUMS for 1994 and 2007 (F).

**Reachable:** microdata.worldbank.org 200 (PDFs downloaded); www.statsethiopia.gov.et **000 (proxy CONNECT 502)**; ess.gov.et **000 (TLS failure, then connection reset)**.

**Problems**
- The data is 19 years old. The fourth census has been postponed repeatedly and was still not held as of June 2026 (S, Addis Fortune).
- Zones and regions have been redrawn since 2020 (Sidama, South West, South Ethiopia, Central Ethiopia) (M). Use 2007 boundaries; IPUMS publishes GEO2/GEO3 2007 GIS files (F, variable descriptions).
- Large conflict displacement (Tigray, Amhara, Oromia). Treat as `stale: true` (M).

**Brief claims**

| Claim | Verdict | Evidence |
|---|---|---|
| Tier 2, "2007 census ethnicity", unit **Woreda** | **PARTLY** | Published tables are by zone or special wereda (about 85 units; F). Woreda only via IPUMS microdata (F). |
| Sec. 3: Ethiopia counts "Ethnic group or tribe" | **CONFIRMED** | 2007 question text (F). |

---

## DR Congo (COD): Tier 4 (brief 4, unchanged)

**No census ethnicity.** The last census was in 1984. RGPH-2 is in preparation: donors met in March 2026, the AfDB pledged $80 million, and census mapping in Kinshasa was due to start on 21 Sept 2026 (S).

**Survey inputs**
- **DHS 2013-14** (`CD2013DHS`, GPS) and **DHS 2007**: ethnicity is coded as **9 ethno-regional clusters**, for example "Bakongo nord & sud", "Basele-K, Man. et Kivu", "Kasai, Katanga, Tanganika", "Cuvette central" and "Ubangi et Itimbiri". These are SIDE's layers (F, SIDE metadata).
- **DHS 2023-24:** `v131` is "NA". "Native language of respondent" (`v045c`) has only 5 codes (French, Kikongo, Lingala, Swahili, Tshiluba) (F, WB DDI 7852). So the newest survey has **no usable ethnicity**.
- **GeoEPR 2021:** 12 groups. The largest are Mongo 16% and Bakongo 10.3%; Luba Kasai, Lunda-Yeke and others follow (F).
- **Afrobarometer:** does not cover DRC. The R9 list has Congo-Brazzaville only (S).
- **Murdock** covers DRC.

**Reachable:** ins-rdc.org **403**; icr.ethz.ch 200; dhsprogram.com 200.

**Problems**
- No national group totals of any kind.
- The survey categories are macro-clusters. Under rule 8 they cannot be split into the roughly 250 groups usually cited for DRC, so the map would show 9 to 12 survey or EPR categories plus Murdock polygons with no counts.
- Eastern conflict displacement.

**Brief claims**

| Claim | Verdict | Evidence |
|---|---|---|
| "No census since 1984" | **CONFIRMED** | S (multiple 2026 news items). |
| Sec. 5 "No data at all (DR Congo)" | **PARTLY** | Only 9-cluster DHS/SIDE data. The newest DHS lacks ethnicity (F). |

---

## Tanzania (TZA): Tier 4 (not in brief)

**No census ethnicity.** The 2022 PHC person questionnaire has citizenship, place of residence and birthplace, and literacy languages, but **no tribe, ethnicity or mother-tongue question** (F: questionnaire PDF on unstats.un.org, grepped).
- Minority Rights Group: the 2022 census "did not disaggregate for ethnicity or religion" (S).
- The IPUMS 2012 sample has no ethnicity variable (F, sample variable list).

**No DHS ethnicity:** `v131` is "NA" in the 2022 DHS-MIS (F, DDI 6102). DHS staff state that the TDHS 2010 did not collect ethnicity (S, user forum).

**SIDE:** Tanzania has **religion layers only** (1999, 2004) (F).

**GeoEPR:** "Others Mainland (Christians and traditional religions)" 60.3%, "Mainland Muslims" 36.1%, Shirazi, Maasai, Zanzibar Arabs (F). These are religion blocs, not ethnic groups, so they are unusable as L3 groups.

**Remaining inputs**
- Afrobarometer: Q84A "ethnic group or tribe" in the 2022 Tanzania survey (S, World Bank catalog). Respondent-level data needs a request. Geocoded data covers only R1-6 (F).
- Murdock and GREG polygons.

**Reachable:** nbs.go.tz 200; microdata.nbs.go.tz 200; afrobarometer.org 200.

**Brief question: "census never asks ethnicity?"** **PARTLY.** Recent censuses (2002, 2012, 2022) do not ask; 2022 was checked (F). The 1967 census did record tribe (M, not verified), so "never" is too strong. Either way, no usable recent count exists.

---

## South Africa (ZAF): Tier 1 (brief 1), but the base must be 2011, not 2022

**What 2022 actually released (F)**
- **10% sample** (DataFirst catalog 982), CC BY 4.0. The lowest geography is the **local municipality**. "The SAL data is only available on request directly from StatsSA." The variables include `P07A_POP_GROUP` and **`P08_LANGUAGE` = "Language mostly spoken in the household"** (DDI).
- **CASD district profiles 2022** (catalog 1131): Stats SA "has not released the Census 2022 Community Profile data (at the level of Main Place, Sub-place and Ward)".
- **Census dissemination app** (census.statssa.gov.za): its backend lists geo levels National, Province, Municipality, Main place, District only. Population group and language are separate one-way reports, not a cross-tab (F, API `GeoLevels/getAll`).
- **Ward-level Small Area Population Estimates 2022** (age, sex, population group; raked or IPF estimates on 2020 wards; technical note Nov 2025) (S). Language is not included, and these are estimates, not counts.

**Undercount:** The 2022 PES net undercount was **31.06%** for persons and 30.49% for households, against **14.6% in 2011** and about 17% in 2001 (S: Daily Maverick, The Conversation, SAMRC report).
- By group, the final figures were 24.86% for White and 42.10% for Indian/Asian; preliminary figures had been much higher (S).
- The published results are adjusted, and demographers warn that sub-provincial use is unsafe (S).

**2011 alternative (F)**
- **Census 2011 Community Profiles** (DataFirst catalog 517) has SAL-coded files `population-group` (Black African, Coloured, Indian or Asian, White, Other) and `language` (Afrikaans … Xitsonga, Sign language, Other, Unspecified, Not applicable).
- These are **separate marginals per SAL, not a population-group by language cross-tab**.
- The 2011 10% sample (catalog 485, CC-BY) has person-level `P05_POP_GROUP` × `P06A_LANGUAGE` (first language) at **municipality** level.
- SuperWEB2 (superweb.statssa.gov.za, 200) may allow SAL cross-tabs, but I could not verify that.

**Reachable:** datafirst.uct.ac.za 200; superweb.statssa.gov.za 200; census.statssa.gov.za 200 (JavaScript app); **www.statssa.gov.za returns 200 with a 212-byte Incapsula JavaScript challenge page, so its PDFs cannot be fetched by script** (recorded, not bypassed).

**Proposed method**
1. Use the 2011 SAL marginals (about 84,900 SALs, M) as the spatial base.
2. Within each municipality, run IPF to the 2011 municipal group × first-language cross-tab.
3. Rescale municipal totals by population group to the 2022 10% sample, which is CC BY.

**Brief claims**

| Claim | Verdict | Evidence |
|---|---|---|
| Tier 1, "2022 census population group by first language", unit **small area** | **WRONG** | 2022 SAL or ward data is not public. 2022 asked household language, not first language. Public 2022 data stops at municipality (microdata) or main place (marginals) (F). |
| "2011 as fallback" | **CONFIRMED, upgrade to primary** | 2011 SAL marginals are downloadable (F). |
| Sec. 13: "2022 census had a large undercount" | **CONFIRMED** | 31.06% vs 14.6% in 2011 (S). |
| Sec. 5: split "Black African" by first language "from the same source" | **PARTLY** | Possible at person level only in microdata (municipality). At SAL only the marginals exist, so IPF is needed (see rule issues). |
| Sec. 3: South Africa counts race | **CONFIRMED** | Population group variable (F). |

---

## Kenya (KEN): Tier 4 (brief 2 to 4)

**Best census source:** *2019 KPHC Volume IV: Distribution of Population by Socio-Economic Characteristics*, KNBS, released 21 Feb 2020. It covers "religion and ethnicity" (S).
- Press reports give only national figures: Kikuyu 8,148,668; Luhya 6,823,842; Kalenjin 6,358,113; and so on. 183,023 people said "Kenyan" and 33,538 gave no group (S: Standard, Star, Nation).
- **I could not open the PDF.** knbs.or.ke and new.knbs.or.ke return 503 to WebFetch and fail TLS verification from curl. Scribd copies did not render, and the Parliament library copy is 580 MB. Princeton's DataSpace copy returned 401.

**Microdata:** none has ethnicity.
- The IPUMS 2019 sample DDI has no ethnicity or tribe variable. It has `KE2019A_NATION`, county of birth and religion (F, World Bank DDI 8379).
- IPUMS forum: "there is no tribe variable in the 2009 Kenya census sample" (S).
- The 1989 and 1999 IPUMS variable lists show none either (F, first page of each listing).

**Fallbacks**
- **KDHS 2022:** `v131` has 13 groups, GPS (F). A 2025 DHS is listed as released 2026-11-03; I did not examine it.
- **SIDE:** ethnic layers for 2003 (15 groups) and 2008-09 (13 groups) (F).
- **GeoEPR:** 8 groups (F).
- **Socio-Economic Atlas of Kenya** (Wiesmann, Kiteme, Mwangi; KNBS/CETRAD/CDE 2014, rev. 2016, CC BY-NC 4.0): uses the 2009 census "tribe" variable P15 at sub-location level (7,149 sub-locations), grouped into **29 communities** (S for the ethnic content; F for the licence and sub-location count). It is a printed or online atlas; no downloadable tables were found.
- 1979 and 1989 census reports published tribe by district (M, unverified).

**Brief claims**

| Claim | Verdict | Evidence |
|---|---|---|
| Sec. 13: "2019 census published ethnicity at national level only" | **COULD NOT VERIFY** (likely true) | The KNBS host was unreachable. All secondary sources show national figures only (S), and no microdata route exists (F). |
| Tier "2 to 4 … national, then modelled" | **CONFIRMED as 4** | No public sub-national ethnic table was found. |

---

## Sudan (SDN): Tier 4, stale (not in tier table; named in sec. 5 displacement list)

**2008 census:** "the Presidency decided to delete" the ethnicity and religion questions (S: ILO and IHSN catalogs, Sudan Tribune). IPUMS `SD2008A_0408` "Regional group" means "Northern or Southern" only, and there is also "region of origin" (F). There is no ethnic content.

**No DHS** since 1989-90 (no GPS) (F, DHS API). **No SIDE** (F).

**Remaining inputs**
- GeoEPR 2021, 9 groups: "Other Arab Groups" 32%, "Other Northern Groups" 22%, "Shaygiyya, Ja'aliyyin and Danagla" 19%, Beja 9%, Nuba 7%, Fur 3%, Masalit, Zaghawa, Rashaida (F).
- Afrobarometer R9 covers Sudan (S).
- Murdock polygons.
- I did not check Sudan MICS 2014 for an ethnicity variable (COULD NOT VERIFY).

**Reachable:** cbs.gov.sd **000 (proxy CONNECT 502; http fails DNS)**.

**Problem:** War since April 2023 has displaced millions inside Sudan and into neighbouring countries (M). Every input predates it. Set `stale: true`.

---

## Uganda (UGA): Tier 2 (brief: section 3 lists Uganda as counting ethnic group)

**Published census tables are national only.**
- **2014 Main Report:** Table 4.3 (2002 vs 2014, top 9 groups) and **Appendix Table A8, "Population by Ethnicity/Citizenship by Sex and Residence"**: national, about 65 Ugandan groups plus citizenship categories (84 rows) (F, unstats.un.org copy, parsed).
- **2014 district "Area Specific Profiles"** (Kole checked): no ethnicity (F).
- **2024 census:** none of the published products I opened has ethnicity. That covers the 18 sub-regional profiles (Kampala checked) and `NPHC-2024-Subcounty-Profiles-Excel-Tables.xlsx` (15 tables: population, ICT, health, water, PDM; I downloaded and inspected it) (F).
- The 2024 Final Report Vol. 1 has national tribe figures. In Oct 2024 UBOS withdrew the report because the figures for Bakiga, Bagisu, Acholi and Langi had been swapped, then reissued it (S: Eagle, NTV, Monitor).
- I did not open the 36 MB Vol. 1 to check for a district table (size limit). There are no 2024 ethnicity monographs (F, list of monographs).

**Sub-national route: IPUMS International.** `ETHNICUG` ("tribe or foreign citizenship") is available for **1991, 2002 and 2014** (F). The 2014 sample is a 10% sample with 3,506,546 persons and has `GEO3_UG2014` = **sub-county** and `GEO2_UG2014` = county (F).

**Other inputs**
- DHS 2016: `v131` has 66 groups, 697 clusters, GPS (F).
- SIDE: 2010/2011 layers (14 and 42 groups) (F).
- UBOS microdata catalog (microdata.ubos.org:7070) refused the connection (000).

**Reachable:** statistics.ubos.org 200; ubos.org 200; international.ipums.org 200 (after a 302 redirect).

**Problems**
- The 10% sample makes small-group, sub-county cells noisy. Aggregate to county or district for small groups.
- IPUMS licence is non-commercial.
- The 2024 national totals had a published error.
- Large refugee population (South Sudanese, Congolese) (M). These are counted as citizenship categories.

**Brief claims**

| Claim | Verdict | Evidence |
|---|---|---|
| Sec. 3: Uganda counts "Ethnic group or tribe" | **CONFIRMED** | 2014 and 2024 censuses (F/S). |
| Implied Tier 2 "by district" | **PARTLY** | Not in published tables. Only via IPUMS 2014 microdata, which goes down to sub-county (F). |
| Brief question: "2014 and 2024 ethnicity by district?" | 2014: **no** (published national only, F). 2024: **not found** (S/F, main report unchecked). | |

---

## Global-dataset claims, as they apply to these countries

| Claim (sec. 6) | Verdict | Evidence |
|---|---|---|
| SIDE "ready-made ethnic share rasters from DHS"; "a few dozen countries" | **PARTLY** | 47 countries, but ethnic layers for only 31 (F). Of my countries: NGA, COD, ETH, KEN and UGA have ethnic layers; TZA has religion only; ZAF and SDN are absent. Newest data is 2014. CC BY-NC 4.0. |
| DHS: ethnicity with cluster coordinates | **PARTLY** | `v131` is present in NGA 2018/2023-24, KEN 2022, ETH 2016 and UGA 2016. It is **absent (NA)** in ETH 2024-25, COD 2023-24 and TZA 2022 (F). Respondents only (women 15-49 and men), not the household roster (S, DHS forum). Under DHS terms, cluster-level shares must not be published (F). |
| GeoEPR: politically relevant groups only | **CONFIRMED** | EPR 2021: NGA 6, COD 12, ETH 10, TZA 5 (religion blocs), ZAF 14, KEN 8, SDN 9, UGA 9 groups (F). Licence is **CC BY-NC-SA 4.0** (F). |
| IPUMS-I ethnicity by second-level unit "for many Tier 2 countries" | **PARTLY** | Of my countries, only ETH 2007 (source var, wereda) and UGA 1991/2002/2014 (sub-county in 2014) have it. ZAF 2016 Community Survey has population group. **KEN, TZA, SDN and NGA have none** (F). |
| Afrobarometer "ethnicity by region"; geocoded access | **PARTLY** | Geocoded only R1-6 (1999-2015), on request. Copyright only, no CC licence. DRC is not covered (F/S). |
| Murdock map, 1959 | **CONFIRMED** | Nunn v2 (Feb 2025); no licence stated (F). |

---

## Rules in sections 3-5 and the Tier 4 model that these data make unworkable

1. **Tier 4 step 4 needs national group totals, but none exist for NGA, COD, TZA or SDN.**
   - Proposal: allow survey-weighted national shares as totals with `basis: modelled` and `confidence: low`. Use DHS 2023-24 for NGA, DHS 2013-14 for COD (9 clusters), and Afrobarometer R9 for TZA and SDN, pooled over rounds.
   - Use EPR shares only as a last resort and say so on the source panel.
   - Record the year of the totals separately from the population-grid year.

2. **Tier 4 step 1 (homeland polygons) conflicts with rule 8 when survey categories are coarser than the polygons.** DRC has 9 DHS clusters against hundreds of Murdock polygons, Kenya 13, and Nigeria 2018 has 12.
   - Proposal: in Tier 4 the leaves are the **survey or census categories**. Murdock, GREG and GeoEPR polygons are used only as spatial weights for the category they crosswalk to (via LEDA).
   - A Murdock group with no count becomes at most an L4 attribute or a label, never a leaf.

3. **Tier 4 step 2 (SIDE or DHS start weights) silently fails for TZA, SDN and ZAF.**
   - TZA's DHS and SIDE have no ethnicity, and SDN has neither DHS nor SIDE. ZAF is not Tier 4, but it has no SIDE coverage either.
   - Proposal: add a model-input record per country listing which inputs exist. Without SIDE or DHS ethnicity, confidence is "very low" and the interface hides the country at high zoom, or shows it only as polygon-level shading.

4. **Section 5's South Africa ruling, "split using a second variable from the same source", is not possible at small area as written.**
   - SAL data gives population group and language as separate marginals. A cross-tab exists only at municipality level, in the 2011 and 2022 10% samples.
   - Strictly, rule 8 would forbid combining them. Proposal: explicitly allow IPF of two marginals from the same census, seeded by that census's own cross-tab at the next coarser level. Tag the result `basis: race+language (ipf)`.
   - Also record that 2022 language is household-level, so use 2011 person-level first language for the split.

5. **Section 6 rule "prefer the national statistics office over third-party copies" is unworkable from this environment for ETH, KEN, SDN, ZAF and COD.**
   - What failed: statsethiopia.gov.et and cbs.gov.sd (502), knbs.or.ke (TLS chain), statssa.gov.za (Incapsula bot wall), ins-rdc.org (403).
   - Proposal: accept the NSO's own publication mirrored by the World Bank Microdata Library, IHSN, UNSD or DataFirst. Record the original publisher in `publisher` and the mirror in a new `mirror_url` field, with a checksum.

6. **"If the best source cannot be obtained, drop the country one tier"** would wrongly push Uganda (and Ethiopia at woreda) down while IPUMS approval is pending.
   - Proposal: treat licensed microdata (IPUMS) as "obtainable pending licence". Ship the published-table tier first (UGA national, which means Tier 4 until approval; ETH zone, Tier 2) and upgrade when access is granted.

7. **Licences (see `global.md`):** every Tier 4 input except Murdock (no licence stated) is non-commercial: DHS and IPUMS NC, SIDE CC BY-NC, GeoEPR CC BY-NC-SA. South Africa's DataFirst samples are CC BY.
   - Using GeoEPR polygons could impose ShareAlike on the dot layers of all Tier 4 African countries.
   - Proposal: decide the project licence at milestone 0. Keep GeoEPR out of the default pipeline (use Murdock plus LEDA instead) unless NC-SA is accepted.

8. **Stale flag:** besides Sudan, set `stale: true` for Ethiopia (2007 data, conflict displacement) and eastern DRC.
   - Uganda's 2014 data predates the 2016-17 and post-2023 South Sudanese and Congolese refugee inflows. Show a note rather than a stale flag.

9. **Residual leaves for "Kenyan" or "none" answers (Kenya: 183,023 and 33,538)** should get explicit unspecified leaves (rule 7), like the "American" ruling in section 5. Kenya's national-only totals put these leaves nowhere in particular spatially. Spread them by population only.
