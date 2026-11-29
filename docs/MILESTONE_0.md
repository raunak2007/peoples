# Milestone 0 report

29 November 2026. Covers the three items in brief section 13, "What the agent should send back at milestone 0".
Evidence and URLs are in `docs/verification/`:

- `countries.csv` is the merged table, one row per country.
- The four regional notes (`asia_south_east.md`, `asia_se_mideast.md`, `africa.md`, `americas_europe.md`) check every brief claim.
- `global.md` covers the global datasets and tools.

Each fact there is marked *fetched* (page opened), *search* (search snippet only) or *memory*.

## Decisions the owner needs to make

Ordered by how much depends on them. Each has a default so work can continue.

| # | Decision | Why it matters now | Default if you say nothing |
|---|---|---|---|
| 1 | **Project licence: commercial use allowed or not** | Most Tier 4 inputs are non-commercial or share-alike: DHS, IPUMS, SIDE (CC BY-NC), GeoEPR (CC BY-NC-SA), Joshua Project and GADM. Using any of them sets the licence of those countries' dots. | Assume **non-commercial**. Keep GeoEPR out of the default pipeline because of its share-alike term; use the Murdock map plus survey data instead. |
| 2 | **Ask IPUMS for written permission** to publish a public map of aggregated, randomly placed dots | IPUMS samples are the only sub-national ethnicity source for Indonesia, the Philippines, Vietnam (district), Ethiopia (woreda) and Uganda. Their terms say scholarly use only and no redistribution. | Register and build with IPUMS, but mark those countries `licence_status: pending` and publish nothing from them until IPUMS answers. Registering is in your name, so it needs your go-ahead. |
| 3 | **Buy China's provincial census yearbooks** (about 31 print volumes) and the national county volume (RMB 510) | County-level counts of all 56 nationalities exist only in print. Online data stop at province. | Interim method: province totals online, with minorities placed inside each province by homeland polygons, labelled *estimated*. |
| 4 | **Approve L1, L2 and contested placements** | Blocks milestone 2 (L3 seeding). | Draft in `taxonomy/groups.yaml`: the 23 L1 groups as in the brief, 139 L2 clusters, 34 nodes marked `CONTESTED`. |
| 5 | **Approve the palette** | Blocks the milestone 1 map. | The palette in `taxonomy/colours.yaml`. It passes the automated contrast and colour-blindness checks. |
| 6 | **Russia's 16.6 million "not stated" (11%)** | Rule 7 makes these grey dots. That leaves large grey patches in Moscow and St Petersburg. | Keep an explicit "Not stated (Russia)" leaf, as rule 7 says. The alternative is allocating them in proportion to the municipality's stated mix under a new `basis: imputed`. |
| 7 | **Rule changes in the last section** (marked *owner*) | Several rules in sections 3–5 cannot be applied as written. | The proposed change in each row. |
| 8 | **Manual downloads** | Bot walls or broken TLS block automated download from here for Indonesia, the Philippines, Thailand, South Africa, Canada, Bangladesh, Russia, Korea, Kenya, Ethiopia and Sudan. | You, or someone you choose, download named files once in a browser. The pipeline reads them from the cache with a recorded checksum. Mirrors (World Bank Microdata, DataFirst, Borealis) are used where they exist. |

## 1. Verification table: the 30 most populous countries, plus Uganda (#31) and Canada

Populations are approximate 2025 figures (UN WPP 2024, from memory). "Tier" is brief → verified.
"Fetch" says whether this container can download the data automatically. ✓ means yes. ✗ means bot wall, TLS failure or 403, so a manual download or a mirror is needed. *lic* means registration or a licence application.

