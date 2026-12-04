# Canada 2021 → 2026: who was added since the census

Research note for bringing the 2021 Census (DA-level ethnic origin) forward to mid-2026 for the dot map.
The cited figures are in `canada_growth_2021_2026.csv` (1,790 rows: one per origin, metric and date, with source, URL and note).
Retrieved 2026-12-04. Reference date: **1 July 2026**, the latest published StatCan estimate. The Q3 2026 estimate is due in mid-December 2026.

## 1. Bottom line

| Quantity (1 Jul 2021 → 1 Jul 2026) | Value | Source |
|---|---|---|
| Population, 1 Jul 2021 (estimate) | 38,239,864 | StatCan 17-10-0009-01 |
| Population, 1 Jul 2026 | 41,798,407 | StatCan 17-10-0009-01 and the Daily of 2026-09-23 |
| 2021 Census enumerated count (what the DA data sum to) | 36,991,981 | 2021 Census |
| Immigrants (new PRs) admitted | 2,230,268 | StatCan 17-10-0040-01. IRCC monthly data sum to 2,230,325 |
| Net change in NPR stock | +1,453,774 (1,326,000 → 2,779,774) | StatCan 17-10-0121-01 (revised series) |
| Emigrants / returning emigrants / net emigration | 543,953 / 252,506 / **291,447** | StatCan 17-10-0040-01 |
| Natural increase (derived residual) | ≈ +166,000 | derived |

**Net newcomers not in the 2021 census ≈ 3.68 M** (2.23 M PR admissions + 1.45 M net NPR growth).
That is about 103% of all growth from July 2021 to July 2026. Growth among people already resident (natural increase minus net emigration) was slightly negative, at about −125k.
The NPR stock peaked at 2,984,285 on 2024-10-01. It has fallen by 204k since then. Study-permit holders account for most of that fall (study-only: 638k → 399k).

### Recommended allocation for the pipeline (replaces uniform scaling)

| Layer | People | How to distribute |
|---|---|---|
| 2021 Census DA counts | 36,991,981 | as is |
| NPRs missed by the census (est. 1,326,000 − enumerated 924,850) | ≈ 401,000 | by the **2021** NPR origin mix (`npr_permit_stock_2021_07_est` plus asylum), not uniformly. StatCan puts the 2021 NPR missed rate at 38% |
| Other census net undercoverage | ≈ 847,000 | uniform (pro rata to 2021 DA population) |
| Newcomers Jul 2021 → Jul 2026 (table in §2) | ≈ 3,684,000 | by origin as in §2, by province as in §4 |
| Natural increase − net emigration | ≈ −125,000 | uniform. Emigration is not published by origin, and emigrants are mostly long-settled residents |
| **Total** | **41,798,407** | matches the StatCan July 2026 estimate |

Under uniform scaling, the white majority received roughly 13% growth. Under this allocation, most of the added dots go to South Asian, Filipino, African, Ukrainian, Chinese, Iranian and Latin American origins.

## 2. Net added population by origin (citizenship), top 25

Method (no double counting): **net added(c) = PR admissions(c) + ΔNPR permit-holder stock(c) + ΔNPR asylum stock(c)**.
This is StatCan's own accounting identity. The NPR stock change is already net of NPR outflows, and those outflows include people who became PRs (NPR→PR transitions).
So a student who arrives in 2022 and becomes a PR in 2025 is counted once, in the PR term. Never add gross permit issuances to PR admissions.

