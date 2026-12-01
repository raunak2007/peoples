# Audit 3: country compositions against reference sources

Date: 1 December 2026. Auditor: Claude (read-only audit; no code, taxonomy or source files were changed and no build was run).

**Data snapshot.** Every number below was re-read at 19:10 from `data/stats/<ISO3>.json` after the last rebuild finished (`data/chain2.log`: "chain exit 0"). That run followed a full rebuild started at 17:44 (`full_build_model.log`, `full_build_adp.log`), a retry of 48 failed countries (`chain.log`) and separate runs for USA, China and Russia (`chain2.log`). No stats file for a country over 1M is older than 17:44. Where a value changed during the audit, the item says so. Build problems found while waiting (invalid leaf `nwe.dutch` in `taxonomy/settler_identity.csv`, stale stats propagating it through `origin.py`, a Kuwait Arab-split bug, out-of-memory kills, a `model_regions()` argument error) were reported to the coordinator and fixed before this snapshot.

**Method.** For all 160 countries with more than 1 million people I computed the share of every leaf, the macro groups (`taxonomy/macro.yaml`) and the Jewish total, and compared them with the latest census ethnic, racial or ancestry table, or else the CIA World Factbook, or (for language proxies only) a census language table or Ethnologue. Joshua Project was not used. Thresholds: (a) off by more than 5 points or by a factor of 2 for groups over 1% of the reference; (b) groups over 1% in the reference but absent; (c) groups that should be about 0 but are large; (d) large unknown shares; (e) misnamed or misfiled groups. "People affected" is the number of people the map puts in the wrong group (the larger of the excess and the shortfall), at the map's own national total.

Confidence: **high** = census or official count, direct comparison; **medium** = official figure with a definitional gap, or a reputable estimate; **low** = only estimates exist, or references disagree.

---

## Summary table (ranked by people affected)