| # | Country | Pop (M) | Tier | Best obtainable source | Year | Finest unit with data | Basis | Licence | Fetch |
|---|---|---|---|---|---|---|---|---|---|
| 1 | India | 1,464 | 3 → 3 | Census C-16 mother tongue; ST tables | 2011 | Sub-district (~5,900) for language; district for named tribes | language, official_category | "All rights reserved", no reuse terms | ✓ |
| 2 | China | 1,416 | 2 → 2* | 2020 census yearbook (online); provincial yearbooks (print) | 2020 | Province online; county only in print | official_category | © China Statistics Press | ✓ (province) |
| 3 | United States | 347 | 1 → 1 | 2020 Detailed DHC-A; ACS B04006 to split white with no stated origin | 2020 / 2020–24 | Tract (~85,000). Groups under 22 people suppressed; privacy noise | race, self_id, ancestry | CC0 | ✓ (bulk zip; API needs a free key) |
| 4 | Indonesia | 286 | 2 → 2b | SP2010 10% sample via IPUMS | 2010 | Regency (~497) | self_id | IPUMS: scholarly only | ✗ BPS; IPUMS *lic* |
| 5 | Pakistan | 255 | 3 → 3 | 2023 census Table 11, mother tongue | 2023 | Tehsil. 16 categories; no AJK or GB tables | language | "All rights reserved" | ✓ |
| 6 | Nigeria | 238 | 4 → 4 | DHS 2023-24, 307 ethnic codes with GPS clusters | 2023-24 | Survey clusters, modelled to LGA (774) | modelled | DHS: non-commercial, no redistribution | ✓ *lic* |
| 7 | Brazil | 213 | 1 → 1 | 2022 census aggregates by census sector: colour or race; indigenous; quilombola | 2022 | Census sector (~460,000) | race, self_id | No IBGE licence found | ✓ |
| 8 | Bangladesh | 176 | 2 → 2 | 2022 census District Reports, ethnic population | 2022 | Upazila (~495). Seen in search results only | self_id | not found | ✗ all BBS hosts |
| 9 | Russia | 144 | 2 → 2 | 2021 census vol. 5 plus ~85 regional nationality publications | 2021 | Federal subject; municipal district in uneven regional volumes. 11% not stated | self_id | not found | ✗ Rosstat (TLS) |
| 10 | Ethiopia | 135 | 2 → 2 | 2007 census regional reports, Table 3.1 | 2007 | Zone (~85) published; woreda via IPUMS 10% | self_id | not found / IPUMS | ✓ World Bank mirror; ✗ CSA |
| 11 | Mexico | 131 | **3 → 2** | 2020 census by AGEB and locality; Encuesta Intercensal 2025 (municipal, released Sep 2026) | 2020 / 2025 | AGEB/block for Afro-Mexican and language; municipality for self-ascription | self_id, language | INEGI free use, commercial allowed | ✓ |
| 12 | Japan | 123 | 3 → 3 | Foreign residents by nationality and municipality | Dec 2025 | Municipality (~1,900) | **citizenship** | Gov. of Japan Standard Terms (CC BY-compatible) | ✓ |
| 13 | Egypt | 118 | — → 3 | No ethnic question. 2017 census nationality via ERF microdata; majority residual + modelled Nubian, Siwi, Beja, Bedouin | 2017 | Governorate (27) | citizenship, residual, modelled | ERF: scholarly only | ✗ CAPMAS portal |
| 14 | Philippines | 116 | 2 → 2 | 2020 census ethnicity table; IPUMS 2010 for municipality | 2020 / 2010 | Province/HUC (~117) official; municipality via IPUMS | **ancestry** (asked "by descent", answered by household proxy) | not found / IPUMS | ✗ PSA; IPUMS *lic* |
| 15 | DR Congo | 112 | 4 → 4 | DHS 2013-14 (9 broad clusters), SIDE, Murdock | 2013-14 | Modelled to territoire (~145) | modelled | DHS; SIDE CC BY-NC | ✓ *lic* |
| 16 | Vietnam | 101 | 2 → 2b | 2019 census (54 groups) | 2019 | Province in official tables; district only via IPUMS 8.5% sample. Districts abolished in 2025 | official_category | not found / IPUMS | intermittent |
| 17 | Iran | 92 | 4 → 4 | No state data. Atlas of the Languages of Iran; provincial estimates | 2010–2015 | Province (31) | modelled, language | ALI: copyright, contact authors | ✗ Iranian hosts |
| 18 | Turkey | 87 | 4 → 4 | 1965 census mother tongue; KONDA 2006 and TDHS (12 regions); Mutlu 1996 province estimates | 1965–2018 | Province (old/estimated), NUTS1 regions | modelled, language | not found | partial |
| 19 | Germany | 84 | 3 → 3 | Zensus 2022 100 m grid: citizenship (12 named countries), 5 birthplace groups; Gemeinde tables | 2022 | 100 m grid / Gemeinde | citizenship, birthplace, residual | dl-de/by-2-0 (open, attribution) | ✓ grid; Gemeinde tables need an account |
| 20 | Thailand | 72 | — → 4 | No ethnicity question. 2000 census household language by province; IPUMS 2000 1% | 2000 | Province (77) | language, religion, modelled | not found / IPUMS | ✗ NSO |
| 21 | Tanzania | 70 | — → 4 | No census ethnicity, no DHS ethnicity, SIDE religion only. Afrobarometer by region | 2022 | Region (~31) at best | modelled | Afrobarometer: copyright, citation | ✓ |
| 22 | United Kingdom | 69 | 1 → 1 | E&W TS021/TS022 (288 detailed categories at MSOA); Scotland 2022; NI 2021 | 2021 / 2022 | Output Area (~189k E&W); NI Data Zone (3,780) | self_id | OGL v3 | ✓ (Nomis API) |
| 23 | France | 66 | 3 → 3 | RP 2022 IRIS immigrant and foreigner totals; country of birth only for areas of 50k+ (grouped) or 500k+ (detailed) | 2022 | IRIS for totals; ≥50k-person areas for origin mix | birthplace, citizenship, residual | Licence Ouverte 2.0 | ✓ |
| 24 | South Africa | 65 | 1 → 1 | **2011** Small Area Layer: population group and language (separate counts); 2022 only for municipal rescaling | 2011 | Small Area Layer (~84,900) | race + language (IPF) | 10% samples CC BY 4.0 | ✓ DataFirst; ✗ Stats SA |
| 25 | Italy | 59 | 3 → 3 | ISTAT residents by citizenship / country of birth by comune | 1 Jan 2025 | Comune (7,896) | citizenship, birthplace, residual | CC BY 4.0 | ✓ |
| 26 | Kenya | 57 | 2–4 → **4** | 2019 census vol. IV (national totals only); DHS 2022 clusters | 2019 / 2022 | National totals; modelled to county | self_id (totals), modelled | KNBS: extracts with acknowledgement | ✗ KNBS (TLS) |
| 27 | Myanmar | 55 | — → 2 (low conf., stale) | GAD township reports (PDF). 2014 census ethnicity never released; 2024 census partial, no ethnicity | 2019 | Township (~330) | official_category (administrative) | ODM: public domain; GAD not found | ✓ ODM mirror |
| 28 | Colombia | 53 | — → 2 | CNPV 2018 ethnic self-recognition, with DANE 2021 adjusted estimates | 2018 | Municipality (1,122) | self_id | DANE: free use with citation | ✓ |
| 29 | South Korea | 52 | — → 3 | MOIS foreign residents by local government, incl. naturalised citizens by former nationality and children by parent nationality | 2025 | Si-gun-gu (~250) | citizenship | not found (MOJ fallback is non-commercial, no derivatives) | ✗ Korean hosts reset |
| 30 | Sudan | 51 | — → 4 (stale) | No ethnicity since the 2008 census dropped it; no DHS since 1990; Afrobarometer | — | State (18) at best | modelled | Afrobarometer; GeoEPR NC-SA | ✗ CBS |
| 31 | Uganda | 51 | — → 2b (4 until IPUMS) | IPUMS 2014 10% sample; 2024 national tribe table (withdrawn for errors) | 2014 | Sub-county (~1,380) via IPUMS | self_id | IPUMS | IPUMS *lic* |
| — | Canada | 40 | 1 → 1 | 2021 Census Profile at dissemination area (250 origins, multiple responses) | 2021 | Dissemination area (~57,900) | ancestry | Statistics Canada Open Licence | ✗ StatCan 403; Borealis mirror (5 GB) |