| # | ISO3 | Country (citizenship) | PR admissions Jul21–Jun26 (IRCC, exact) | Δ NPR permit holders (est.) | Δ asylum stock (est.) | **Net added, central** | Alt. (no 2025–26 adjustment) |
|---|---|---|---|---|---|---|---|
| 1 | IND | India | 617k | 262k | 53k | **933k** | 1,009k |
| 2 | PHL | Philippines | 132k | 75k | n/a¹ | **207k** | 207k |
| 3 | UKR | Ukraine | 28k | 157k | 1k | **186k** | 208k |
| 4 | NGA | Nigeria | 94k | 70k | 19k | **183k** | 160k |
| 5 | CHN | China | 143k | −12k | 5k | **135k** | 120k |
| 6 | IRN | Iran | 52k | 57k | 12k | **120k** | 119k |
| 7 | MEX | Mexico | 30k | 38k | 44k² | **112k** | 118k |
| 8 | CMR | Cameroon | 73k | 18k | 4k | **94k** | 90k |
| 9 | HTI | Haiti | 22k | 24k | 35k | **80k** | 71k |
| 10 | AFG | Afghanistan | 75k | 2k | n/a¹ | **77k** | 77k |
| 11 | PAK | Pakistan | 54k | 12k | 9k | **75k** | 74k |
| 12 | DZA | Algeria | 33k | 29k | 6k | **68k** | 59k |
| 13 | BGD | Bangladesh | 21k | 24k | 20k | **64k** | 60k |
| 14 | COL | Colombia | 30k | 19k | 15k | **63k** | 64k |
| 15 | FRA | France | 57k | 1k | n/a¹ | **57k** | 62k |
| 16 | ERI | Eritrea | 55k | ~0 | n/a¹ | **55k** | 55k |
| 17 | USA | United States | 49k | 2k | 2k | **53k** | 49k |
| 18 | NPL | Nepal | 9k | 38k | 2k | **49k** | 40k |
| 19 | MAR | Morocco | 32k | 17k | n/a¹ | **48k** | 47k |
| 20 | GHA | Ghana | 8k | 26k | 10k | **44k** | 36k |
| 21 | LKA | Sri Lanka | 15k | 17k | 11k | **43k** | 43k |
| 22 | TUR | Turkey | 13k | 12k | 12k | **38k** | 41k |
| 23 | SYR | Syria | 36k | 1k | n/a¹ | **38k** | 38k |
| 24 | COD | DR Congo | 20k | 10k | 7k | **36k** | 34k |
| 25 | BRA | Brazil | 35k | −1k | n/a¹ | **34k** | 36k |
| | | **Top 25 total** | | | | **≈ 2.89 M** | 2.92 M |
| | | All other origins + stateless | | | | ≈ 0.79 M | |

¹ The country is not among IRCC's published top-25 asylum countries. Its asylum change sits in an "other countries" pool of about 68k, which is not allocated.
² Probably overstated. Many Mexican claims were refused or withdrawn, and claimants were removed, after the visa was reimposed in February 2024.
Rows 26–80 are in the CSV as `net_added_2021_07_to_2026_07_est`.

**How the estimates were built (flagged ESTIMATE in the CSV):**
- *PR admissions*: exact IRCC monthly counts, July 2021 to June 2026. They are rounded to 5 and are preliminary.
- *NPR permit holders*: StatCan publishes the NPR stock by type, not by citizenship. Each StatCan type total was split by IRCC citizenship shares:
  - mid-2021: the average of the 31 Dec 2020 and 31 Dec 2021 permit-holder stock shares.
  - mid-2026: the 31 Dec 2024 stock share (the latest year-end IRCC has published), multiplied by each country's change in permit-flow share (Jul 2024–Jun 2026 against Jan 2023–Dec 2024 for study; a three-year window for work).
  - The "Alt." column skips that 2025–26 adjustment. It shows the uncertainty band: India ranges from 0.93 M to 1.01 M.
- *Asylum*: StatCan's asylum-related stock rose by +361,851. It was allocated by claims made July 2021–June 2026 minus "Protected Person in Canada" PR admissions (both from IRCC), then scaled to the StatCan total.
- Not included: removals by country, deaths, emigration of newcomers, and Canadian-born children of newcomers (about 0.17 M net natural increase overall, not split by origin).

**Citizenship → ethnicity mapping notes** (citizenship ≠ ethnicity):
- India, Pakistan, Bangladesh, Nepal and Sri Lanka → South Asian. The Indian flow is heavily Punjabi, Gujarati and South Indian. Sri Lankan claimants are mostly Tamil.
- Philippines → Filipino.
- China and Hong Kong → Chinese.
- Ukraine (about 186k, mostly under the CUAET emergency work permits) → Ukrainian / Eastern European. This is the one large *white* newcomer group.
- Iran → Iranian (some Azeri, Kurdish, Armenian). Turkey → Turkish and Kurdish. Syria → Arab, Kurdish, Armenian.
- Nigeria, Cameroon, Ghana, DR Congo, Côte d'Ivoire, Senegal and Guinea → Black African. Most are francophone and Quebec-bound, apart from Nigeria and Ghana. Eritrea → Black African, mostly resettled refugees.
- Haiti → Black Caribbean. Most of the 2025 claimants arrived from the US.
- Algeria, Morocco and Tunisia → North African / Maghrebi (Arab and Amazigh); mostly Quebec-bound.
- Mexico, Colombia, Brazil and Venezuela → Latin American.
- France → mostly white French, but with a sizeable Maghrebi and West African-origin minority.
- United States → mixed. Some US-citizen claimants are children of Haitian and other parents.
- UK (+28k) → mostly white British.

## 3. NPR stock by type, Canada (StatCan Table 17-10-0121-01, released 2026-09-23, revised back to 2021-07-01)