| # | Country | Group(s) | Map | Reference | People affected | Main cause | Conf. |
|---|---|---|---|---|---|---|---|
| 1 | Indonesia | Javanese, Lampung, Palembang, Madurese (too many); Bugis, Batak, Bantenese, Sundanese, Betawi (too few) | Javanese 44.9%, Lampung 3.4%, Palembang 3.2%, Bugis 0.7%, Batak 1.1%, Bantenese 0% | 40.2%, 0.58%, 0.53%, 2.69%, 3.58%, 1.97% (BPS 2010) | ~37 M | EPR shares + EPR remainder given to GREG-only groups | high |
| 2 | Mexico (+ 11 other Latin American countries) | White people filed as `seu.spanish` | MEX 20.7% "Spanish" (27.2 M); COL 28.0% (14.9 M); VEN 43.2% (12.3 M) | CIA: "other 10% (mostly European)"; Latinobarómetro 2024 8.1% | ~14 M in MEX (~77 M labelled "Spanish" region-wide) | new white overlay (LAPOP 2026) + leaf choice | low-medium |
| 3 | Sudan | Sudanese Arab too few; "Other Central Sudanic peoples" far too many | Arab 48.7%, Other Central Sudanic 26.4% (13.4 M) | Arab ~70% (CIA) | ~11 M | EPR "Other Northern Groups" (22%) not crosswalked; remainder dumped on a GREG-only group | medium |
| 4 | (resolved) | Jewish (owner's original complaint) | world 15.73 M now; USA 6.30 M, ISR 6.66 M, FRA 437k, IRN 9k | world 15.74 M (DellaPergola 2024) | 0 now (6.6 M missing at 18:30) | fixed by the final rebuilds | high |
| 5 | 14 diaspora countries | People of Indian origin given India's national language mix | MYS Tamil 0.33%; Gulf Malayali 0.2-1.0% | MYS Indians ~6.7%, mostly Tamil; Kerala emigrants ~1.8 M in GCC | ~5-6 M | `origin:sas.indian_unspecified` and UN-stock migrants use IND mix | medium |
| 6 | Turkey | Arab (Turkey) | 5.45% (4.77 M) | ~0.7-1.4% citizens (KONDA 2006/2007) | ~3.9 M | EPR remainder (6.3%) to GREG Arab polygons | medium |
| 7 | Uzbekistan, Kyrgyzstan, Belarus, Tajikistan | Russians too many; titular group, Kazakhs, Dungans too few | UZB Russian 7.9%, Kazakh 0.04%; KGZ Russian 14.7%; BLR 14.8%; TJK 2.4% | UZB 1.6%, 1.8% (2026 census); KGZ 4.1% (2022); BLR 7.5% (2019); TJK 0.3% (2020) | ~6 M | EPR (1990s) shares; Russia-born residents given Russia's mix | high |
| 8 | Honduras, Paraguay, El Salvador, Nicaragua, Panama | White (new overlay) | HND 30.2%, PRY 45.3%, SLV 24.4%, NIC 25.7%, PAN 15.3% | CIA: HND 1%, PRY "mestizo 95%", SLV 12.7% (2007 census), NIC 17%, PAN 6.7% | ~7.5 M | LAPOP 2026 self-ID vs census/CIA | low |
| 9 | France, Germany (and other nationality/birthplace adapters) | Maghrebi, Sub-Saharan and Turkish origin under-shown | FRA Maghreb ~2.9%, Sub-Saharan 1.9%; DEU Turkish 1.26% | FRA immigrants+children: Maghreb ~6.9%, SSA ~4%; DEU Turkish origin 2.9 M (3.5%) | ~6 M | census measures immigrants or citizens only | medium |
| 10 | Somalia | Somali Bantu and other non-Somali | 0% | 15% (CIA 2021) | ~2.9 M | EPR codes Somalia 100% Somali | medium |
| 11 | Bolivia | Quechua, Aymara | 30.6%, 24.7% (55% Indigenous) | 14.5%, 14.0% (38.7% Indigenous + Afro; 2024 census) | ~2.4 M | EPR uses 2001 census | high |
| 12 | Venezuela | Afro-Venezuelan | 11.95% | 3.6% (2011 census) | ~2.4 M | EPR 12.5% | high |
| 13 | Ecuador | Indigenous too many, mestizo too few | Ind. 13.5%, mestizo+montubio 73.8% | 7.7%, 85.2% (2022 census) | ~2.1 M | EPR shares | high |
| 14 | Guatemala | Maya | 51.6% | 41.7% (2018 census) | ~1.8 M | EPR 51.5% | high |
| 15 | Bangladesh | Rohingya filed as Bamar, Han, Malay, Javanese, Lao | Bamar 0.49%, Han 0.18%, Rohingya ~0 | ~1.15 M Rohingya refugees (UNHCR 2025) | ~1.6 M | UN stock (MMR, CHN, MYS, IDN, LAO origins) given origin mixes | high |
| 16 | Peru | Matsés, Murui (Uitoto), Bora, Siona-Secoya | 2.1%, 1.2%, 0.7%, 0.5% (4.6% Amazonian) | all Amazonian peoples 0.3-0.9% (2017 census) | ~1.4 M | EPR remainder (4.8%) to GREG Amazon polygons around Iquitos | high |
| 17 | United Kingdom, Ireland | Black Africans filed as Afro-Caribbean (GBR) / Afro-Brazilian (IRL) | GBR Afro-Caribbean 2.75%; IRL Afro-Brazilian 1.51% | E&W Black Caribbean 1.0%, Black African 2.5% (2021); IRL Black 1.5%, Brazilians ~0.5% | ~1.2 M | `resolve` continent step counts `afd.*` as African | high |
| 18 | Angola | Mestiço and European | 0% | 3% (CIA) | ~1.15 M | not in EPR or GREG | medium |
| 19 | Guinea-Bissau | Balanta, Manjak, Papel too many; Fula and Mandinka almost absent | Balanta 55.9%, Manjak 26.1%, Fula 0.2%, Mandinka 0.06% | Balanta 22.5%, Manjaco 8.3%, Fula 28.5%, Mandinka 14.7% (2009 census) | ~1.0 M | EPR covers only 53% of the country | high |
| 20 | Croatia, Serbia, Slovenia | Serbs, Bosniaks, Croats (birthplace mixes) | HRV Serb 8.0%, Bosniak 5.7%; SRB Croat 4.5%, Bosniak 4.5% | HRV 3.2%, 0.6% (2021); SRB 0.6%, 2.3% (2022) | ~0.9 M | UN stock: refugees born in BIH/HRV given those countries' mixes | high |
| 21 | Panama | Afro-Panamanian, Indigenous | 15.3%, 12.0% | 31.7%, 17.2% (2023 census) | ~0.75 M | EPR shares | high |

Items 22-40 are in the full list below.

---

## Systemic causes (fix these first)

Most problems come from six mechanisms. Fixing a mechanism fixes many countries at once.

**S1. The EPR remainder is dumped on GREG-only groups.** In `pipeline/model_tier4.py`, national targets come from EPR 2021; when they sum to less than 1, "the remainder keeps the GREG-only composition". In practice IPF gives the *whole* remainder to whatever GREG polygons carry a group that has no target, however small that group really is, and those polygons often contain big cities. Examples: Mongolia's remainder (11%) became Evenk (10.9%); Peru's (4.8%) became Matsés, Murui and Bora; Guinea-Bissau's (47%) became Biafada in the 17:25 build and was spread over Balanta, Manjak and Papel in the 17:46 build; Sudan's (28%) became Nubian (19.6%) at 17:25 and "Other Central Sudanic" (26.4%) at 17:47; Sri Lanka's (1%) became Vedda; Zimbabwe's (3%) became Subiya; Tajikistan's (2.1%) became Central Asian Arab; Paraguay's (3.5%) became Terena; Indonesia's (20%) became Lampung, Palembang, Banjar, Betawi and Sasak; Turkey's (6.3%) became "Arab (Turkey)". Fix: (i) cap any GREG-only group at its GREG homeland population times a plausible density, or spread the remainder over *all* groups in proportion to their targets; (ii) better, give these countries a `sources/<ISO3>/national_targets.csv` that sums to 1 (tables are proposed below).

**S2. Birthplace is treated as ethnicity for co-ethnic return and refugee migration.** `pipeline/migrants.py` gives UN DESA migrants their birth country's ethnic mix. That is wrong where most migrants are co-ethnics: Armenians born in Azerbaijan (187k in Armenia, shown 90% Azerbaijani), Azerbaijanis born in Armenia (117k in Azerbaijan, shown Armenian), Serbs born in Croatia and Bosnia (501k in Serbia), Croats born in Bosnia (363k in Croatia), Greeks born in Germany, Georgia and Russia (273k in Greece), people born in the Russian SFSR living in Uzbekistan (866k), Belarus (665k), Tajikistan (236k) and Kyrgyzstan (107k), Palestinians and Jordanians born in the Gulf (Emirati 1.3% in Jordan), and Rohingya born in Myanmar (1.25M in Bangladesh, shown Bamar). Fix: `taxonomy/diaspora_overrides.csv` rows for these pairs (proposed below), or a list of "co-ethnic" pairs where migrants take the destination's own majority.

**S3. EPR 2021 sizes are stale.** EPR sizes often reflect 1990s or 2000s data: Bolivia (2001 census, 55% Quechua+Aymara), Guatemala (Maya 51.5%), Ecuador (Indigenous 14%), Venezuela (Afro 12.5%), Panama (Afro 16%), Albania (Greeks 8%), Uzbekistan (Russians 5.5%), Kyrgyzstan (Russians 12.5%), Iran (Armenians 0.58%, Assyrians 0.34%), Indonesia (Javanese 45%, Madurese 5%). Fix: a census-based `national_targets.csv` per country.

**S4. The Indian origin mix is India's national language mix.** 12.75M people are resolved through `origin:sas.indian_unspecified` (USA 5.03M, Malaysia 2.19M, UK 2.04M, Canada 1.17M, Myanmar 1.09M, Australia 0.64M, NZ 0.27M, Singapore 0.15M), and ~9M Indians in the Gulf come in through UN stock with the same mix. Diasporas do not look like India: Malaysian and Burmese Indians are mostly Tamil, Gulf Indians are heavily Malayali, Tamil and Telugu, and UK and Canadian Indians are heavily Punjabi and Gujarati. The map instead shows Hindi, Bhojpuri, Marathi, Rajasthani and even Bhil and Gond. Fix: `diaspora_overrides.csv` rows (destination, IND) from destination language censuses (UK 2021 main language, Canada 2021 mother tongue, US ACS language spoken at home) and from the Kerala Migration Survey for the Gulf.

**S5. Continent-only answers are resolved with `afd.*` as "African".** `pipeline/resolve.py` resolves `unk.african_unspecified` and `unk.black_unspecified` using the unit's own groups in the `african` macro, which includes Afro-Caribbean, Afro-Brazilian and other diaspora-of-the-Americas leaves (`afd.*`, parent `waf`). In Ireland every "Black or Black Irish - African" person (≈80k) became Afro-Brazilian; in Britain ~0.93M "African unspecified" plus ~0.35M "Black unspecified" mostly became Afro-Caribbean. Fix: exclude `afd.*` when resolving `unk.african_unspecified` (resolve it with continental-African leaves or UN-stock African origins), and keep `unk.black_unspecified` proportional to the unit's African *and* Caribbean groups.

**S6. Nationality or birthplace adapters miss the second generation.** Germany (Zensus nationality), Italy and Spain (nationality), France (immigrants only) count foreign citizens or the foreign-born, so naturalised people and children of immigrants appear as the majority. For an ancestry map this under-shows Turks in Germany, Maghrebis and Sub-Saharan Africans in France, and Latin Americans and Moroccans in Spain by a factor of 2-3. Fix: a national overlay like the Jewish one, using Destatis Mikrozensus (migration background by origin country), INSEE "descendants d'immigrés" by origin, and INE Spain (born abroad).

---

## Full ranked list

### 1. Indonesia: 2010 census proportions not reproduced (≈37M people misfiled)
- **Map** (`IDN.json`, 284.6M): Javanese 44.94%, Sundanese 12.98%, Madurese 4.99%, Lampung 3.41%, Palembang 3.16%, Malay 3.03%, Minangkabau 3.00%, Han 2.04%, Betawi 1.58%, Batak (all leaves) 1.12%, Bugis 0.70%, Bantenese 0%, Balinese 1.00%, Acehnese 1.00%.
- **Reference**: BPS Population Census 2010, ethnicity (Na'im and Syaputra 2011, *Kewarganegaraan, Suku Bangsa, Agama dan Bahasa Sehari-hari Penduduk Indonesia*), as tabulated in https://en.wikipedia.org/wiki/Ethnic_groups_in_Indonesia; "new classification" in Ananta et al. (2015), *Demography of Indonesia's Ethnicity*, ISEAS, https://www.cambridge.org/core/books/demography-of-indonesias-ethnicity/ethnic-diversity-new-demographic-evidence/E9DB3F27862984AFE61E1ACBBFE8E6EC. Javanese 40.22%, Sundanese 15.50%, Batak 3.58%, Madurese 3.03%, Betawi 2.88%, Minangkabau 2.73%, Bugis 2.69%, Bantenese 1.97%, Banjar 1.74%, Balinese 1.67%, Acehnese 1.44%, Sasak 1.34%, Dayak 1.27%, Chinese 1.20%, Lampung 0.58%, Palembang 0.53% (all South Sumatran groups 2.16%).
- **Gaps**: Javanese +13.4M, Lampung +8.1M (factor 5.9), Palembang +2.9M to +7.5M, Madurese +5.6M, Han +2.4M; Sundanese −7.2M, Batak −7.0M (factor 3.2), Bugis −5.7M (factor 3.8), Bantenese −5.6M (absent; `aun.bantenese` exists), Betawi −3.7M, Balinese −1.9M.
- **Cause**: EPR 2021 sizes (Javanese 0.45, Madura 0.05, Bataks 0.02) cover only 79.7%; the other 20% goes to GREG-only groups (S1). Lampung and South Sumatra polygons are now majority Javanese transmigrant areas, so GREG puts millions of Javanese there as "Lampung" and "Palembang". The Chinese figure (EPR 2%) may be closer to reality than the census (undercount is likely), so treat Han as uncertain.
- **Fix**: `sources/IDN/national_targets.csv` from BPS 2010 (rows above, `source`="BPS SP2010 via Na'im & Syaputra 2011 / Ananta et al. 2015", year 2010), summing to 1 with an "other" remainder spread over the existing small-group leaves. The IPUMS-International adapter (pending) would supersede it.
- Confidence: high.

### 2. Latin America: white people filed as `seu.spanish`, Mexico share disputed (~14M in Mexico)
- **Map**: the new white overlay (`taxonomy/overlays/latam_selfid.csv`) adds people to `seu.spanish` ("Spanish") where no origin mix is cited: Mexico 20.69% (27.2M), Colombia 28.00% (14.9M), Venezuela 43.16% (12.3M; the census-based `edn.blanco_ven` was merged into it in the 18:38 build), Chile 47.07% (9.3M), Paraguay 45.29% (3.16M), Honduras 30.15% (3.29M), Costa Rica 37.45% (1.93M), Nicaragua 25.74% (1.79M), El Salvador 24.43% (1.55M), Bolivia 9.21% (1.15M), Panama 15.28% (0.69M), Guatemala 3.63%. In total about 77M people are labelled "Spanish" in Latin America. (Brazil's whites are now split Portuguese 26.9%, Italian 7.9%, Spanish 3.4%, German 1.1%, European unspecified 4.2%, and Argentina's into Italian 26.8%, Spanish 19.3%, plus a new `mix.mestizo_arg` 40.8%; neither split has a census reference, so they are not flagged, but Argentina's 40.8% mestizo rests on one survey (LAPOP 2026 39.7%) against CIA's undivided "European and mestizo 97.2%".)
- **Reference (Mexico)**: CIA World Factbook, Mexico, Ethnic groups: "Mestizo 62%, predominantly Amerindian 21%, Amerindian 7%, other 10% (mostly European) (2012 est.)", https://www.cia.gov/the-world-factbook/countries/mexico/. Latinobarómetro 2024 gives 8.1% white (cited in `latam_selfid.csv` itself). Mexico's census asks no race question.
- **Problem (e)**: "Spanish" is the ethnic group of Spain. A white Mexican or Chilean with unknown origins is not a Spaniard, and the project uses `edn.blanco_<iso>` ("White, no origin reported") for census whites elsewhere (Cuba, Dominican Republic, Peru, Ecuador, Uruguay). **Problem (a)**: Mexico's 20.7% is twice the CIA figure and 2.6 times Latinobarómetro's; the overlay notes say the two surveys "disagree by 12 pts".
- **Cause**: overlay design (`pipeline/overlay.py` §2: "Spanish where no mix is cited").
- **Fix**: (i) create `edn.blanco_mex`, `edn.blanco_chl`, `edn.blanco_hnd`, etc. (or one `edn.white_latam_unspecified`) and send overlay people there unless `latam_white_origin.csv` cites an origin survey; (ii) for Mexico use the midpoint of the two surveys or Latinobarómetro (8-14%), and record the choice in DECISIONS.md.
- Confidence: low-medium (references disagree; the naming problem is certain).

### 3. Sudan: Arabs too few, "Other Central Sudanic peoples" far too many (~11M)
- **Map** (`SDN.json`, 50.85M, full rebuild 17:47): Sudanese Arab 48.73%, Other Central Sudanic peoples 26.42% (13.4M), Beja 8.62%, Nuba 6.69%, Fur 2.86%, Nubian 0.01%. (The 17:25 build had Nubian 19.63% and Other Central Sudanic 6.49%: the remainder moved from one GREG-only group to another between builds, which shows how arbitrary S1 is.)
- **Reference**: CIA World Factbook, Sudan: "Sudanese Arab (approximately 70%), Fur, Beja, Nuba, Ingessana, Uduk, Fallata, Masalit, Dajo, Gimir, Tunjur, Berti", https://www.cia.gov/the-world-factbook/countries/sudan/. "Other Central Sudanic" peoples (e.g. Kresh, Banda, Bongo-Bagirmi groups) live mainly in South Sudan, CAR and Chad; in Sudan they are a small southwestern minority. Nubian languages are spoken by roughly 1M people (Ethnologue: Nobiin https://www.ethnologue.com/language/fia/, Andaandi/Dongolawi https://www.ethnologue.com/language/dgl/; language proxy only), so the 0.01% Nubian now on the map is also too low.
- **Cause**: EPR 2021 Sudan has "Other Northern Groups" (gwgroupid 62510000) at 22%, which has no row in `taxonomy/seed/xwalk_epr_africa.csv`, so 28% of the country (with migrants) is left to GREG-only groups (S1).
- **Fix**: crosswalk EPR 62510000 "Other Northern Groups" (mostly Arabised riverain and central groups) to `mena.sudanese_arab` (≈0.85) and `mena.nubian` (≈0.10) plus `waf.fula`/Fallata (≈0.05); or `sources/SDN/national_targets.csv` with Sudanese Arab 0.70, Beja 0.06-0.09, Nuba 0.07, Fur 0.03, Nubian 0.02, Masalit 0.015, Zaghawa 0.005. Also the 2023-26 war displaced ~4M abroad (Egypt, Chad, South Sudan); see item 25.
- Confidence: medium (no census since 2008 with ethnicity).

### 4. Jewish layer: now matches the cited targets (resolved during the audit)
- **Map (19:10)**: world Jewish total 15,732,885 against DellaPergola's 15,736,800 (AJYB 2024, Table 8.17, as compiled in `taxonomy/overlays/jewish_countries.csv`; https://www.cbs.gov.il/he/Documents/World%20DellaPergola%202024%20complete.pdf). USA 6.30M (Ashkenazi 1.67% of the US), Israel 6,661,900, Palestine 491,100, France 437,461 (306k Sephardi, 118k Ashkenazi, 13k Mizrahi), Canada 400k, UK 313k, Argentina 170k, Russia 123k, Brazil 90k, Iran 9,000. Every country is within 1,100 of its target. The false Jewish populations in Jordan (70,691 at 16:10), Lebanon (14,576), Libya (9,615), Syria (18,274) and Saudi Arabia (6,062), which came from Palestinians' and Gulf migrants' origin mixes, are gone.
- **History during the audit**: at 18:30 the world total was only 9.08M, because USA, Brazil and Russia had not been rebuilt (out-of-memory kill) and Israel was 343k short (the European-minorities overlay took people from the Jews just placed). Both were fixed in the 18:47-19:05 builds.
- **Remaining small issue**: in Israel about 37k people born in Morocco, Iraq, Tunisia and Ethiopia (almost all Jews) still appear as `mena.moroccan_arab` 0.19%, `mena.iraqi_arab` 0.11%, `mena.tunisian_arab` 0.09%, `horn.oromo_people` 0.07% (UN-stock birthplaces). Fix: `diaspora_overrides.csv` rows `(ISR, MAR|IRQ|TUN|YEM|IRN|ETH …, Jewish subgroup, 1.0)`.
- Confidence: high.

### 5. Indian diaspora given India's national language mix (~5-6M misfiled; S4)
- **Malaysia** (`MYS.json`): Indians appear as Hindi 1.83%, Bengali 1.26%, Marathi 0.45%, Telugu 0.39%, Bhojpuri 0.37%, Tamil only 0.33% (120k people), plus Bhil, Gond and Santal. The census "Indian" category (6.7% of citizens, DOSM Census 2020, https://www.dosm.gov.my/portal-main/release-content/key-findings-population-and-housing-census-of-malaysia-2020-administrative-district) is mostly Tamil: about 80-90% (https://en.wikipedia.org/wiki/Tamil_Malaysians; no census split by subgroup was found, so the share is an estimate). Tamil should be about 1.8M, not 0.12M. Cause: `sources/MYS/crosswalk.csv` maps `indian` to `sas.indian_unspecified`, then `resolve` uses IND's mix (2.19M resolved). Some of the Bengali (Bangladeshi workers) and Nepali are real; the Hindi, Marathi, Bhojpuri are not.
- **Gulf** (`ARE`, `SAU`, `KWT`, `QAT`, `OMN`, `BHR`): Malayali is 0.99% in the UAE (111k), 0.17% in Saudi Arabia, 0.61% in Kuwait, 0.80% in Qatar; Hindi is 9.70% in the UAE. Reference: Kerala Migration Survey 2023 (IIMAD), 2.2M Kerala emigrants, 80.5% in the GCC, UAE the top destination (38.7% in KMS 2014), https://iimad.org/wp-content/uploads/2024/06/KMS-2023-Report.pdf and https://gulfnews.com/world/asia/india/90-of-kerala-diaspora-are-in-the-gulf-1.1386309; Indian nationals: UAE 43.26 lakh, Saudi Arabia 27.48, Kuwait 10.60, Qatar 8.29, Oman 6.75, Bahrain 3.15 (MEA, https://mea.gov.in/population-of-overseas-indians.htm). About 1.8M Malayalis live in the GCC against ~0.26M on the map. In the UAE, Bengali is 13.66% (1.53M) although Bangladeshis are roughly 0.75M; that looks like UN stock rather than the India mix (low confidence).
- **UK, Canada, USA, Australia, NZ, Myanmar**: the same India mix gives Bhojpuri, Rajasthani, Marathi and Adivasi groups in Leicester or Brampton. UK Indians are predominantly Punjabi and Gujarati, Canadian Indians predominantly Punjabi, Burmese Indians mostly Tamil, Telugu and Bengali/Chittagonian (direction certain, sizes not checked here).
- **Fix**: `diaspora_overrides.csv` rows `(MYS, IND)`: `dsa.tamil` 0.85, `dsa.telugu` 0.05, `dsa.malayali` 0.04, `sas.punjabi` 0.04, other 0.02 (cite DOSM 2010 Census detailed ethnic table if obtainable, else the Wikipedia estimate, confidence low); `(ARE|SAU|KWT|QAT|OMN|BHR, IND)`: shares from KMS 2023 + MEA state-of-origin emigration clearance data (Kerala, Tamil Nadu, Andhra/Telangana, UP, Bihar); `(GBR, IND)`, `(CAN, IND)`, `(USA, IND)` from the destination language census.
- Confidence: medium (direction certain; exact splits need a table).

### 6. Turkey: "Arab (Turkey)" ~4M too many
- **Map** (`TUR.json`, 87.6M): `mena.arab_tur` 5.45% (4.77M), plus Syrian 3.41% (2.99M), Iraqi Arab 0.40%. Kurd 15.02%, Zaza 1.99%, Roma 0.63%.
- **Reference**: no census since 1965. A 2006 survey found 0.7% ethnically Arab, and KONDA (2007) found 1.38% with Arabic as mother tongue (Washington Institute, https://www.washingtoninstitute.org/pdf/view/3334/en; KONDA 2006, https://konda.com.tr/uploads/2006-09-konda-social-structure-1-501550ceb29f9fde655152fd2e337dc873bb89462dadaf0f77a25daffe08669b.pdf). Including Syrian refugees, Arabs are 4.5-5.1% (Washington Institute). The map has 9.3%.
- **Cause**: EPR covers 93.7% (Turkish 0.75, Kurds 0.18, Roma 0.0066); the 6.3% remainder goes to GREG Arab polygons in the southeast (S1).
- **Fix**: `sources/TUR/national_targets.csv`: Turkish 0.72, Kurd 0.155, Zaza 0.02, Arab (Turkey) 0.012, Roma 0.01-0.03 (CoE estimates 0.5-2.75M; contested), Laz 0.003, Circassian 0.003, Syrian 0.028 (DGMM temporary protection, ~2.4M in 2025), other 0.01. Roma is very uncertain; flag in the source column.
- Confidence: medium.

### 7. Former Soviet republics: Russians too many, titular groups too few (~6M)
- **Uzbekistan** (36.7M): Russian 7.94% vs **1.6%**; Uzbek 83.32% vs **89.4%**; Kazakh 0.04% vs **1.81%** (707k); Tajik 5.24% vs **3.27%**; Karakalpak 2.60% vs 2.15%; Kyrgyz 0.01% vs **0.6%**; Turkmen ~0 vs **0.5%**; Koreans 0 vs ~174k (see the diaspora table). Reference: 2026 census preliminary results (15 Jan 2026), https://kun.uz/en/news/2026/06/30/census-ethnic-uzbeks-account-for-nearly-90-of-uzbekistans-population-7299d4 and https://daryo.uz/en/2026/06/30/uzbekistans-first-census-since-1989-reveals-ethnic-composition-of-39mn-population/. Affected ≈2.3M.
- **Kyrgyzstan** (7.24M): Russian 14.65% vs **4.1%**; Kyrgyz 68.39% vs **77.6%**; Uzbek 14.66% vs 14.2%; Dungan 0 vs **1.0%**; Uyghur 1.06% vs 0.5%. Reference: 2022 census, https://www.wikiwand.com/en/articles/Demographics_of_Kyrgyzstan (NSC tables at https://stat.gov.kg/en/opendata/category/312/). Affected ≈0.76M.
- **Belarus** (9.03M): Russian 14.80% vs **7.5%**; Belarusian 77.25% vs **84.9%**; Polish 2.89% vs 3.1%; Kazakh 0.60% (should be ~0). Reference: 2019 census, https://belstat.gov.by/en/ofitsialnaya-statistika/publications/catalogues-of-statistical-publications/results-of-the-2019-population-census-in-the-republic-of-belarus; https://en.wikipedia.org/wiki/Russians_in_Belarus (706,992 Russians). Affected ≈0.69M.
- **Tajikistan** (10.69M): Russian 2.37% vs **0.3%** (30,200); Tajik 80.02% (+Pamiri 2.14%) vs **86.1%**; Uzbek 11.98% vs 11.3%; Central Asian Arab 2.05% (219k) vs a few thousand. Reference: 2020 census via Minority Rights Group, https://minorityrights.org/app/uploads/2024/10/mrg-tajik-en-1-updated.pdf, and https://en.wikipedia.org/wiki/Russians_in_Tajikistan. Affected ≈0.45M.
- **Cause**: EPR sizes (UZB Russians 0.055, KGZ 0.125, BLR 0.083) plus S2: UN stock lists 866k Russia-born in Uzbekistan, 665k in Belarus, 236k in Tajikistan, 107k in Kyrgyzstan, all given Russia's mix (71% Russian). Many are Soviet-era births of local people. TJK's Arabs are S1.
- **Fix**: `national_targets.csv` for UZB (2026 census), KGZ (2022), BLR (2019), TJK (2020, Pamiri inside Tajik or split 0.02); plus `diaspora_overrides.csv` rows `(UZB|BLR|TJK|KGZ, RUS)` giving the destination's census mix, or drop RUS-born from these four.
- Confidence: high.

### 8. White overlay in Central America and Paraguay vs CIA (~7.5M)
- **Map**: Honduras white 30.2% (3.29M), Paraguay 45.3% (3.16M), El Salvador 24.4% (all `seu.spanish` since the 18:37 build), Nicaragua 25.8%, Panama 15.3%.
- **Reference**: CIA World Factbook: Honduras "Mestizo 90%, Amerindian 7%, African descent 2%, White 1%" (https://www.cia.gov/the-world-factbook/about/archives/2023/countries/honduras/summaries); Paraguay "mestizo 95%, other 5%" (https://www.cia.gov/the-world-factbook/countries/paraguay/); El Salvador "Mestizo 86.3%, White 12.7%, Amerindian 0.2%" (2007 census; https://www.cia.gov/the-world-factbook/countries/el-salvador/); Nicaragua "Mestizo 69%, White 17%, Black 9%, Amerindian 5%" (https://www.indexmundi.com/factbook/compare/nicaragua.honduras/demographics); Panama "White 6.7%" (2010). Latinobarómetro 2024 (cited in the overlay file): HND 20.9%, PRY 23.9%, SLV 18.0%.
- **Cause**: `latam_selfid.csv` uses LAPOP 2026 adult self-ID. The overlay notes already list the disagreement. The owner's rule (census, else CIA) points to the lower figures.
- **Fix**: for each country choose one figure and record why. If CIA is the rule: HND 0.01, PRY 0.05, SLV 0.127, NIC 0.17, PAN 0.067 in `latam_selfid.csv`. A defensible compromise is the lower of LAPOP and Latinobarómetro.
- Confidence: low (sources genuinely disagree).

### 9. France and Germany: second-generation origins missing (~6M; S6)
- **France** (`FRA.json`, 66.6M): Maghrebi groups (Algerian, Moroccan, Tunisian Arab, Amazigh, Kabyle, Shilha) total about 2.9%; Sub-Saharan African macro 1.95% (with Haitian 70k inside it). Reference: INSEE, *Immigrés et descendants d'immigrés*, édition 2023 and annual data 2025: 3.5M immigrants born in Africa in 2023, 60% of them in the Maghreb (≈2.1M); descendants of Maghrebi origin 2.54M and of African origin 3.88M (https://www.insee.fr/fr/statistiques/8612512; https://www.insee.fr/fr/statistiques/4186761). Maghreb first + second generation ≈4.6M (6.9%); Sub-Saharan ≈2.7M (4.1%), before third generation or Antilleans in mainland France. Map shortfall ≈2.7M Maghrebi, ≈1.4M Sub-Saharan.
- **Germany** (`DEU.json`, 84.4M): Turkish 1.26% (1.06M), Polish 0.89%, Russian 0.43%. Reference: Destatis Mikrozensus 2023 first results: people with a migration background from Turkey ≈2.9M, Poland 2.2M, Russia 1.4M (https://bpb.de/system/files/dokument_pdf/1.2.pdf; Destatis 2025 release https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/04/PD26_128_125.html). Turkish-origin shortfall ≈1.8M. (Many Russia/Poland-born are ethnic German Aussiedler, so only the Turkish gap is clear.)
- **Cause**: FRA counts immigrants (IMG1B), DEU counts nationality (Zensus 2022 Gitterdaten); naturalised people and children appear as French or German.
- **Fix**: a "second-generation" overlay per country (like the Jewish overlay): FRA national targets from INSEE immigrants + descendants by origin region, placed in proportion to the IRIS immigrant distribution; DEU from Mikrozensus migration background by origin country (Turkey 2.9M, Syria, Iraq, Afghanistan, Kosovo, Italy, Greece), placed in proportion to Zensus foreign-national cells. Same for ESP (INE born abroad) and ITA.
- Confidence: medium (definitions differ: migration background is not ethnicity).

### 10. Somalia: Somali Bantu absent (~2.9M)
- **Map** (`SOM.json`, 19.3M): Somali 99.77%.
- **Reference**: CIA World Factbook 2021: "Somali 85%, Bantu and other non-Somali 15% (including 30,000 Arabs)", https://www.cia.gov/the-world-factbook/about/archives/2021/countries/somalia. The current Factbook dropped the percentages.
- **Cause**: EPR Somalia = "Somali 1.0" (gwgroupid 52001000), so the existing leaf `bnt.somali_bantu` gets nobody.
- **Fix**: `sources/SOM/national_targets.csv`: `horn.somali` 0.85, `bnt.somali_bantu` 0.12 (Jubba and Shabelle valleys), Benadiri/Bajuni/Arab 0.03 (low confidence on the split).
- Confidence: medium.

### 11. Bolivia: Indigenous share from the 2001 census (~2.4M)
- **Map** (`BOL.json`, 12.5M): Quechua 30.58%, Aymara 24.65%, other Indigenous 3.0% (Indigenous macro 58.2%); mestizo 31.83%; "Spanish" 9.21%.
- **Reference**: INE Bolivia, Censo de Población y Vivienda 2024 (results 28 Aug 2025): 38.7% (4,302,484) identify with an Indigenous, originario-campesino or Afro-Bolivian people; Quechua 1,646,811 (14.5%), Aymara 1,595,451 (14.0%); 2012: 41%, 2001: 62%. https://www.lostiempos.com/actualidad/pais/20250829/baja-numero-autoidentificados-pueblos-indigenas-bolivia-se-urbaniza; https://cpv2024.ine.gob.bo/
- **Cause**: EPR (Quechua 0.31, Aymara 0.25 = 2001 census).
- **Fix**: `sources/BOL/national_targets.csv`: Quechua 0.145, Aymara 0.140, Guaraní 0.009, Chiquitano 0.009, other lowland 0.02, Afro-Bolivian 0.002, mestizo and white the rest (white via the overlay).
- Confidence: high.

### 12. Venezuela: Afro-Venezuelans three times too many (~2.4M)
- **Map** (`VEN.json`, 28.5M, 18:38 build): Afro-Venezuelan 11.95%; moreno 39.29%; white 43.5% ("Spanish" 43.16%, Italian, Portuguese).
- **Reference**: INE Venezuela, Censo 2011, autorreconocimiento: negra 2.9%, afrodescendiente 0.7%, morena 51.6%, blanca 43.6% (row VEN of the project's own `latam_selfid.csv`; https://ine.gob.ve/wp-content/uploads/2024/09/Censo-Nacional-2011.pdf).
- **Cause**: EPR "Afrovenezuelans 0.125" (crosswalk 10102000 → `afd.afro_venezuelan` 1.0); moreno is then squeezed.
- **Fix**: `sources/VEN/national_targets.csv` from the 2011 census (moreno 0.516, white 0.436, Afro 0.036, Indigenous 0.027). The Venezuelan origin mix also feeds Colombia, Peru, Ecuador, Chile, Panama, so this propagates.
- Confidence: high.

### 13. Ecuador: Indigenous too many, mestizo too few (~2.1M)
- **Map** (`ECU.json`, 18.2M): Indigenous macro 13.54%; mestizo 66.83% + montubio 6.99% + mulato 1.55%; Afro 4.80%; white 2.33%.
- **Reference**: INEC Censo 2022: mestizo 77.5%, Indigenous 7.7%, montubio 7.7%, Afro-Ecuadorian (incl. negro, mulato) 4.8%, white 2.2% (`latam_selfid.csv` row ECU; https://www.censoecuador.gob.ec/wp-content/uploads/2023/09/Presentacio%CC%81n_ResultadosClave_Censo_2022.pdf; https://primicias.ec/noticias/sociedad/censo-ecuador/resultados-poblacion-mestizos-afro-indigena).
- **Cause**: EPR (highland Kichwa 0.12 + lowland 0.02 = 14%).
- **Fix**: `sources/ECU/national_targets.csv` from the 2022 census; Kichwa pueblo splits keep the current crosswalk proportions.
- Confidence: high.

### 14. Guatemala: Maya ten points too high (~1.8M)
- **Map** (`GTM.json`, 18.6M): Indigenous macro 51.59% (K'iche' 13.84, Q'eqchi' 9.74, Kaqchikel 8.71, Mam 7.17); Ladino 44.24% + "Spanish" 3.63%; Xinka 0.30% (55k).
- **Reference**: INE Guatemala, Censo 2018: Maya 41.7%, Ladino 56.0%, Xinka 1.8%, Garífuna 0.1%, Afro 0.2%, foreign 0.2% (INE infographic, https://mail.cnbguatemala.org/images/6/6c/Infografias_-_resultados_del_censo_2018.pdf).
- **Cause**: EPR Maya 0.515, Xinca 0.003.
- **Fix**: `sources/GTM/national_targets.csv` from the 2018 census (Maya 0.417 split by the existing crosswalk shares, Xinka 0.018, Garífuna 0.001, Afro 0.002, Ladino 0.560). Xinka is (a): 1.8% reference, 0.30% on the map (factor 6).
- Confidence: high.

### 15. Bangladesh: Rohingya shown as Bamar, plus phantom Han, Malay, Javanese, Lao (~1.6M)
- **Map** (`BGD.json`, 174.6M): Bamar 0.49% (859k), Han 0.18% (309k), Malay 0.09%, Javanese 0.06%, Shan 0.06%, Lao 0.04%, Karen 0.05%; Rohingya (`sas.rohingya`) 8k.
- **Reference**: UNHCR, 1,148,529 Rohingya refugees (July 2025; ~1.19M with Bhasan Char, March 2026), https://data.unhcr.org/en/country/bgd. Bangladesh has no significant Bamar, Han, Malay or Lao population.
- **Cause**: S2. UN DESA 2024 stock for BGD: Myanmar 1,247k, Malaysia 274k, China 219k, Indonesia 206k, Laos 119k. The Myanmar row is the Rohingya; the others look like a data or name-matching error in the OWID copy (Bangladeshi returnees' children at most) and should be checked.
- **Fix**: `diaspora_overrides.csv` row `(BGD, MMR, sas.rohingya, 1.0)`; drop or override the BGD rows for MYS, CHN, IDN, LAO (e.g. `(BGD, MYS, sas.bengali, 1.0)`) after checking the UN source table.
- Confidence: high.

### 16. Peru: Amazonian peoples inflated around Iquitos (~1.4M)
- **Map** (`PER.json`, 34.0M): Matsés 2.13% (723k), Murui-Muinane 1.22% (414k), Bora 0.68%, Siona and Secoya 0.51%; Asháninka 0.17%.
- **Reference**: INEI, Censos Nacionales 2017, autoidentificación étnica (age 12+): nativo o indígena de la Amazonía 0.3% (79,266) in the summary table, 0.9% (212,823) in INEI's own report; Asháninka is the largest Amazonian people. https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1642/libro.pdf. The Matsés number about 3,000.
- **Cause**: S1. EPR covers 95.2%; the remainder goes to GREG polygons "Mayorunas" (→ Matsés), "Yure" (→ Uitoto, Bora), "Coreguaje, Sioni" (→ Siona-Secoya) in Loreto, which contain Iquitos.
- **Fix**: `sources/PER/national_targets.csv` from the 2017 census summing to 1 (mestizo 0.602, Quechua 0.223, white 0.059, Afro 0.036, Aymara 0.024, Amazonian 0.009 split by the current crosswalk, Venezuelan migrants from UN stock); or change the three GREG crosswalk rows to send most of the polygon to `mix.mestizo_per`.
- Confidence: high.

### 17. UK and Ireland: Black Africans resolved as Afro-Caribbean and Afro-Brazilian (~1.2M; S5)
- **Map**: GBR `afd.afro_caribbean` 2.75% (1.90M); continental-African leaves ≈1.1M. IRL `afd.afro_brazilian` 1.51% (80k), no other Black group.
- **Reference**: ONS Census 2021, England and Wales: Black African 1,488,381 (2.5%), Black Caribbean 623,119 (1.0%), Other Black 297,778 (0.5%), https://www.ons.gov.uk/peoplepopulationandcommunity/culturalidentity/ethnicity/bulletins/ethnicgroupenglandandwales/census2021. CSO Ireland Census 2022 Profile 5: Black or Black Irish – African 67,546, other Black 8,699 (≈1.5% together), https://www.cso.ie/en/releasesandpublications/ep/p-cpp5/censusofpopulation2022profile5-diversitymigrationethnicityirishtravellersreligion/ethnicgroupbackground/.
- **Cause**: `pipeline/resolve.py` step 3 (`CONTINENT`) uses the unit's `african` macro groups, which include `afd.*`. In Irish small areas the only named Black group is Brazilian "Black - other" (crosswalk row `IE|Black or Black Irish - any other Black background|Brazil → afd.afro_brazilian`), so all 69k "Black African" + 7k "Black unspecified" became Afro-Brazilian. In British LSOAs, African unspecified (929k) and Black unspecified (354k) went largely to Afro-Caribbean.
- **Fix**: code change in `resolve.py`: for `unk.african_unspecified`, restrict the donor set to non-`afd` African leaves, falling back to UN-stock African origins; for `unk.black_unspecified`, use African + Caribbean leaves but not Latin American ones.
- Confidence: high.

### 18. Angola: mestiços and Europeans absent (~1.15M)
- **Map** (`AGO.json`, 38.5M): Bantu groups 99.96%; Cape Verdean 0.02%.
- **Reference**: CIA World Factbook, Angola: "Ovimbundu 37%, Kimbundu 25%, Bakongo 13%, mestico 2%, European 1%, other 22%", https://www.cia.gov/the-world-factbook/countries/angola/.
- **Cause**: `xwalk_epr_africa.csv` maps EPR 54004000 "Mbundu-Mestico" to `bnt.mbundu` 0.92 and deliberately leaves the mestiço 0.08 unmapped, so it falls into the GREG remainder (S1) and ends up Bantu; no European row.
- **Fix**: add the row `AGO,Mbundu-Mestico,54004000,mix.mestico_ago,0.08` (the leaf exists); add AGO to `taxonomy/overlays/european_minorities.csv` (Portuguese ≈1%, Luanda).
- Confidence: medium.

### 19. Guinea-Bissau: Fula and Mandinka missing (~1.0M)
- **Map** (`GNB.json`, 2.23M, full rebuild 17:46): Balanta 55.94%, Manjak 26.11%, Papel 13.05%, Cape Verdean 3.76%, Fula 0.23%, Mandinka 0.06%, Biafada 0%. (The 17:25 build had Biafada 46.70% instead; again the remainder jumped between groups.)
- **Reference**: 2009 census: Fula 28.5%, Balanta 22.5%, Mandinga 14.7%, Papel 9.1%, Manjaco 8.3%, Beafada 3.5% (https://en.wikipedia.org/wiki/Demographics_of_Guinea-Bissau; https://www.worldatlas.com/articles/what-is-the-ethnic-composition-of-guinea-bissau.html); CIA 2015 est.: Balanta 30, Fulani 30, Manjaco 14, Mandinga 13, Papel 7 (https://www.cia.gov/the-world-factbook/about/archives/2022/countries/guinea-bissau/summaries).
- **Cause**: S1. EPR lists only Balanta, Manjaco, Papel, Cape Verdean (53%); the GREG Fula and Mandinka homelands get no target, and the 47% remainder was first given to Biafada and is now spread over the EPR groups.
- **Fix**: `sources/GNB/national_targets.csv` from the 2009 census.
- Confidence: high.

### 20. Croatia, Serbia, Slovenia: refugee birthplaces become ethnicities (~0.9M; S2)
- **Croatia** (3.86M): Serb 8.01% vs **3.20%**, Bosniak 5.70% vs **0.62%** (factor 9), Croat 82.15% vs **91.63%**. Reference: DZS Census 2021, https://n1info.hr/english/news/2021-census-shares-of-ethnic-croats-and-atheists-increase/ and https://en.wikipedia.org/wiki/2021_Croatian_census.
- **Serbia** (6.71M): Croat 4.49% vs **0.6%**, Bosniak 4.50% vs **2.3%**, Roma 0.47% vs **1.9-2.0%**, Hungarian 3.45% vs 2.8%. Reference: RZS Census 2022, https://popis2022.stat.gov.rs/en-us/5-vestisaopstenja/news-events/20230616-st/ and https://eurydice.eacea.ec.europa.eu/eurypedia/serbia/population-demographic-situation-languages-and-religions.
- **Slovenia** (2.12M): Serb 5.21%, Bosniak 4.22%, Croat 3.79% vs 2.0%, 1.6% (incl. "Muslim"), 1.8% at the last census with ethnicity (2002) (https://en.wikipedia.org/wiki/Demographics_of_Slovenia). Recent BiH labour migration makes part of this real, so low confidence.
- **Cause**: UN stock: Croatia has 363k BIH-born (mostly Bosnian Croats), Serbia 278k BIH-born and 223k HRV-born (mostly Serb refugees). They get BIH's and HRV's mixes.
- **Fix**: `national_targets.csv` for HRV (2021) and SRB (2022), which then absorb migrants via `unk.foreign_unspecified`; or overrides `(HRV, BIH, eeu.croat 0.75, eeu.bosniak 0.10, eeu.serb 0.15)` and `(SRB, HRV|BIH, eeu.serb 0.9 …)`.
- Confidence: high.

### 21. Panama: Afro-Panamanians and Indigenous too few (~0.75M)
- **Map** (`PAN.json`, 4.54M): Afro-Panamanian 14.33% (+ Afro-Venezuelan 0.5%), Indigenous 11.97%, white 16.1%.
- **Reference**: INEC, Censo de Población y Vivienda 2023: afrodescendiente 31.7% (1,286,857), indígena 17.2% (698,114), https://www.inec.gob.pa/archivos/Resumen%20ejecutivo_CNPyV%202023.pdf; https://www.swissinfo.ch/spa/el-32-8-de-la-población-de-panamá-se-reconoce-como-afrodescendiente/48328376.
- **Cause**: EPR (Afropanamanians 0.16, Ngäbe-Buglé 0.09, Kuna 0.025, Emberá 0.01). Note the census Afro question is separate from Indigenous and allows overlap with "mestizo"; a 31.7% Afro share in an ethnicity map is defensible but is the owner's call.
- **Fix**: `sources/PAN/national_targets.csv` from INEC 2023.
- Confidence: high on the census figures, medium on how to use an overlapping question.

### 22. Lebanon: Palestinians four times too many (~0.75M)
- **Map** (`LBN.json`, 5.83M): Palestinian 15.57% (907k).
- **Reference**: LPDC/CAS/PCBS census of Palestinian camps and gatherings 2017: 174,422 Palestinian refugees, https://www.pcbs.gov.ps/portals/_pcbs/PressRelease/Press_En_Leb-24-12-2017-en.pdf. UNRWA's registered figure (~490k) includes emigrants.
- **Cause**: EPR "Palestinians (Arab) 0.10" plus UN stock from PSE.
- **Fix**: `sources/LBN/national_targets.csv`: Palestinian ≈0.03-0.04 (2017 count + those outside camps), Syrians from UNHCR (~0.13), the rest by EPR confessional shares rescaled.
- Confidence: medium.

### 23. Iran: Armenians and Assyrians six times too many (~0.7M); Afghans mislabelled
- **Map** (`IRN.json`, 92.0M): Armenian 0.56% (518k), Assyrian 0.33% (304k); Pashtun 1.69% (1.56M), Tajik 1.03%, Hazara 0.46%.
- **Reference**: Statistical Centre of Iran, 2016 census: 130,158 Christians in total (Armenians + Assyro-Chaldeans), per Minority Rights Group, https://minorityrights.org/communities/christians/ (the US State Department cites 117,700). So Armenians + Assyrians ≤ ~130k.
- **Afghans**: Iran hosted roughly 3.5M Afghans before the 2024-25 deportations (UNHCR, https://data.unhcr.org/en/country/irn), mostly Hazara and Tajik; the map shows 1.56M Pashtun but only 0.42M Hazara. That comes from GREG Pashtun/Baloch polygons in Khorasan plus the AFG origin mix, not from refugee data (low confidence; no ethnic count of Afghans in Iran exists).
- **Cause**: EPR (Armenians 0.0058, Assyrians 0.0034) and S1.
- **Fix**: override EPR in `sources/IRN/national_targets.csv`: Armenian 0.001, Assyrian 0.0002 (cite the 2016 census religion table), keep the others.
- Confidence: high for Christians, low for Afghans.

### 24. Argentina: Indigenous misplaced (Kawésqar, Chorote) and Afro-Argentines too few (~0.7M)
- **Map** (`ARG.json`, 45.8M, 18:30 build): Kawésqar 0.78% (356k), Chorote (Iyojwa'ja) 0.24% (108k), Mapuche 0.33%, Qom 0.19%; Indigenous macro 3.10%; Afro (`afd.*`) 0.12% (56k).
- **Reference**: INDEC Censo 2022: 1,306,730 people (2.83%) identify as Indigenous or of Indigenous descent, https://www.indec.gob.ar/Nivel4/Tema/2/41/165 and https://www.rionegro.com.ar/sociedad/neuquen-entre-las-cinco-provincias-con-mayor-cantidad-de-poblacion-indigena-segun-el-censo-2022-3457147/; 162,262 Afro-descendant women = 0.7% of women (INDEC dossier 8M 2024, https://www.rionegro.com.ar/wp-content/uploads/2024/03/dosier_estadistico_8M_2024.pdf), i.e. ≈303k people. The Kawésqar are a Chilean people of a few thousand; Chorote number a few thousand.
- **Cause**: S1 (EPR 98.5%; remainder to GREG "Alacaluf" → Kawésqar and "Ashluslay, Choroti…" → Chorote, which cover Patagonian and Salta towns); Afro-Argentines are in no source.
- **Fix**: `sources/ARG/national_targets.csv` from INDEC 2022 with Indigenous by pueblo (2022 pueblo table; Mapuche is the largest), Afro 0.0066 (`afd.afro_argentine` if it exists).
- Confidence: high.

### 25. Egypt: Sudanese refugees too few (~0.6M)
- **Map** (`EGY.json`): Sudanese Arab 0.21% (249k) + Nubian 0.11%.
- **Reference**: UNHCR Egypt fact sheet (March 2026): ~841,000 registered Sudanese refugees and asylum-seekers; the Government of Egypt estimates 1.5M Sudanese arrivals since April 2023. https://www.unhcr.org/sites/default/files/2026-06/UNHCR-Egypt-Fact%20Sheet-March-2026.pdf
- **Cause**: UN DESA 2024 stock predates most arrivals.
- **Fix**: a `diaspora`-style overlay or `national_targets.csv` row for Sudanese (≥0.008, Cairo, Giza, Alexandria, Aswan), split by Sudan's own (corrected, item 3) mix.
- Confidence: medium (numbers move fast; returns began in 2025).

### 26. Armenia and Azerbaijan: each other's refugees swapped (~0.7M)
- **Armenia** (2.96M): Azerbaijani 5.93% (176k) vs **~0**; Armenian 90.14% vs **98.1%**; Georgian 0.85%. Reference: 2022 census, 98.1% Armenian, Yazidi 31,079, Russian 14,074, Assyrian 2,755, Kurd 1,663 (https://www.arka.am/en/news/society/armenia_s_permanent_population_stood_at_2_932_731_in_2022; https://en.wikipedia.org/wiki/Ethnic_minorities_in_Armenia).
- **Azerbaijan** (10.37M): Armenian 2.32% (240k) vs **~0** (the ~100k Karabakh Armenians left in September 2023; UNHCR Armenia, https://data.unhcr.org/en/country/arm); Tat 3.05% (316k) vs **0.3%** (2009 census, ~25k); Azerbaijani 90.52% vs **94.8%**; Lezgin 1.97% vs 1.7%; Talysh 1.28% vs 0.9% (2019 census, https://minorityrights.org/1922/azerbaijan/azerbaijan-overview.html; https://en.wikipedia.org/wiki/Census_in_Azerbaijan).
- **Cause**: S2 (187k AZE-born in Armenia, 117k ARM-born in Azerbaijan, all 1988-1994 refugees of the destination's ethnicity) plus EPR "Armenians 0.013" for Azerbaijan (Karabakh, now gone) and S1 for Tats.
- **Fix**: overrides `(ARM, AZE, iac.armenian_people, 1.0)`, `(AZE, ARM, iac.azerbaijani, 1.0)`, `(ARM, GEO, iac.armenian_people, 0.8 …)`; `sources/AZE/national_targets.csv` from 2019 census with Armenian 0.
- Confidence: high.

### 27. Afro-Costa Ricans and mulatos swapped (~0.26M)
- **Map** (`CRI.json`): `afd.afro_costa_rican` 6.18%, `mix.mulato_cri` 0.64%.
- **Reference**: INEC Censo 2011: negro/afrodescendiente 1.1%, mulato 6.7%, indígena 2.4%, chino 0.2%, blanco o mestizo 83.7% (CEPAL, https://celade.cepal.org/censosinfo/manuales/CR_IndicProvinciales_2011.pdf).
- **Cause (crosswalk error)**: `xwalk_epr_americas_oceania.csv` row `9402000 → afd.afro_costa_rican 0.85, mix.mulato_cri 0.15`. The census ratio is the reverse (1.1 : 6.7).
- **Fix**: change to `afd.afro_costa_rican 0.14`, `mix.mulato_cri 0.86`.
- Confidence: high.

### 28. Albania: Greeks ten times too many (~0.3M)
- **Map** (`ALB.json`, 2.78M): Greek 9.50% (264k), Macedonian 2.16% (60k), Albanian 87.75%.
- **Reference**: INSTAT Census 2023: Albanian 91.0%, Greek 23,485 (≈0.98%), Macedonian ≈0.07%, 5.6% no data (https://www.instat.gov.al/media/14303/cens-2023.pdf; https://en.wikipedia.org/wiki/Greeks_in_Albania; https://albaniantimes.al/?p=634).
- **Cause**: EPR "Greeks 0.08, Macedonians 0.02" (EPR uses a contested Greek-minority claim).
- **Fix**: `sources/ALB/national_targets.csv` from the 2023 census (Albanian 0.964 after removing non-response, Greek 0.010, Egyptian 0.004, Roma 0.003, Aromanian 0.001, Macedonian 0.001).
- Confidence: high.

### 29. Zimbabwe: Subiya and white Zimbabweans inflated (~0.6M)
- **Map** (`ZWE.json`, 16.8M): Subiya 2.94% (494k); European-descent 1.06% (178k; the former `edn.white_zwe` leaf is now resolved to English, Afrikaner etc.).
- **Reference**: CIA World Factbook, Zimbabwe: "African 99.4% (predominantly Shona; Ndebele is the second largest ethnic group), other 0.4%, unspecified 0.2% (2012 est.)", https://www.cia.gov/the-world-factbook/countries/zimbabwe/. White Zimbabweans are estimated at about 30,000 (https://en.wikipedia.org/wiki/Demographics_of_Zimbabwe; no 2022 census race table was found). The Subiya live mainly in Namibia's Zambezi region and Botswana; Zimbabwe has at most a few tens of thousands.
- **Cause**: S1 (EPR sums to 0.97; remainder to GREG "Basubia" polygon near Victoria Falls/Hwange) and EPR "White Zimbabweans 0.01" (1990s).
- **Fix**: `sources/ZWE/national_targets.csv`: Shona 0.80, Ndebele 0.12, Kalanga, Tonga, Ndau, Nambya as now, white 0.002, Subiya 0.002.
- Confidence: medium.

### 30. Mongolia: Evenks 11% (~0.38M)
- **Map** (`MNG.json`, 3.50M): Evenk 10.93% (382k), Khalkh 72.48%.
- **Reference**: 2020 census: Khalkh 83.8%, Kazakh 3.8%, Dörvöd 2.6%, Bayad 2.0%, Buryat 1.4%, Zakhchin 1.2%, Dariganga 1.1%, other 4.1% (CIA, https://www.cia.gov/the-world-factbook/about/archives/2022/countries/mongolia/summaries). Evenks/Khamnigans number in the low thousands.
- **Cause**: S1 (EPR 0.89; the 11% remainder goes to GREG "Evenks (incl. Hamnigans)", whose polygon evidently covers populous central Mongolia).
- **Fix**: `sources/MNG/national_targets.csv` from the 2020 census (Evenk/Khamnigan 0.001).
- Confidence: high.

### 31. Trinidad and Tobago: "Mixed" vanished in the 17:27 build (resolved in the 18:37 build)
- **Map**: the 17:27 build had Indo-Caribbean 46.59%, Afro-Trinidadian 44.48%, `mix.mixed_tto` 0.01%. The 18:37 build is back to 33.40 / 31.88 / 28.33, close to the census once not-stated is removed. Guyana (below 1M) should still be checked.
- **Reference**: CSO 2011 census: East Indian 35.4%, African 34.2%, Mixed 22.8%, unknown 6.2% (row TTO of `latam_selfid.csv`; https://cso.gov.tt/).
- **Fix**: none needed now; optionally `sources/TTO/national_targets.csv` from the 2011 census (Indian 0.377, African 0.365, Mixed 0.243 after dropping not-stated) to make it stable. Guyana (0.8M, below the 1M threshold) has no mixed group at all (census 2012: 19.9% mixed).
- Confidence: high.

### 32. Paraguay: Terena 3.4% (~0.24M)
- **Map** (`PRY.json`): Terena 3.38% (236k); Indigenous macro 5.41%.
- **Reference**: INE Paraguay, IV Censo Nacional Indígena 2022: 140,039 Indigenous people (≈2.3%) in 19 peoples; the Terena are a Brazilian people (Mato Grosso do Sul). https://www.unicef.org/paraguay/doce-datos-sobre-la-poblacion-indigena-de-paraguay
- **Cause**: S1 and GREG crosswalk `Guana,PRY,ind.terena,1.0` (Paraguayan Guaná merged into Terena).
- **Fix**: GREG row `Guana,PRY` → `ind.other_southern_cone` (or a Guaná leaf); `national_targets.csv` with the 2022 Indigenous census by pueblo.
- Confidence: high.

### 33. Sri Lanka: Vedda 1% (~0.23M)
- **Map** (`LKA.json`, 23.2M): Vedda 1.00% (231k); Malays and Burghers absent.
- **Reference**: Census 2012: Sinhalese 74.9%, Sri Lankan Tamil 11.2%, Moor 9.2%, Indian Tamil 4.2%, other 0.5% (Malay ≈0.2%, Burgher ≈0.2%; Vedda not separately counted, a few thousand), https://www.statistics.gov.lk/abstract2024/CHAP2/2.11.pdf. The 2024 census gives Sinhalese 74.1%.
- **Cause**: S1 (EPR 0.99; the 1% remainder to GREG "Veddas").
- **Fix**: `sources/LKA/national_targets.csv` from the 2012 (or 2024) census with Malay 0.002, Burgher 0.002, Vedda 0.0003.
- Confidence: high.

### 34. Greece and Cyprus: Greek returnees shown as Germans, Russians, Georgians (~0.3M)
- **Map** (`GRC.json`): German 1.19% (119k), Georgian 0.73%, Russian 0.63%; Cyprus Georgian 0.98%.
- **Reference**: these are birthplaces, not ethnicities: Greek-German returnees and Pontic Greeks from the former USSR (UN stock: DEU-born 124k, GEO-born 90k, RUS-born 59k in Greece). Greece publishes no ethnicity census; the 2021 census counted foreign *citizens* (https://www.statistics.gr/en/2021-census-pop-hous). Germans and Georgians citizens are a small fraction of these figures.
- **Cause**: S2.
- **Fix**: overrides `(GRC, DEU|GEO|RUS|KAZ|UKR|ARM, seu.pontic_greek / seu.greek_people …)` with the citizen share kept as origin mix, and `(CYP, GEO|RUS …)` likewise.
- Confidence: medium.

### 35. Jordan and Palestine: Gulf-born people shown as Gulf nationals (~0.3M)
- **Map**: JOR Emirati 1.26% (145k), Kurd 1.43%; PSE Saudi 0.29%, Kuwaiti 0.19%, Omani 0.13%, Bahraini 0.07%.
- **Reference**: Emiratis do not emigrate to Jordan in such numbers; these are Jordanians and Palestinians born in the Gulf (UN stock counts birthplace). Jordan's 2015 census counted non-Jordanians at 30.6%: Syrians 1,265,514, Egyptians 636,270, Palestinians (non-citizen) 634,182, Iraqis 130,911, with Yemenis and Libyans next; Emiratis are not among the main groups (https://jordantimes.com/news/local/non-jordanians-constitute-306-jordans-population-— hpc; https://jordantimes.com/news/local/population-stands-around-95-million-including-29-million-guests).
- **Cause**: S2.
- **Fix**: overrides `(JOR|PSE, ARE|SAU|KWT|QAT|OMN|BHR, mena.jordanian / mena.palestinian, 1.0)`.
- Confidence: high on direction.

### 36. Gulf states: other diaspora shares
- **Qatar**: Nepali 4.23% (130k) vs ~367k Nepali workers (11.9%) in April 2024 (Nepal government, https://ekantipur.com/news/2024/04/16/en/nepals-proposal-for-a-new-labor-agreement-during-the-visit-of-the-qatari-emir-33-57.html; UN 2024: Nepalis 11.4% of migrants). Factor 2.8 low; ≈0.24M.
- **UAE**: Emirati 15.0% (1.69M) from the 2016 emirate figures (`sources/ARE/national_targets.csv`) applied to an 11.2M grid; growing the 2016 count of 1.15M at 2-3% a year gives roughly 1.35M (~12%) for 2025 (auditor's extrapolation). ≈0.3M too many (low confidence; no federal figure).
- **Kuwait**: Egyptians now probably too many, see item 38.
- Confidence: medium/low.

### 37. Morocco: Amazigh share vs census language (up to ~5M; low confidence)
- **Map** (`MAR.json`, 38.3M): Amazigh groups 39.1% (Shilha 14.08, Amazigh unspecified 13.30, Central Atlas 7.82, Riffian 3.91).
- **Reference (language proxy)**: HCP, RGPH 2024: 24.8% use Amazigh; Tachelhit 14.2%, Tamazight 7.4%, Tarifit 3.2% (https://telquel.ma/instant-t/2024/12/30/pres-de-25-des-marocains-parlent-amazigh-selon-le-hcp_1911036/; https://www.hcp.ma/Informations-essentielles-sur-le-recensement-general-de-la-population-et-de-l-habitat-2024_a3933.html). Amazigh organisations dispute the figure, and ethnic identity is wider than language use.
- **Problem**: `mena.amazigh_unspecified` 13.3% is an EPR artefact (crosswalk `60001000 → amazigh_unspecified 0.34`). The named varieties (Shilha 14.1, Central Atlas 7.8, Riffian 3.9) already match the census language figures.
- **Fix**: move `amazigh_unspecified` in the MAR EPR crosswalk to `mena.moroccan_arab` (Arabic-speaking people of Amazigh descent) or keep 0.05 for urban Amazigh who did not report a variety; document the choice.
- Confidence: low.

### 38. Malaysia, Philippines, Kuwait, Russia, PNG: large unspecified shares (d)
- **Malaysia**: fixed in the 18:11 build ("other Bumiputera" now split by state: Kadazan-Dusun 3.03%, Sama-Bajau 2.33%, Iban 2.16%, Orang Asli 1.31% …). Not re-checked against DOSM state tables.
- **Philippines**: `aun.filipino_unspecified` 4.29% (5.0M). PSA 2020 census ethnicity tables give every group (Tagalog 26.0%, Bisaya/Binisaya 14.3%, Ilocano, Cebuano, …; only 18,590 people did not report), https://psa.gov.ph/system/files/phcd/PR%20on%20Ethnicity.pdf; use them as `sources/PHL/national_targets.csv`.
- **Kuwait**: the 1.39M "Arab, unspecified" are now split by UN DESA Arab origins (18:09 build): Egyptian 18.86% (incl. Copts; ≈940k), Yemeni 3.12%, Palestinian 1.95%, Syrian 1.26%. UN DESA 2024 itself lists 450k Egypt-born (≈9%), so Egyptians now look about twice too many (≈0.3-0.5M; low confidence, PACI nationality tables not checked). An earlier 17:44 build of this step gave Yemeni 11% and Egyptian 0.01%; that was fixed during the audit.
- **Russia**: the 11.3% "not stated" + 1.0% unclassifiable (17.8M, mirroring the 2021 census) are now resolved by unit composition (19:05 build: Russian 82.17%, Tatar 3.59%, Chechen 1.25%). Russians are 80.9% of people who stated a nationality in 2021, so this is consistent; note that non-response was higher in some republics, so the resolution keeps minority shares as stated.
- **Papua New Guinea**: `pma.papua_new_guinean` 96.33%. No ethnic data exists; acceptable.
- **Brazil**: the 43.6% "White, no origin reported" (≈93M) is now split into Portuguese 26.9%, Italian 7.9%, Spanish 3.4%, German 1.1% and European unspecified 4.2% (18:47 build, `settler_identity.csv`). Brazil's census has no ancestry question, so this split is modelled; say so in the legend.

### 39. Other (a)-(c) flags under 0.3M each
| Country | Group | Map | Reference | Cause | Fix |
|---|---|---|---|---|---|
| Tajikistan | Central Asian Arab | 2.05% (219k) | a few thousand (2010 census lists no large Arab group; MRG 2020) | S1 (GREG "Arabs of Middle Asia") | TJK targets (item 7) |
| Georgia | Pontic Greek | 2.00% (76k) | 0.2% (2014 census, https://agenda.ge/en/news/2016/1021) | S1 (GREG "Greeks, GEO") | GEO targets from 2014 census (+Abkhazia, S. Ossetia estimates) |
| Georgia | Georgian | 80.0% | 86.8% (2014 census, excludes Abkhazia and S. Ossetia) | grid includes breakaway regions | targets: 2014 census + Abkhazia 2011 census |
| Libya | Palestinian | 4.12% (306k) | tens of thousands (no census); EPR has none | UN stock PSE origin | override `(LBY, PSE)` cap or drop |
| Libya | Somali | 1.61% (119k) | transit migrants; UN stock | UN stock | check source row |
| Lebanon | Armenian | 3.94% (230k) | ~150k (community estimate; low confidence) | EPR 0.05 | LBN targets (item 22) |
| Syria | Armenian, Assyrian | 0.97% each (244k each) | pre-war ~100k Armenians; much fewer after 2011 | EPR "Christians 0.10" split | SYR targets, low confidence |
| Iraq | Assyrian | 0.11% (49k) | ~150-250k Assyrian/Chaldean Christians (estimates) | EPR 0.001 | IRQ targets; low confidence |
| Mauritius | Sino-Mauritian | 0.23% | ~3% (CIA World Factbook: Indo-Mauritian 68%, Creole 27%, Sino-Mauritian 3%, Franco-Mauritian 2%) | EPR 2021 Mauritius has no Chinese group | MUS targets |
| Croatia/Serbia | Roma | 0.47% | 0.46% / 2.0% | see item 20 | |
| South Sudan | Sudanese Arab | 2.58% (311k) | small (Abyei Misseriya, traders) | EPR/GREG | check |

---

## Diaspora and minority groups missing or too small (step 2)

At 100 people per dot (dots × 100 = people), anything over ~10,000 should be visible. Groups over 10k that are absent or far too small:

| Destination | Group | Map | Reference estimate | Source | Note |
|---|---|---|---|---|---|
| Somalia | Somali Bantu | 0 | ~15% | CIA 2021 (item 10) | (b) |
| Uzbekistan | Koreans (Koryo-saram) | 0 | ~174,000 | https://en.wikipedia.org/wiki/Koryo-saram | "other" 300k in the 2026 census; Tatars also only 36k |
| Kyrgyzstan | Dungans (Hui) | 0 | 1.0% (~70k), 2022 census | item 7 | `eas.hui` exists |
| Côte d'Ivoire | Lebanese | 0 | 80,000-100,000 | https://en.wikipedia.org/wiki/Lebanese_people_in_Ivory_Coast | also Senegal, Sierra Leone, Ghana, Nigeria: tens of thousands each (no census) |
| Brazil, Argentina, Mexico, Colombia | Lebanese and Syrian descendants | 0 | millions of descendants in Brazil (community estimates, unreliable) | no census | Not resolvable from censuses; mention in methodology |
| Chile, Honduras, El Salvador | Palestinian descendants | ~0 | Chile 300-500k (community estimates) | no census | as above |
| Argentina | Afro-Argentines | 0.12% | 0.66% (2022 census) | item 24 | (a) factor 5 |
| Argentina, Brazil | Armenians | ~0 | Argentina ~70-130k (estimates) | no census | |
| France | Armenians | 4k | 400-600k (community estimates) | no census | French census has no ethnicity; low priority |
| South Africa | Chinese South Africans | 0 | ~300k incl. recent migrants (estimates; census lumps "Indian/Asian") | https://en.wikipedia.org/wiki/Chinese_South_Africans | needs override of the Asian category |
| Uganda, Tanzania, Mozambique | Indians | 0 / 8k / 0 | Uganda ~30-50k, Tanzania ~50k, Mozambique ~20k | https://en.wikipedia.org/wiki/Indians_in_Uganda | UN stock missing or tiny |
| Madagascar | Karana (Indo-Malagasy) | 2k | ~17-20k | https://en.wikipedia.org/wiki/Indians_in_Madagascar | |
| Angola | Mestiço/Portuguese | 0 | 3% | item 18 | |
| Israel | Filipino caregivers | 0 | ~30k | PIBA (Israel Population and Immigration Authority) | low priority |
| Hong Kong | Filipinos | 1.40% | 2.7% (2021 census; Indonesians 1.9%) | https://www.info.gov.hk/gia/general/202202/28/P2022022800462.htm | (a) factor 1.9; HK also has Zhuang, Uyghur, Hui, Yi from China's national mix (≈1.6%) that should be Han |
| Japan | Ryukyuan | 0 | Okinawa 1.47M (no ethnic census) | | `eas.ryukyuan` exists; owner decision |
| Turkey | Roma | 0.63% | 0.5-2.75M (Council of Europe range) | low confidence | |
| Egypt | Sudanese | 0.21% | ≥0.84M registered | item 25 | |

Groups that are present and plausible: Chinese in Malaysia (21.6%), Thailand (11.7%), Indonesia (2.0%), Philippines (1.5%), Vietnam (0.7%), Myanmar (3.1%); Indians in Singapore (9.0%), South Africa (2.5%), Mauritius, Trinidad, Guyana, Suriname; Turks in the Netherlands (2.1%), Austria (1.6%), Bulgaria (8.6%); Koreans in Kazakhstan (0.63%, census 0.6%); Filipinos in the Gulf, Canada and the US; Afro-descendants in Brazil, Colombia, Cuba, Dominican Republic, Peru.

---

## Misnamed or misfiled groups (e)

1. **`seu.spanish` for Latin American whites** (≈77M people; item 2).
2. **`afd.afro_brazilian` for Black Africans in Ireland** and **`afd.afro_caribbean` for Black Africans in Britain** (item 17).
3. **Rohingya as `tbu.bamar`** in Bangladesh (item 15).
4. **Birth-country nationalities as ethnicities**: Emirati in Jordan, Kuwaiti/Saudi/Omani in Palestine, German/Russian/Georgian in Greece and Cyprus, Azerbaijani in Armenia, Armenian in Azerbaijan (items 26, 34, 35). In Israel the same mechanism still leaves about 32k people (born in Morocco, Iraq, Tunisia: almost all Jews) as `mena.moroccan_arab` 0.18%, `mena.iraqi_arab` 0.10%, `mena.tunisian_arab` 0.09% (18:07 build); fix with overrides `(ISR, MAR|IRQ|TUN|YEM|IRN|ETH …, Jewish subgroup, 1.0)`.
5. **India's mix for diasporas**: Bhil, Gond, Santal, Bhojpuri, Rajasthani leaves in Malaysia, the Gulf and Britain (item 5).
6. **USA**: the India mix gives about 239k "Bhojpuri", 121k "Rajasthani" and 80k "Bhil" in the United States (19:10, `USA.json`), groups barely present in US language data (item 5).
7. **Macro grouping**: `iac` (Pashtun, Baloch, Tajik, Kurd) belongs to the "Middle Eastern and North African" macro, so Pakistan shows 22.4% MENA, Afghanistan 74%, Tajikistan 84%. That follows D-033 (macro of the L1 `iac`) but reads oddly in the legend; consider renaming the macro "Middle East, North Africa, Iran and Caucasus" or moving `iac` to its own macro.
8. **`aun.palembang` and `aun.lampung`** in Indonesia (item 1) are effectively labels for Javanese transmigrant areas.

---

## Countries checked with no major problem

Within 5 points and a factor of 2 of the reference for every group over 1%: China (2020 census), India (2011 mother tongue), Pakistan (2023 mother tongue), Nigeria (CIA 2018), Brazil (2022 cor ou raça; Jewish 90k now present), Russia (2021; "not stated" now resolved), Ethiopia (2007; Amhara −3.4 points, Oromo +3.8, both inside the threshold, see `docs/STATUS.md`), Japan, South Korea, Philippines (apart from item 38), Vietnam (2019), Kenya (2019), Ghana (2021), Côte d'Ivoire, Cameroon, Uganda, Malawi, Zambia, Mozambique, Senegal, Guinea, Niger, Mali, Burkina Faso, Benin, Togo, Chad, Liberia, Sierra Leone, Gambia, DR Congo, Congo, Gabon, Rwanda, Burundi, Namibia, Botswana, Lesotho, Eswatini, Djibouti, Eritrea, Afghanistan, Nepal (2021), Myanmar, Thailand, Laos (2015), Cambodia, Singapore (2020), Kazakhstan (2021), Turkmenistan, Iraq (CIA; Assyrian low-confidence), Syria, Saudi Arabia (2022), Oman, Bahrain, Algeria, Tunisia, Libya (apart from item 39), Yemen, Ukraine (2001 census, now 25 years old), Poland (2021), Czechia, Slovakia, Hungary, Romania (2021), Bulgaria (2021), Moldova (2024), Bosnia (2013), North Macedonia (2021), Kosovo, Lithuania, Latvia, Estonia, Cuba (2012), Dominican Republic (2022), Haiti, Colombia (2018 census; Afro 8.6% vs 6.7% census, which DANE says undercounts; white now 28% "Spanish", see item 2: CIA gives only "Mestizo and White 87.6%"), Chile, Uruguay, Puerto Rico, Jamaica, Canada, Australia, New Zealand, South Africa (white 9.1% vs 7.3% in the 2022 census: +1.8 points, a factor of 1.25, just inside the thresholds), Netherlands, Belgium, Switzerland, Austria, Nordic countries, Portugal, Italy and Spain (nationality basis, see S6).

---

## Snapshot status

- Read at 19:10 on 1 December 2026, after `data/chain2.log` "chain exit 0". All 160 countries over 1M have stats files written after the 17:44 restart: China 19:02, Russia 19:05, USA 18:58, Brazil and France 18:47, India 18:52, the 48 retried countries 18:30-18:38, the rest 17:45-18:21.
- Values that changed during the audit are noted in the items (Sudan, Guinea-Bissau, Trinidad and Tobago, Kuwait, Malaysia, Venezuela, El Salvador, Argentina, Israel, USA, Brazil, Russia).