\* China is Tier 2 only if the print yearbooks are bought (decision 3).

**Coverage.** These 32 countries hold about 6.4 billion people, 78% of the world. By verified tier:

- Tier 1: 9%
- Tier 2: 32%
- Tier 3: 27%
- Tier 4: 9%

Most of the Tier 2 share is China (decision 3) and countries that depend on IPUMS samples (decision 2).

## 2. Draft L1 and L2 lists, with palette

- **`taxonomy/groups.yaml`** holds the 23 L1 groups in the brief's order (gid 1–23) and 139 L2 clusters (gid 101–239).
  - Each L2 lists example L3 groups in its `notes`.
  - The 34 notes beginning `CONTESTED` are the placements to confirm. They are the brief's own contested list plus about 25 new cases. DECISIONS D-006 lists the main ones.
- **`taxonomy/colours.yaml`** holds the palette in OKLCH, with hex values generated.
  - Hue families follow the brief. Horn of Africa became olive, because a fifth mid-green failed the legend check next to turquoise and teal.
  - `dots palette` checks lightness against the dark basemap, distance between the 71 L1 pairs that share territory, and the same under simulated protanopia, deuteranopia and tritanopia. The palette currently passes every check.
- **`dots validate`** checks the tree (stage 1): unique ids and gids, gid ranges, parent levels, no cycles, id prefix matching the L1, and a colour for every L1. It also checks every crosswalk: group ids exist, the basis and confidence values are allowed, and shares sum to 1.