| Type | 1 Jul 2021 | 1 Oct 2024 (peak) | 1 Jul 2026 |
|---|---|---|---|
| Total NPR | 1,326,000 | 2,984,285 | 2,779,774 |
| Asylum claimants, protected persons & related groups | 168,239 | 429,641 | 530,090 |
| Work permit only | 586,380 | 1,434,113 | 1,496,248 |
| Study permit only | 359,363 | 638,083 | 399,133 |
| Work and study permits | 162,717 | 335,835 | 220,770 |
| Other (family members etc.) | 49,301 | 146,613 | 133,533 |

The Dec 2025 release (pre-revision) gave 1,361,855 for July 2021 and 3,149,131 for the Oct 2024 peak. Use the revised figures above.

**Proxies by citizenship (IRCC, 31 Dec 2021 → 31 Dec 2024; people can hold both a study and a work permit, so the sums overlap):**
- India: study 216k → 393k; IMP work 252k → 580k.
- Ukraine: IMP 3k → 235k.
- Philippines: study 15k → 44k; IMP 19k → 67k; TFWP 13k → 38k.
- Iran: IMP 16k → 90k.
- Nigeria: study 14k → 45k; IMP 13k → 53k.
- Mexico: TFWP 10k → 25k; IMP 19k → 60k.
- Nepal: 4k → 45k combined.
- China: study 104k → 100k (flat).

New study permits effective fell from 680k (2023) to 380k (2025) and 263k (Jan–Sep 2026). India's share fell the most: 188k in 2024, 94k in 2025, 52k in Jan–Sep 2026.

**Asylum claims** (IRCC, calendar years): 2021 24.9k, 2022 91.6k, 2023 143.3k, 2024 171.9k, 2025 113.1k, Jan–Sep 2026 42.1k.
Top origins July 2021–June 2026: India 70k, Mexico 58k, Haiti 47k, Nigeria 33k, Iran 28k, Bangladesh 26k, Colombia 23k, Turkey 22k.
By province: ON 255k, QC 235k, BC 39k, AB 28k, NS only about 1k.

**PR admissions, total by year** (IRCC): 2021 406,055; 2022 437,635; 2023 471,820; 2024 483,655; 2025 393,780; Jan–Sep 2026 310,110.
Per-country values for each year are in the CSV.

**NPR→PR transitions** (context only; the identity above already handles them):
- 2021 was dominated by in-Canada transitions: 130,545 CEC admissions and 23,765 through the TR-to-PR pathway.
- 2023: over 200,000, about 44% of admissions (IRCC CIMM briefing, Nov 2024).
- 2024: 160,100 former work-permit holders and 25,580 former study-permit holders (about 38%), plus 27,305 protected persons in Canada (IRCC 2025 Annual Report and open data).
- 2025: about 188,000, roughly 48%. This comes from a secondary analysis and has not been verified.
- Overall, roughly 45–55% of 2021–2026 PR admissions were already in Canada.

## 4. Where the growth went

**Provinces, 1 Jul 2021 → 1 Jul 2026** (StatCan 17-10-0009, -0040 and -0121; the residual is natural increase plus interprovincial migration):

| Prov | Pop 2021 | Pop 2026 | Δ | Immigrants | Δ NPR | Net emigration | Residual |
|---|---|---|---|---|---|---|---|
| ON | 14,842,488 | 16,262,121 | +1,419,633 | 971,578 | +640,708 | 136,968 | −55,685 |
| QC | 8,572,020 | 9,067,114 | +495,094 | 293,804 | +269,696 | 34,226 | −34,180 |
| AB | 4,431,531 | 5,101,050 | +669,519 | 275,521 | +197,251 | 32,583 | +229,330 |
| BC | 5,226,665 | 5,710,598 | +483,933 | 315,135 | +208,105 | 67,623 | +28,316 |
| MB | 1,391,924 | 1,517,379 | +125,455 | 111,315 | +41,353 | 6,855 | −20,358 |
| SK | 1,167,711 | 1,278,402 | +110,691 | 99,194 | +29,674 | 4,117 | −14,060 |
| NS | 999,908 | 1,103,419 | +103,511 | 60,457 | +25,861 | 5,383 | +22,576 |
| NB | 790,802 | 883,522 | +92,720 | 57,149 | +26,447 | 1,799 | +10,923 |
| NL | 527,056 | 552,462 | +25,406 | 24,292 | +9,934 | 864 | −7,956 |
| PE | 162,133 | 182,989 | +20,856 | 15,701 | +2,779 | 783 | +3,159 |

Alberta's +229k residual and Nova Scotia's +23k are mostly *interprovincial* in-migration of existing residents, largely from Ontario and BC. In a dot map these are moved dots, not new ethnic groups.

**CMAs: PR admissions July 2021–June 2026, by intended destination** (IRCC):
- Toronto 619,040
- Vancouver 238,970
- Montréal 205,340
- Calgary 129,585
- Ottawa–Gatineau 119,820 (ON part 110,045 + QC part 9,775)
- Edmonton 100,605
- Winnipeg 84,700
- Halifax 45,690

**CMA components, July 2021–June 2025** (StatCan 17-10-0149, released 2026-01-14, *before* the NPR revision):

| CMA | Immigrants | Net NPR | Net interprovincial | Net intraprovincial |
|---|---|---|---|---|
| Toronto | 537,980 | 438,429 | −59,365 | **−306,112** (spill-over into the outer GTA and the rest of Ontario) |
| Montréal | 175,112 | 217,456 | | −94,853 |
| Vancouver | 209,711 | 191,851 | | −66,961 |
| Calgary | 114,210 | 105,599 | +58,328 | |
| Edmonton | 81,500 | 68,936 | +40,109 | |
| Ottawa–Gatineau | 85,974 | 42,359 | | |
| Winnipeg | 71,682 | 41,940 | −23,499 | |
| Halifax | 39,341 | 9,913 | +13,997 | |

CMA populations (17-10-0148, 1 Jul 2021 → 1 Jul 2025):
- Toronto 6.47 M → 7.11 M
- Montréal 4.33 M → 4.60 M
- Vancouver 2.77 M → 3.09 M
- Calgary 1.54 M → 1.84 M
- Ottawa–Gatineau 1.54 M → 1.70 M
- Edmonton 1.47 M → 1.69 M
- Winnipeg 0.86 M → 0.95 M
- Halifax 482k → 545k

Revised CMA estimates have probably not been published yet (expected around January 2027).

### Halifax / Nova Scotia
- **Population:** Halifax CMA grew 482,144 → 544,834 (+62.7k, +13%) from July 2021 to July 2025. The components were immigrants +39.3k, interprovincial +14.0k, net NPR +9.9k, natural increase about +1.1k and net emigration −2.5k. So about **one quarter of Halifax's growth was interprovincial movers**, mostly Canadians from Ontario, rather than international newcomers.
- **PR admissions to Halifax** by year: 2021 7,090; 2022 9,835; 2023 8,940; 2024 10,545; 2025 6,845; Jan–Sep 2026 6,455. Halifax takes about 76% of Nova Scotia's PRs.
- **NS origins of PRs, 2024** (SMU ARGEIAD from IRCC data; NS total 14,235): India 6,235 (44%), Philippines 1,490, China 855, Nigeria 355, Syria 355, South Korea 345. Jan–Jun 2024: India 4,005 of 8,335 (48%).
- **NS new work permits, 2024** (NS total 19,125): India 6,925, Ukraine 1,840, Philippines 1,490, Mexico 1,445, Jamaica 1,185.
- **NS new study permits, 2024** (NS total 10,890): India 3,360, China 1,525, Nigeria 1,280, Ghana 510, Philippines 350.
- **NS NPR stock:** 29,840 (Jul 2021) → 56,725 (Oct 2024) → 55,701 (Jul 2026). The Province of NS, using pre-revision data, puts the peak at 60,663.
- **Study permit holders in NS on 31 Dec:** 15,695 (2021), 26,505 (2023), 24,410 (2024).
- **PGWP holders, Halifax, 31 Dec:** 4,310 (2021), 6,630 (2024).
- **Post-secondary study permits that became effective** (a flow: new permits plus extensions, not a stock):
  - Dalhousie: 2,855 (2021), 1,520 (2024), 1,340 (2025), 1,035 (Jan–Sep 2026).
  - Saint Mary's: 1,020 (2021), 625 (2024), 495 (2025), 390 (Jan–Sep 2026).
  - All NS institutions: 7,725 (2021), 11,075 (2023 peak), 5,065 (2025). Cape Breton University (Sydney, not Halifax) drove the 2022–23 peak, with 4,875 in 2023.
  - CBC reported (July 2025) that Dalhousie's international enrolment was projected to fall from 4,279 in 2023-24 to 3,382 in 2025-26.