## 3. Brief claims checked

**Wrong:**

- **Indonesia, "latest ethnicity data is 2010":** the 2020 long form collected ethnicity, but only a 10-group national profile is published. 2010 stays the base.
- **South Africa, "2022 by first language, small area":** no 2022 small-area data has been released. 2022 asked the household's main language, and its undercount was 31% against 14.6% in 2011. Use 2011.
- **France, "birthplace at IRIS":** IRIS gives only immigrant and foreigner totals. The origin mix is published only for areas of 50,000 people or more.
- **Korea, "second generation invisible":** MOIS counts naturalised citizens and immigrants' children by former or parent nationality.
- **Mexico, Tier 3:** it is Tier 2, because self-ascription and Afro-Mexican identity are published by municipality and AGEB.
- **CIA Factbook, "may no longer be updated":** it was shut down on 4 February 2026. Use an archived 2025 edition or other cross-checks.
- **LEDA, "still maintained":** last commit June 2024.
- **Protomaps, "no constraints":** it requires OpenStreetMap attribution.
- **GHS-SMOD at the grid's resolution:** it is 1 km only.
- **tippecanoe "fixed random thinning":** `-r` keeps every k-th point along a space-filling curve. It ignores group, so shares hold, but it is not random. Random thinning needs a seeded per-dot `minzoom` (tested; see `global.md`).

**Partly right:**

- **China:** county tables exist, but only in print.
- **Ethiopia:** published data reach zone, not woreda.
- **Vietnam and the Philippines:** official data reach province only. Finer units come from IPUMS samples.
- **Pakistan:** no data for AJK or Gilgit-Baltistan.
- **Russia:** the gap is 16.6M not stated (11%), against 5.6M in 2010. Municipal tables are scattered across regional publications.
- **Germany:** grid data have citizenship for 12 named countries and 5 birthplace groups. "Migration background" was replaced by a new census measure.
- **Northern Ireland:** the finest unit is the Data Zone.
- **SIDE:** 47 countries, but ethnic layers for only 31, and none after 2014.
- **Turkey:** modern surveys are by 12 regions.

**Confirmed:**