- **Asylum claims in NS** were negligible: about 1,065 from July 2021 to June 2026.
- **Rough Halifax newcomer layer, July 2021–July 2026** (ESTIMATE): about 45.7k PRs plus about 20k net NPR growth (75–80% of NS's +25.9k), giving **about 60–65k**, minus onward out-migration of newcomers.
  - Origin mix ≈ India 40–45%, Philippines ~10%, China ~6%, Nigeria/Ghana/other Africa ~8–10%, Syria/Afghanistan/Middle East ~6%, Ukraine ~4%, others.
  - This mix is extrapolated from the NS 2024 PR, work and study origin shares. No Halifax-by-citizenship table is published.

## 5. Caveats
- **Citizenship, not ethnicity or birthplace.** Every IRCC series is by country of citizenship.
- **StatCan series:** NPR data are by type only. The per-country NPR stocks here are **modelled**. The `npr_permit_stock_*_est` rows are derived values, not published StatCan figures.
- **Revised NPR series:** StatCan revised the NPR series in September 2026, and CMA tables still use the old method.
- **IRCC data:** values are rounded to multiples of 5, and values from 1 to 4 appear as "--" (treated as 0).
- **Permit holders:** IRCC permit-holder counts include people abroad with a valid permit. Seasonal agricultural workers (Mexico, Guatemala) are under-represented in 31 December stocks.
- **PR intended destination** is not where people end up living. Atlantic provinces lose part of each cohort to Ontario and Alberta.
- **Emigration:** about 291k net emigrants over five years. StatCan does not publish emigration by origin, so this is applied uniformly here. Recent immigrants from the US, Hong Kong, France, China and South Korea are known to emigrate at above-average rates, so this slightly overstates those groups.
- **Access:** the StatCan table viewer (www150 `tv.action`) and some analytical articles returned 403 or a security-check page. Those were not bypassed.
  - StatCan tables were downloaded through StatCan's public Web Data Service CSV endpoint (`getFullTableDownloadCSV`).
  - IRCC files came from `ircc.canada.ca/opendata-donneesouvertes`, listed on open.canada.ca.
  - Secondary sources are labelled as such in the CSV.

## Sources
- StatCan Tables 17-10-0121-01, 17-10-0009-01 and 17-10-0040-01 (released 2026-09-23); 17-10-0148-01 and 17-10-0149-01 (released 2026-01-14). Downloaded with the WDS `getFullTableDownloadCSV` endpoint.
- StatCan Daily, 2026-09-23: https://www150.statcan.gc.ca/n1/daily-quotidien/260923/dq260923a-eng.htm
- StatCan Daily, 2025-12-17: https://www150.statcan.gc.ca/n1/daily-quotidien/251217/dq251217b-eng.htm
- StatCan Daily, 2026-06-17: https://www150.statcan.gc.ca/n1/daily-quotidien/260617/dq260617a-eng.htm
- StatCan Daily, 2023-06-20 (2021 Census NPRs, 924,850): https://www150.statcan.gc.ca/n1/daily-quotidien/230620/dq230620b-eng.htm
- IRCC Open Data, data to 2026-09-30:
  - Permanent Residents – Monthly IRCC Updates (dataset f7e5498e-0ad8-4417-85c9-9b8aff9b9eda)
  - Study permit holders (dataset 90115b00-f9b8-49e8-afa3-b4cff8facaee)
  - Work permit holders (dataset 360024f2-17e9-4558-bfc1-3616485d65b9)
  - Asylum claimants (dataset b6cbcf4d-f763-4924-a2fb-8cc4a06e3de4)
  - Per-file URLs are in the CSV.
- IRCC CIMM briefing, Nov 25 2024 (TR→PR pathways): https://www.canada.ca/en/immigration-refugees-citizenship/corporate/transparency/committees/cimm-nov-25-2024/tr-pr-pathways.html
- IRCC 2025 Annual Report to Parliament: https://www.canada.ca/en/immigration-refugees-citizenship/corporate/publications-manuals/annual-report-parliament-immigration-2025.html
- SMU ARGEIAD newsletters:
  - Nov 2024: https://www.smu.ca/webfiles/ARGEIAD-Newsletter-Nov2024.pdf
  - April 2025: https://www.smu.ca/webfiles/ARGEIADNewsletterApril2025.pdf
  - April 2026: https://www.smu.ca/webfiles/ARGEIAD_2026_April.pdf
- Province of Nova Scotia, Finance & Treasury Board, *NS quarterly population estimates as of Oct 1 2025*: https://novascotia.ca/finance/statistics/news.asp?id=21594
- CBC, July 2025 (Dalhousie enrolment projection): https://www.cbc.ca/lite/story/1.7576133
- Mondaq, 2025 TR→PR share (secondary source, unverified): https://www.mondaq.com/canada/general-immigration/1751278/finding-the-in-canada-focus-what-the-2025-data-shows