- **US:** the Detailed DHC-A reaches tract and is the better primary source.
- **Brazil:** sector-level colour or race, indigenous and quilombola tables, released in 2024.
- **Canada:** ethnic or cultural origin at dissemination area.
- **India:** no caste count since 1931. Census 2027 will enumerate caste in February 2027; no results yet.
- **WorldPop:** the Global2 R2025A release has constrained 100 m grids for 2015–2030, CC BY 4.0. It comes per country and is labelled alpha.
- **Python stack:** geopandas, rasterio, pyarrow, duckdb and pyogrio install on Python 3.13.
- **tippecanoe:** v2.82.0 builds from source here.

**Could not verify:**

- Kenya's 2019 volume IV (KNBS unreachable).
- Bangladesh's upazila tables (BBS unreachable; search results only).
- Russian sources (Rosstat unreachable; search results only).
- UN DESA migrant stock (un.org blocks this container; the 2024 revision is confirmed by search only).

## 4. Rules that the verified data make unworkable, and proposed changes

*Agent* marks changes within the agent's delegation, already applied and logged in `DECISIONS.md`. *Owner* marks changes that need approval.

| # | Rule (brief section) | Problem found | Proposed change | Who |
|---|---|---|---|---|
| R1 | `basis` values (§4) | Japan, Korea, Italy, the Gulf and others count **citizenship**, not birthplace | Add `citizenship` | agent, done (D-008) |
| R2 | "Prefer the NSO; if unobtainable drop a tier" (§6) | Data exist but bot walls or TLS block download: Canada, Russia, Indonesia, the Philippines, Thailand, South Africa, Kenya and others | "Obtainable" includes a faithful mirror recorded with a checksum, a one-off manual download, or licensed microdata pending approval. Drop a tier only if none works. New `source.yaml` fields. | agent, done (D-009) |
| R3 | Tiers (§6) | Tier 2 mixes official district tables with 1–10% sample estimates. Tier also mixes what is measured with resolution (Pakistan proxy at tehsil; Myanmar administrative and stale). | Tier 2a = official tables; 2b = estimates from census samples. Record `unit_level`, `sample_fraction` and `confidence` separately from `tier`. | agent, done (D-010) |
| R4 | Tier 3 proxy at the small unit (§6) | France: origin mix only at 50k+. Germany: 12 named countries. | **Two-level proxy**: the small unit gives the foreign-origin total; the smallest enclosing unit with detail gives the origin mix (`mix_level`). | agent, done (D-011) |
| R5 | Majority = population minus foreign origin (§5) | Fails where the "majority" hides large uncounted groups: Iran, Turkey, Thailand. Also mislabels French overseas departments, ethnic-German returnees and Italians born abroad. | Use the residual only where independent sources put the majority above ~85%; otherwise use the Tier 4 model. Allow per-territory residual leaves (Réunionnais, Antillean…). | owner |
| R6 | Immigrants get the origin country's ethnic mix (§5) | Wrong for co-ethnic return migrants, a large share of foreigners in Korea, Japan and Germany: Joseonjok, Koryo-saram, Nikkei Brazilians, Aussiedler, oriundi. | Map co-ethnic categories directly where a source separates them. Otherwise ship cited `diaspora_overrides.csv` rows for each known stream. Required, not optional. | owner |
| R7 | Tier 4 model step 4 needs national group totals (§7) | No national totals exist for Nigeria, DR Congo, Tanzania or Sudan | Allow survey-weighted national shares (DHS, Afrobarometer pooled over rounds) as totals, `basis: modelled`, `confidence: low`. Use EPR shares only as a last resort. | owner |
| R8 | Tier 4 homeland polygons vs rule 8 (§7, §3) | Survey categories are coarser than the polygons: DR Congo has 9 DHS clusters against hundreds of Murdock groups | In Tier 4 the leaves are the survey or census categories. Polygons are only spatial weights for the category they crosswalk to. | owner |
| R9 | Tier 4 inputs | Tanzania and Sudan have no SIDE and no DHS ethnicity | Record per country which model inputs exist. Without survey ethnicity, confidence is "very low" and the country shows as shaded areas, not individual dots, at high zoom. | owner |
| R10 | South Africa "split race by a second variable" (§5) | Small-area data give race and language as separate counts, with no cross-tab | Allow iterative proportional fitting (IPF) of the two, seeded by the same census's municipal cross-tab from its 10% sample | owner |
| R11 | Unnamed "Mixed" categories (§5) | Scotland 2022 and NI 2021 have a single "Mixed"; the US has "alone or in combination" | Use a "Mixed, unspecified (country)" leaf under L1 22, or split by the nearest named-mix distribution, flagged `modelled` | owner |
| R12 | Leaf threshold (§3) | US DDHC-A alone has 2,996 groups, Brazil 391 indigenous peoples, Colombia 115. The leaf count would far exceed 2,000. | A census-reported group gets a leaf if it has ≥1,000 people in that country or ≥100,000 worldwide. Otherwise it becomes L4 or "Other <parent>"; raw counts are kept. | owner |
| R13 | Milestone 1 check "within 1% of the census" (§10) | Ill-defined for multi-response and noise-protected sources (Canada rounding, US differential privacy, UK perturbation) | Compare with the source's own aggregated totals; compare with published national totals only for groups ≥10,000 | owner |
| R14 | Russia "not stated" (§3 rule 7) | 11% nationally, much higher in big cities | Decision 6 above | owner |
| R15 | Mestizo residual (§5) | Mexico's indigenous total is 6% by language and 19% by self-ascription, a difference of 16M people | Self-ascription sets the indigenous total; language only splits it into named groups | owner |
| R16 | Scheduled Tribes override language (§5) | No method given; tribe counts (district) and language counts (sub-district) overlap | Within each district, assign named tribes first and subtract them from their own language, then pro rata. Distribute to sub-districts by total-ST share. | owner |
| R17 | Umbrella categories (§3 rule 8) | Philippine "Bisaya" (14%) overlaps Cebuano and others; Kenya's "Kenyan" answer | An explicit "unspecified" leaf; never split by sibling shares | agent (follows rules 7 and 8) |
| R18 | Philippines basis (§3 rule 1) | Asked "by descent", answered by one household member | `basis: ancestry`; add a `reporter` field (self, household proxy, enumerator) | owner |
| R19 | Religion as proxy (§5) | Thai Muslims are Malay only in the far south. Copts are not covered. | A religion proxy must state its geographic scope. Copts default to a hidden L4, as Lebanon's confessions do. | owner |
| R20 | Displacement (§5) | Lists origin countries only | Also flag host countries (Turkey, Iran, Egypt, Bangladesh camps). Allow a camp **overlay** population with dots only inside camp polygons (UNHCR counts). Add Ethiopia and eastern DR Congo to `stale`. | owner |
| R21 | Disputed areas (§12) | Pakistan's tables exclude AJK and GB | Per-territory source table; uncovered territories fall back to Tier 4 | agent, at milestone 3 |
| R22 | Reference year "latest available" (§13) | Indonesia's newest data cannot be used at regency level | Use the latest year obtainable at the chosen unit, rescaled to newer national or provincial shares where published (this does not split categories, so rule 8 is respected) | owner |
| R23 | Boundaries (§9) | Vietnam's 2019 districts were abolished in 2025; Indonesian regencies have been split | `units` carries a `boundary_vintage`; prefer source-supplied boundaries (IPUMS GIS) for that year | agent, done (D-009) |

## What happens next

The plan for **milestone 1 is the United Kingdom**, not Canada (DECISIONS D-007). Every UK source can be downloaded directly, each person has exactly one ethnic group, and the 288-category detailed table supports splits. England and Wales come first, then Scotland and Northern Ireland. Canada's official hosts block this container, and its multiple-response, randomly rounded counts make the 1% check poorly defined.

Before UK work starts:

- install the geo stack;
- build tippecanoe 2.82.0;
- download the WorldPop GBR 100 m grid;
- write the GBR adapter from the Nomis API.

Nothing in milestone 1 depends on decisions 1–3. It does need decisions 4 and 5, or the defaults.
