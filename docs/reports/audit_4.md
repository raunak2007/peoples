# Audit 4: new issues after audit 3, small countries, and diaspora overrides

Date: 1 December 2026. Auditor: Claude. The only file changed was `taxonomy/diaspora_overrides.csv`, where 303 cited rows were added (section A). No code, taxonomy, source or overlay file was edited and no build was run. Every map number below was read from `data/stats/<ISO3>.json` at 19:50–20:05. USA and France were rebuilt at 19:53 and 19:45, and the USA numbers quoted are from that rebuild.

**Scope.** (1) Countries with 100k–1M people, which audit 3 did not cover. (2) Countries over 1M that audit 3 listed as "checked with no major problem". (3) Scans across all 241 stats files: (i) groups over 0.5–1% that are not explained by the country's own sources or by UN DESA 2024 migrant stock; (ii) diasporas over 10k that are missing; (iii) confusing leaf names. Items already in audit 3 are not repeated. Where an item extends an audit 3 item, it says so.

**Method.** I used the same thresholds, confidence levels and "people affected" definition as audit 3: the number of people the map puts in the wrong group, at the map's own national total. Two scans were scripted (`P.pkl` scratch files, not committed):
- for every country, every leaf over 0.3% whose main country is elsewhere, compared with the number that UN DESA 2024 stock × `origin_mix` would put there;
- for every origin, its mix's artefacts and the places those artefacts end up through `origin_mix`.

**Work in progress elsewhere.** While this audit ran, another agent was adding `sources/<ISO3>/national_targets.csv` for about 33 countries (HRV, SRB, UZB, TJK, KGZ, BLR, MNE, TUR, IRN, LBN, …). These files are untracked and not yet built. They will fix several audit 3 items. Their effect on the new overrides is noted in section A.

---

## Summary table (new issues, ranked by people affected)

| # | Country | Group(s) | Map | Reference | People affected | Main cause | Conf. |
|---|---|---|---|---|---|---|---|
| 1 | United States | "Black, origin not stated (Americas)" not resolved | 15.14M (4.37%) under a vague leaf; African American 7.17% | Black alone 41.1M (12.4%), 2020 census | ~15M shown as unresolved | `afd.unspecified` is a leaf, not a vague answer, so resolve never touches it | high (fact), medium (fix) |
| 2 | Belgium, Switzerland | Natives not split by language community | BEL "Belgian, unspecified" 81.9% (9.63M); CHE "Swiss, unspecified" 69.7% (6.20M); Flemish, Walloon, Swiss German, Romand ≈ 0 | Flemish Region 6.8M, Wallonia 3.7M; CH main language German 62%, French 23%, Italian 8% | ~15.8M | adapters keep nationality; the regional leaves exist but are unused | high (fact), medium (proxy) |
| 3 | Colombia, Brazil, Mexico; Poland, Germany, Czechia, UK and 10 more | Venezuelans and Ukrainians who arrived after the census | COL Venezuelans 0; POL Ukrainians 82k | COL 2.9M, BRA 0.57M Venezuelan-born; POL 1.10M, DEU 1.42M, CZE 0.52M Ukrainian-born (UN DESA 2024) | ~7.1M | census adapters never add post-census migrants | high |
| 4 | Spain (also Italy, France) | Catalan, Basque, Galician (and Sardinian, Friulian, Corsican) | all 0; "Spanish" 88.9% | Catalonia 8.0M, Basque Country + Navarre 2.9M, Galicia 2.7M people; identity and language minorities of 2–5M | 2–8M (definition) | no adapter assigns these leaves | low (owner decision) |
| 5 | Cuba, Dominican Republic, Puerto Rico, Uruguay | Census whites shown as "Spanish" or split by a 1908 immigrant census | CUB "Spanish" 64.1% (7.0M); DOM 18.5% (2.1M); PRI 16.5%; URY Italian 48.2% + Spanish 42.3% | census "blanco" with no origin question | ~9.7M (+3.1M URY split) | D-039 settler rule turns `edn.blanco_*` into `latam_white_origin.csv` mixes | medium (extends audit 3 item 2) |
| 6 | Myanmar, Kenya, Singapore | Indians still given India's national mix | MMR "Hindi" 0.6%, Bengali 0.6% … from 1.09M resolved; KEN Hindi 30% of Indians | Burmese Indians mostly Tamil, Telugu, Bengali/Chittagonian; Kenyan Asians mostly Gujarati and Punjabi | ~1.0M | S4 rows not added: no cited split | medium |
| 7 | GCC (SAU, ARE, KWT, OMN, QAT, BHR) | Pakistanis given Pakistan's national mix | Sindhi 14.6%, Saraiki 12% of Pakistani migrants | emigration is mostly from Punjab and Khyber Pakhtunkhwa (BEOE) | ~0.5M | same mechanism as S4 | low-medium |
| 8 | Saudi Arabia, Egypt, South Sudan, Peru, Ecuador, Chile, Malaysia, Germany … | S1 artefacts exported through origin mixes | "Other Central Sudanic" 236k in SAU; Afro-Venezuelan 195k in PER; Lampung/Palembang 126k in MYS; "Arab (Turkey)" 63k in DEU | these groups are tiny or absent abroad | ~1.0M | `origin_mix` copies each origin's own errors | high |
| 9 | Luxembourg | Walloon instead of Luxembourger | Walloon 23.3% (157k), Luxembourger 26.5% | Luxembourgers ≈53% (STATEC 1 Jan 2025: 320,726 foreigners of 681,973) | ~0.16M | GREG "Walloons" polygon crosses the border, plus S1 | high |
| 10 | Western Sahara | Moroccan settlers absent; Sahrawis labelled "Bidhan" | Bidhan 99.1% (591k) | Moroccan-born settlers and soldiers are a large share, perhaps the majority (no census by origin) | ~0.15–0.3M | GREG only; no Moroccan row | low |
| 11 | São Tomé and Príncipe | "Fang" 99.3% | 236k | Forro, Angolar and Cape Verdean creoles; Fang ≈ 0 (CIA) | ~0.24M | GREG polygon "Fang" with no STP crosswalk row → `_any_country` fallback | high |
| 12 | Jordan (S7) | "Emirati" 1.26% | 145k | Emiratis are not a community in Jordan | 0.15M | `_any_country` picks the first-listed mapping of GREG "Arabs of Saudi Arabia" | high |
| 13 | Bhutan | Arunachal Pradesh peoples | Nyishi 6.7, Adi 5.4, Galo 2.2, Tagin 1.5, Mishmi 1.3, Apatani 1.1 (144k, 18.2%) | Ngalop 50%, ethnic Nepali 35%, other 15% (CIA archive) | ~0.14M | S1 (EPR coverage 0.81) to GREG polygons over the border | high |
| 14 | Seychelles | "French" 90.4% | 119k | predominantly Seychellois Creole (CIA); `mix.seychellois` exists | ~0.12M | GREG polygon "French" → `_any_country` → `nwe.french_people` | high |
| 15 | Kiribati (also Palau, Tuvalu, Sint Maarten, Tokelau, Wallis and Futuna) | Titular people absent | KIR I-Kiribati 0%: Nauruan 32%, Pohnpeian 31%, iTaukei 9%; PLW Palauan 0% | I-Kiribati 95.8% (CIA 2020); Palauan 73% (2015) | ~0.14M | no homeland or target covers the grid, so `add_migrants` fills 100% from the migrant mix | high |
| 16 | Brunei | Kayan; Malay too few | Kayan 14.1% (66k), Malay 43.0% | Malay 67.4%, Chinese 9.6%, other 23% (CIA 2021 est.) | ~0.11M | S1 (EPR coverage 0.86) to GREG "Kayans" | high |
| 17 | Suriname | Mixed missing, Creole too many | Mixed 2.3%, Creole 27.7% | Mixed 13.4%, Creole 15.7% (2012 census) | ~0.07M | EPR shares | high |
| 18 | Guam | Filipinos too few, whites too many; Chuukese 0 | Filipino ~15%, European ancestries 21.6%, Pohnpeian 4.8%, Chuukese 0 | Filipino 26.3%, White 7.1%, other Pacific Islander 11.3% (CIA 2010) | ~0.04M | US settler mixes and FSM's wrong mix (item 19) | medium |
| 19 | Micronesia (FSM) | Chuukese 0, Pohnpeian 65% | 49.6k Pohnpeian | Chuukese 48.8%, Pohnpeian 24.2% (2010 census) | ~0.03M, also exported to GUM, KIR, NRU, TUV | GREG/EPR mapping | high |
| 20 | Malta | British ancestries from returnee birthplaces | English+Scottish+Irish 11.2% (61k) | 54.7k UK-born, 22.8k Australia-born, 9.2k Canada-born, mostly Maltese returnees and their children | ~0.04M | S2 | medium |
| 21 | Montenegro | Croats, Ukrainians | Croat 4.0% (25k), Ukrainian 2.9% | Croats 0.97% (2011 census) | ~0.02M | S2 (HRV/BIH-born) | medium |
| 22 | Belize | East Indians missing; Mennonites low | East Indian 0; German 1.7% | East Indian 3.9%, Mennonite 3.6% (2010 census) | ~0.02M | not in EPR/GREG | high |

Items not ranked by people (implementation): **S7** (crosswalk fallback), **S9** (override no-ops). See "Systemic causes".

---

## Systemic causes (new)

**S7. `_any_country` crosswalk fallback picks an arbitrary country.** `pipeline/model_tier4.py::_any_country` maps a GREG name that has no row for the polygon's country to "its most common mapping". When all mappings occur once, `Counter.most_common(1)` returns the first one read. So GREG "Arabs of Saudi Arabia" in Jordan becomes `mena.emirati` (the ARE row is first in `xwalk_greg_europe_mena.csv`), "Fang" in São Tomé becomes `bnt.fang`, and "French" in the Seychelles becomes `nwe.french_people`. Fix: (i) log every fallback use in the stats `meta` (name, iso3, people) so it can be reviewed; (ii) when the mappings disagree, use a neutral leaf for the polygon's country (`*_unspecified`, or the country's own national leaf) instead of the first one; (iii) add explicit rows: `Fang,STP,mix.forro,…`, `French,SYC,mix.seychellois,1`, `Arabs of Saudi Arabia,JOR,mena.jordanian,1`. Also fix the invalid iso3 value `NC(fips)` in `xwalk_greg_europe_mena.csv` line 92.

**S8. Census-snapshot adapters never add people who arrived after the census.** Census adapters (POL 2021, CZE 2021, COL 2018, BRA 2022, MEX 2020, GBR 2021, IRL 2022, DEU May 2022, ITA/ESP nationality registers …) only use UN stock to resolve "foreign, not stated". So the two largest refugee movements of the 2020s are mostly missing: ~3.6M Venezuelans (Colombia 2.9M, Brazil 0.57M, Mexico 0.11M) and ~3.5M Ukrainian-born people (Poland, Germany, Czechia, the UK, Ireland, Slovakia, Italy, Spain, Romania, France, Austria, Belgium, Bulgaria, Switzerland). Fix: an overlay like the Jewish one, `taxonomy/overlays/recent_arrivals.csv` (iso3, origin, count, year, source). Raise origin groups to the cited count (R4V for Venezuelans, UNHCR temporary-protection registrations for Ukrainians), placed in proportion to the census's existing foreign-born or same-origin cells. Take the people from the unit majority (unit totals unchanged), and use `origin_mix` with these overrides for the ethnic split.

**S9. Some override rows are no-ops (implementation note).** `diaspora_overrides.csv` changes a country only where `origin_mix(…, destination=…)` is called:
- tier-4 countries without `national_targets.csv`, or with an `unk.foreign_unspecified` target;
- "foreign, not stated" and "Indian/Pakistani…" answers in census countries;
- the SAU/JPN/TWN origin crosswalk rows.

Three consequences:
- (a) `sources/OMN/national_targets.csv` stores `origin_mix` output for India, Pakistan and others as frozen shares (sas.hindi 0.044, sas.bengali 0.159 …). The new (OMN, IND) rows only reach Oman's 2.5% foreign row until that file is regenerated.
- (b) The Germany build uses the migrant mix only for foreign nationals of unlisted countries. Rows that describe birthplace stock, like the Spätaussiedler rows, are semantically right but slightly wrong for that use. They are meant for the planned migration-background overlay (`second_generation.csv`).
- (c) The new untracked `national_targets.csv` for HRV, SRB, UZB, TJK, KGZ, BLR and TUR have no foreign row, so `add_migrants` skips migrants there. The new rows for those destinations are then documentation only. That is fine, because the census shares already include the migrants.

---

## Full ranked list

### 1. United States: 15.1M Black Americans left as "Black, origin not stated" (d/e)
- **Map** (`USA.json`, 19:53 build, 346.4M): `afd.african_american` 24.83M (7.17%), `afd.unspecified` "Black, origin not stated (Americas)" 15.14M (4.37%). Black total incl. Caribbean/African leaves ≈ 12%.
- **Reference**: 2020 Census, Black or African American alone 41.1M (12.4%), https://www.census.gov/library/stories/2021/08/improved-race-ethnicity-measures-reveal-united-states-population-much-more-multiracial.html; Pew (2022): about 10% of Black Americans are immigrants, mostly Caribbean and African, https://www.pewresearch.org/race-and-ethnicity/fact-sheet/facts-about-the-us-black-population/.
- **Cause**: `sources/USA/crosswalk.csv` lines 196–197 send "Other Black or African American, (not) specified" (checkbox without a write-in) to `afd.unspecified`. That leaf is not in `NON_ANSWERS` or `settler_identity.csv`, so the resolve step keeps it. The legend then shows a vague category as the 7th-largest US group.
- **Fix**: a `settler_identity.csv` rule `afd.unspecified` (USA only) → `afd.african_american` ≈ 0.9 + the unit's Caribbean/African leaves ≈ 0.1 (Pew immigrant share), or resolve it like `unk.black_unspecified`. Keep `afd.unspecified` for Afro-Latino answers (crosswalk line 30).
- Confidence: high on the fact, medium on the split.

### 2. Belgium and Switzerland: natives not split by language community (d)
- **Map**: BEL `nwe.belgian` "Belgian, unspecified" 81.9% (9.63M), `nwe.flemish` 0.01%, `nwe.walloon` 0.01%. CHE `nwe.swiss` 69.7% (6.20M), `nwe.swiss_german`, `nwe.romand`, `seu.swiss_italian` ≈ 0. Meanwhile `nwe.walloon` is 23% of Luxembourg (item 9).
- **Reference**: Statbel, population by region 1 Jan 2025: Flemish Region ≈ 6.8M, Walloon Region ≈ 3.7M (incl. German-speaking Community ≈ 79k), Brussels ≈ 1.25M, https://statbel.fgov.be/en/themes/population/structure-population. FSO Switzerland, main languages (structural survey 2022): German 61.9%, French 22.8%, Italian 8.0%, Romansh 0.5%, https://www.bfs.admin.ch/bfs/en/home/statistics/population/languages-religions/languages.html.
- **Cause**: both adapters work by nationality (S6 basis). Natives get the national leaf, although language-region leaves exist and GREG already has "French Swiss,* → nwe.romand".
- **Fix**: in `sources/BEL/adapter.py` and `sources/CHE/adapter.py`, split the national leaf by commune: BEL Flemish/Walloon by region (Brussels 10% Flemish / 90% French-speaking, or leave Brussels "Belgian"); CHE by the FSO commune main-language shares (structural survey pooled 2018–2022). Record it in DECISIONS.md as a language proxy.
- Confidence: high on the facts, medium on using language as ethnicity.

### 3. Venezuelans and Ukrainians who arrived after the census are missing (S8, ~7.1M)
- **Map vs UN DESA 2024 stock**:

| Country | Born in Venezuela or Ukraine (UN DESA 2024) | On the map | Missing |
|---|---|---|---|
| Colombia | 2,904,873 VEN | 0 Venezuelan leaves | 2.9M |
| Brazil | 571,919 VEN | 0 | 0.57M |
| Mexico | 111,191 VEN | 0 | 0.11M |
| Poland | 1,102,774 UKR | 81,833 Ukrainians | 1.02M |
| Germany | 1,416,521 UKR | 542,025 | 0.87M |
| Czechia | 515,214 UKR | 132,168 | 0.38M |
| United Kingdom | 274,187 UKR | 17,339 | 0.26M |
| Italy | 396,128 UKR | 236,910 | 0.16M |
| Romania | 182,364 UKR | 50,851 | 0.13M |
| Ireland | 125,016 UKR | 5,766 | 0.12M |
| Spain | 217,765 UKR | 96,418 | 0.12M |
| Slovakia | 122,257 UKR | 10,143 | 0.11M |
| France, Austria, Belgium, Bulgaria, Switzerland | ~0.43M UKR | ~0.05M | 0.38M |

- **Reference**: R4V Inter-Agency Coordination Platform, Venezuelan refugees and migrants by country (Colombia ≈ 2.8M, Brazil ≈ 0.6M), https://www.r4v.info/en/refugeeandmigrants. UNHCR Ukraine situation, temporary-protection registrations by country (Poland ≈ 1.0M, Germany ≈ 1.2M, Czechia ≈ 0.37M), https://data.unhcr.org/en/situations/ukraine. About 18% of Ukraine-born people take `eeu.russian` from UKR's mix, which is defensible.
- **Cause**: S8. Peru, Ecuador, Chile, Panama and the Dominican Republic are tier-4 or census builds that add UN stock, so they have Venezuelans. Colombia and Brazil do not.
- **Fix**: S8 overlay. Colombia first: 2.9M people is 5.5% of the country, concentrated in Bogotá, Norte de Santander, La Guajira and Atlántico.
- Confidence: high.

### 4. Spain, Italy, France: regional peoples present in the taxonomy but never used (b; owner decision)
- **Map**: ESP `seu.catalan`, `seu.galician`, `seu.basque_people` = 0; "Spanish" 88.9% (42.6M). ITA `seu.sardinian`, `seu.friulian`, `seu.ladin` = 0. FRA has no Breton/Corsican/Alsatian assignment (`seu.corsican` exists).
- **Reference** (language proxies; Spain asks no ethnicity): Generalitat de Catalunya, Enquesta d'usos lingüístics de la població 2018 (Catalan as identification language ≈ 36% of adults in Catalonia, https://llengua.gencat.cat/ca/serveis/dades_i_estudis/poblacio/EULP/); Basque Government, VII Encuesta Sociolingüística 2021 (≈ 36% of the Basque Autonomous Community are Basque speakers, https://www.euskadi.eus/inkesta-soziolinguistikoa/); IGE Galicia, Enquisa estrutural a fogares 2018 (Galician used always or mostly by about half of the population, https://www.ige.gal). Regional populations: Catalonia 8.0M, Basque Country 2.2M + Navarre 0.7M, Galicia 2.7M (INE 2025).
- **Cause**: the ESP/ITA/FRA adapters are nationality-based (S6). The leaves were created but no rule assigns them.
- **Fix**: owner decision (D-0xx). Either (a) record that Spanish, Italian and French citizens are mapped as one nation and drop the unused leaves from the legend, or (b) assign by language survey shares per province (Catalan ≈ 0.36 of Catalan natives, etc.), flagged as a language proxy.
- Confidence: low (definition), high (the leaves are unused).

### 5. Caribbean and Uruguayan census whites: extension of audit 3 item 2 (~9.7M + 3.1M)
- **Map**: CUB `seu.spanish` 64.1% (7.02M) = census "blanco" 64.1%; DOM 18.5% (2.12M); PRI 16.5% (0.54M); URY Italian 48.2% (1.63M) + Spanish 42.3% (1.43M).
- **Reference**: ONEI Cuba Census 2012 colour 64.1% white; ONE Dominican Republic Census 2022 18.7% white; INE Uruguay 2011 "ascendencia principal blanca" 90.7% (rows CUB, DOM, URY of `latam_selfid.csv`). None of them asks about European origin. The Uruguay split comes from the 1908 census of foreign-born people (`latam_white_origin.csv`, marked APPROXIMATE).
- **Cause**: D-039 added `edn.blanco_cub/dom/ury` to `settler_identity.csv` (method `latam`), which sends them to `latam_white_origin.csv` (Spanish 1.0). Audit 3 item 2 said these countries used `edn.blanco_*`. That was true before the 18:47 rebuild and no longer is.
- **Fix**: the same as audit 3 item 2 (i). Keep `edn.blanco_<iso>` where there is no ancestry question, or label the leaf "White (Cuba), Spanish colonial descent". Do not present a 1908 immigrant-stock ratio as Uruguay's current ancestry.
- Confidence: medium.

### 6. Indians in Myanmar, Kenya and Singapore still take India's national mix (S4 remainder, ~1.0M)
- **Map**: MMR resolves 1.09M `origin:sas.indian_unspecified`, which gives Hindi 0.6%, Marathi, Bhojpuri, Bhil … (MMR Rohingya 0.6% is separate). KEN resolves 57k Indians: Hindi 30.2%, Bengali 8.1%, Gujarati 4.1%. SGP resolves 153k Indian answers with the India mix. These include the census "Other Indians" (105,925 residents), who by definition are *not* Tamil, Malayalee, Hindi or Sikh, yet get Tamil again.
- **Reference**: Minority Rights Group, Myanmar/Burma (Indians and Muslims of Indian origin: Tamil, Telugu, Bengali/Chittagonian and Hindustani communities), https://minorityrights.org/country/myanmarburma/; Kenya Census 2019 Vol. IV Table 2.31 lists "Asians" 42,972 (see the KEN note in `taxonomy/overlays/european_minorities.csv`; local `data/raw/ken/vol4_table2.31_pages422-424.pdf`), and Kenyan Asians are mostly Gujarati, then Punjabi (https://en.wikipedia.org/wiki/Indians_in_Kenya); SingStat Census 2020 Indian dialect groups (Tamil 198,449, Malayalee 26,693, Hindi 18,618, Sikh 12,589, Other 105,925; local `data/raw/sgp/cop2020_indian_detailed.csv`).
- **Fix**: SGP: map "Other Indians" to IND's mix *without* Tamil, Malayali, Hindi and Punjabi, as a crosswalk change rather than an override, because the census already removed those groups. KEN: an override `(KEN, IND)` Gujarati ≈ 0.7, Punjabi ≈ 0.15, other ≈ 0.15 needs a cited table first (none found). MMR: no cited split found; at least drop Adivasi leaves.
- Confidence: medium on direction.

### 7. Gulf Pakistanis take Pakistan's national language mix (~0.5M)
- **Map**: about 3.9M Pakistan-born in the GCC (UN DESA 2024: SAU 1.94M, ARE 0.93M, KWT 0.36M, OMN 0.28M, QAT 0.25M) take PAK's 2023 mother-tongue mix: Punjabi 37%, Pashtun 18%, Sindhi 14.6%, Saraiki 12%, Urdu 8.9%. SAU shows Sindhi 0.8% (275k).
- **Reference**: Bureau of Emigration & Overseas Employment, province-wise registrations for overseas employment, https://beoe.gov.pk/reports-and-statistics. Punjab and Khyber Pakhtunkhwa supply most workers; Sindh far less than its population share. The exact shares were not extracted in this audit.
- **Fix**: `(SAU|ARE|KWT|OMN|QAT|BHR, PAK)` override rows from the BEOE province table, with each province's 2023 census mother-tongue mix, the same method as the Gulf India rows in section A.
- Confidence: low-medium.

### 8. S1 artefacts exported through origin mixes (~1.0M)
- **Map** (leaf outside its source country, from migrants):
  - "Other Central Sudanic peoples" 356k (SAU 236k, SSD 40k, EGY 33k, KWT 13k);
  - Afro-Venezuelan 417k (PER 195k, ECU 60k, CHL 54k; VEN's EPR Afro share is 12% against 3.6% in the census, audit 3 item 12);
  - Lampung + Palembang 224k (MYS 126k, ARE, TWN, JPN);
  - "Arab (Turkey)" 187k (DEU 63k, GBR 30k, NLD 22k);
  - Bhil + Gond 685k outside India (USA 143k, ARE 111k, MYS 62k …; partly fixed by section A).
- **Cause**: `origin_mix` reads the origin's built stats, so each S1/S3 error in an origin is copied to every destination.
- **Fix**: fixing the origins (audit 3 items 1, 3, 6, 12 and the new `national_targets.csv`) fixes these automatically after a rebuild. Order the chain so origins are rebuilt before destinations (SDN, VEN, IDN, TUR before SAU, PER, MYS, DEU). Also consider dropping `dsa.*` Adivasi leaves from IND's export mix.
- Confidence: high.

### 9. Luxembourg: Luxembourgers shown as Walloons (~0.16M)
- **Map** (`LUX.json`, 676.7k): Luxembourger 26.5%, Walloon 23.3%, Portuguese 12.0%, French 7.0%.
- **Reference**: STATEC, population on 1 Jan 2025: 681,973, of whom 320,726 (47.0%) are foreign nationals, so ≈53% are Luxembourgers (https://statistiques.public.lu/en/actualites/2025/stn16-population-2025.html); Census 2021: Portuguese 14.5%, French 7.6%, Italian 3.7%, Belgian 3.1% of the population.
- **Cause**: GREG "Walloons" polygon overlaps western Luxembourg, plus S1 (target coverage 0.77; no EPR group for Luxembourg).
- **Fix**: `sources/LUX/national_targets.csv` from STATEC nationality (Luxembourger 0.53, Portuguese 0.145, French 0.076, Italian 0.037, Belgian 0.031, German 0.018, other EU/non-EU by UN stock); or a GREG row `Walloons,LUX,nwe.luxembourger,1`.
- Confidence: high.

### 10. Western Sahara: no Moroccans, and Sahrawis labelled "Bidhan" (~0.15–0.3M)
- **Map** (`ESH.json`, 596k): `mena.bidhan` 99.1%. `mena.sahrawi` exists (1.6% of Morocco) but is unused here.
- **Reference**: HCP Morocco RGPH 2024 regional totals for Laâyoune-Sakia El Hamra and Dakhla-Oued Ed-Dahab (https://www.hcp.ma); no ethnic count exists. Most sources estimate that Moroccan settlers and security forces make up a large share of residents, perhaps the majority (e.g. https://en.wikipedia.org/wiki/Demographics_of_Western_Sahara). Low confidence.
- **Fix**: GREG row for ESH → `mena.sahrawi`. Add a flagged `sources/ESH/national_targets.csv` with Sahrawi ≈ 0.5 and Moroccan Arab ≈ 0.45, the rest by UN stock, with a CONTESTED note for the owner.
- Confidence: low.

### 11. São Tomé and Príncipe: "Fang" 99% (~0.24M)
- **Map**: `bnt.fang` 99.3% (236k).
- **Reference**: CIA World Factbook: "Mestico, Angolares, Forros, Servicais (contract laborers from Angola, Mozambique, Cabo Verde), Tongas, Europeans, Asians", https://www.cia.gov/the-world-factbook/countries/sao-tome-and-principe/. There is no Fang community on the islands.
- **Cause**: S7. The only GREG name on the islands is "Fang", which has rows for CMR, GAB and GNQ only, so the fallback picks `bnt.fang`.
- **Fix**: `Fang,STP,mix.forro,0.75` + `mix.cape_verdean 0.15` + Angolar 0.10 (no Angolar leaf; use `mix.forro` or create one). Better: `sources/STP/national_targets.csv` (no ethnic census; flag it as an estimate).
- Confidence: high on the error, low on the split.

### 12. Jordan: "Emirati" 1.26% (0.15M; S7)
- **Map** (`JOR.json`): `mena.emirati` 145,296. UN DESA 2024 lists no UAE-born people in Jordan.
- **Cause**: GREG polygon "Arabs of Saudi Arabia" reaches into eastern Jordan. With no JOR row, `_any_country` returns the first of four single mappings (ARE → `mena.emirati`).
- **Fix**: `Arabs of Saudi Arabia,JOR,mena.jordanian,1,medium,Bedouin of eastern Jordan` in `xwalk_greg_europe_mena.csv`; then S7 generally.
- Confidence: high.

### 13. Bhutan: 18% Arunachal peoples (~0.14M)
- **Map** (`BTN.json`, 794k): Sharchop 37.4, Nepali 18.8, Ngalop 18.7, Nyishi 6.7, Adi 5.4, Galo 2.2, Tagin 1.5, Mishmi 1.3, Apatani 1.1 (these six total 144k).
- **Reference**: CIA World Factbook (2021–2023 archives): Ngalop (Bhote) 50%, ethnic Nepali 35% (predominantly Lhotshampa), indigenous or migrant tribes 15%, https://www.cia.gov/the-world-factbook/about/archives/2023/countries/bhutan/summaries. The six groups above live in India (Arunachal Pradesh), not Bhutan.
- **Cause**: S1. EPR covers 81.3%; the remainder goes to GREG polygons that overlap the Bhutan–Arunachal border.
- **Fix**: `sources/BTN/national_targets.csv`: Ngalop 0.30, Sharchop 0.25, Lhotshampa (`sas.nepali`) 0.30, Kheng/Bumthang and other indigenous 0.10, migrants by UN stock (India-born 48.8k).
- Confidence: high.

### 14. Seychelles: "French" 90% (~0.12M)
- **Map**: `nwe.french_people` 90.4% (119k).
- **Reference**: CIA World Factbook, Seychelles: "predominantly Creole (mixture of Asians, Africans, and Europeans)", https://www.cia.gov/the-world-factbook/countries/seychelles/. `mix.seychellois` exists.
- **Cause**: S7 (GREG polygon "French" → fallback `nwe.french_people`).
- **Fix**: `French,SYC,mix.seychellois,1,medium` in `xwalk_greg_europe_mena.csv`.
- Confidence: high.

### 15. Kiribati and other islands: the titular people are absent (~0.14M)
- **Map**: KIR (127k) has Nauruan 32.4%, Pohnpeian 31.0%, iTaukei 9.2%, Indo-Fijian 6.8%, I-Kiribati 0% (meta: `unlabelled_pop` = 127,066, `filled_pop` 0). Palau (17.5k) has Palauan 0% and Tagalog 18%. Tuvalu (9.6k) has Pohnpeian 29.9%, iTaukei 18.2%, Tuvaluan 0. Sint Maarten (43.7k), Tokelau and Wallis and Futuna show only migrant groups or "French" 87%.
- **Reference**: CIA World Factbook: Kiribati I-Kiribati 95.8% (2020); Palau Palauan 73% (2015); Tuvalu Tuvaluan 97%; Wallis and Futuna Polynesian 97%.
- **Cause**: no GREG polygon or EPR target covers the grid, so `add_migrants` (`if not out: out = {(1-m)*greg_comp}`) gives natives nothing and fills 100% from the migrant mix, scaled up from a few thousand migrants.
- **Fix**: guard in `add_migrants`: if there are no native targets and no GREG composition, assign `1 − migrant_share` to the country's national leaf (`aun.i_kiribati`, `aun.palauan`, `aun.tuvaluan`, `aun.wallisian`, …), or add one-line `national_targets.csv` from the CIA shares.
- Confidence: high.

### 16. Brunei: Kayan 14%, Malay 43% (~0.11M)
- **Map**: `aun.kayan` 14.15% (66k), `aun.malay` 43.0%, `eas.han.unspecified` 11.3%, Kedayan 5.2%.
- **Reference**: CIA World Factbook: Malay 67.4%, Chinese 9.6%, other 23% (2021 est.), https://www.cia.gov/the-world-factbook/countries/brunei/summaries. The Kayan of Brunei number a few thousand.
- **Cause**: S1 (EPR coverage 0.86; remainder to GREG "Kayans" in Belait).
- **Fix**: `sources/BRN/national_targets.csv` from DEPS Brunei census 2021 (Malay incl. Kedayan, Tutong, Belait, Dusun, Bisaya, Murut 0.674; Chinese 0.096; other indigenous 0.03; migrants by UN stock: MYS 56k, THA, PHL, IDN, NPL, IND).
- Confidence: high.

### 17. Suriname: Mixed and Creole (~0.07M)
- **Map**: Creole 27.7%, Mixed 2.3%, Hindustani 27.0%, Maroon 20.7%, Javanese 13.1%.
- **Reference**: ABS Suriname Census 2012: Hindustani 27.4, Maroon 21.7, Creole 15.7, Javanese 13.7, Mixed 13.4, Indigenous 3.8, Chinese 1.5, https://en.wikipedia.org/wiki/Demographics_of_Suriname.
- **Fix**: `sources/SUR/national_targets.csv` from the 2012 census.
- Confidence: high.

### 18–19. Guam and Micronesia: Chuukese missing, Pohnpeian and white inflated (~0.07M together)
- **FSM map** (76k): Pohnpeian 64.9%, Kosraean 12.7%, Han 7.6%, Puerto Rican 5.2%, Chuukese 0. **Reference**: FSM Census 2010: Chuukese 48.8%, Pohnpeian 24.2%, Kosraean 6.2%, Yapese 5.2%, Yap outer islanders 4.5% (CIA, https://www.cia.gov/the-world-factbook/countries/micronesia-federated-states-of/). `aun.chuukese` exists.
- **Guam map** (168k): CHamoru 33.6%, Filipino leaves ≈ 15%, English/German/Irish/Italian/Scottish ≈ 21.6%, Pohnpeian 4.8%, Chuukese 0. **Reference**: CIA (2010): Chamorro 37.3%, Filipino 26.3%, other Pacific Islander 11.3% (mostly Chuukese), White 7.1%, other Asian 6.3%, mixed 9.4%.
- **Cause**: FSM's mapping (GREG/EPR) and its export to GUM, KIR, NRU, TUV; US settler mixes applied to GUM's "White" answers.
- **Fix**: `sources/FSM/national_targets.csv` from the 2010 census; GUM from the 2020 census race table.
- Confidence: high (FSM), medium (GUM).

### 20. Malta: returning Maltese shown as British (~0.04M; S2)
- **Map** (`MLT.json`, 543k): English 8.8%, Scottish 1.3%, Irish 1.1% (61k together), Maltese 65.0%.
- **Reference**: UN DESA 2024 stock in Malta: UK-born 54,739, Australia-born 22,753, Canada-born 9,242, USA-born 6,313. Many are Maltese emigrants' children who returned (https://en.wikipedia.org/wiki/Maltese_diaspora). NSO Malta Census 2021: Maltese nationals 77.9% of 519,562.
- **Fix**: overrides `(MLT, GBR|AUS|CAN|USA)` with the Maltese share. This needs NSO's 2021 table of nationality by country of birth, which was not found in this audit, so no row was added.
- Confidence: medium.

### 21. Montenegro: Croats four times too many (~0.02M; S2)
- **Map**: Croat 4.0% (25.5k), Ukrainian 2.9% (18.6k), Montenegrin 41.2%, Serb 29.4%.
- **Reference**: MONSTAT Census 2011: Croats 6,021 (0.97%), https://en.wikipedia.org/wiki/Demographics_of_Montenegro. Ukrainians are mostly 2022 temporary-protection holders (≈ 10k).
- **Fix**: the untracked `sources/MNE/national_targets.csv` (in progress) should absorb this; otherwise add overrides `(MNE, HRV|BIH)`.
- Confidence: medium.

### 22. Belize: East Indians and Mennonites (~0.02M)
- **Map**: no East Indian leaf; German 1.7%. **Reference**: SIB Belize Census 2010: Mestizo 52.9, Creole 25.9, Maya 11.3, Garifuna 6.1, East Indian 3.9, Mennonite 3.6, https://en.wikipedia.org/wiki/Demographics_of_Belize.
- **Fix**: `sources/BLZ/national_targets.csv` (East Indian → `sas.indo_caribbean`; Mennonite → `nwe.german_people` or a Mennonite leaf).
- Confidence: high.

### 23. Smaller flags (not ranked)
| Country | Group | Map | Reference | Cause | Fix |
|---|---|---|---|---|---|
| Tanzania | Omani | 0.50% (346k) | Zanzibar Arabs: tens of thousands (no census since 1967 with ethnicity) | EPR/GREG | check xwalk; low confidence |
| Cameroon, Nigeria, Niger | "Chadian Arab" | CMR 425k, NGA 458k, NER 133k | Shuwa Arabs of the Lake Chad basin; numbers plausible | naming | rename (see the names table) |
| India | "Other Indo-Aryan South Asian" | 20.6M (Bihar 13.6% of state) | Census 2011 C-16 residual mother tongues under Hindi (Angika and others) | crosswalk residual | rename, or split Angika if C-16 lists it |
| Hong Kong, Macao | Zhuang, Uyghur, Hui, Yi, Hmong (~1.6%) | from CHN mix | mainland-born residents are Han | origin mix | fixed by section A rows |
| South Korea | Han 1.41% | 0.73M | ~0.49M of them are Korean-Chinese (Joseonjok) | origin mix | fixed by section A row |
| Iran | Pashtun 1.69% vs Hazara 0.46% among Afghans | — | Hazara 39%, Tajik 22%, Pashtun 9% of Afghans (UNHCR/BAFIA 2006) | origin mix | fixed by section A row (foreign row of the new IRN targets) |
| Saudi Arabia | Myanmar-born as Bamar | 163k | Rohingya community of Mecca/Jeddah 250–300k | origin mix | fixed by section A row |
| Nepal | India-born given India's national mix; Tibetans as Han; Bhutanese refugees as Sharchop | 412k / 19k / 27k | Madhesi marriage migration; CTA survey; UNHCR | origin mix | fixed by section A rows |

---

## Diasporas over 10k still missing or far too small (new; not in audit 3's table)

| Destination | Group | Map | Reference | Note |
|---|---|---|---|---|
| Colombia | Venezuelans | 0 | 2.9M (UN DESA 2024; R4V ≈ 2.8M) | item 3 |
| Brazil | Venezuelans | 0 | 0.57M | item 3 |
| Poland | Ukrainians | 82k | 1.10M Ukraine-born | item 3 |
| Germany, Czechia, UK, Ireland, Slovakia | Ukrainians | 0.71M together | 2.45M Ukraine-born | item 3 |
| Malaysia | Rohingya, Chin | ~2k (0.7% of Myanmar-born) | 126k Rohingya, 15.8k Chin registered (UNHCR via HRW, Aug 2026) | fixed by the (MYS, MMR) row |
| Saudi Arabia | Rohingya | ~1k | 250–300k | fixed by the (SAU, MMR) row |
| Nepal | Tibetans; Lhotshampa refugees | 0 / 0 | ~13.5k (CTA 2009); ~6.5k in camps plus stock 26.5k | fixed by the (NPL, CHN) and (NPL, BTN) rows |
| South Korea | Korean-Chinese (Joseonjok) | in "Han" | 493k (Statistics Korea, May 2024) | fixed by the (KOR, CHN) row |
| Kenya | Gujarati, Punjabi Asians | 2k Gujarati (of 57k Indians resolved) | "Asians" 42,972 in Census 2019 Table 2.31, plus Kenyan citizens of Indian origin | item 6 |
| Belize | East Indians | 0 | 3.9% (≈16k) | item 22 |
| Micronesia, Guam | Chuukese | 0 | 48.8% of FSM (≈37k); ≈7% of Guam | items 18–19 |
| Western Sahara | Moroccans | 0 | large share (no census) | item 10 |

---

## Confusing leaf names (iii)

| Leaf id | Current name | People on map | Problem | Proposed name |
|---|---|---|---|---|
| `afd.unspecified` | Black, origin not stated (Americas) | 15.2M (USA 15.1M) | reads as unknown; in the US these are mostly African Americans | resolve it (item 1); if kept: "Black American, ancestry not written in" |
| `nwe.belgian`, `nwe.swiss` | Belgian, unspecified / Swiss, unspecified | 10.5M / 6.3M | "unspecified" for whole native populations | split (item 2), or "Belgian (Flemish/Walloon not split)" |
| `seu.spanish` (abroad) | Spanish | 114M outside Spain | Latin American whites shown as Spaniards (audit 3 item 2) | "White Latin American, Spanish descent" or `edn.blanco_<iso>` |
| `msea.hmong` | Hmong | 13.9M (China 11.2M) | China's Miao includes Hmu and Qo Xiong, who are not Hmong | "Miao / Hmong" (or split `msea.miao_chn`) |
| `sas.other` | Other Indo-Aryan South Asian | 21.7M (India 20.6M) | the 4th-largest "group" in Bihar is a residual | "Other Hindi-belt mother tongues (India)" |
| `mena.chadian_arab` | Chadian Arab | 3.1M (NGA 458k, CMR 425k, NER 133k) | "Chadian" for Nigerian and Cameroonian citizens | "Shuwa (Chadian) Arab" |
| `mena.bidhan` | Bidhan | 2.7M | an unfamiliar endonym; Western Sahara uses it for Sahrawis | "Moor (Bidhan)" |
| `tms.dongxiang` | Santa | 0.78M | reads as Santa Claus | "Dongxiang (Santa)" |
| `msea.yao` / `bnt.yao` | Yao / Yao | 4.4M / 4.9M | two different peoples with the same legend name | "Yao (Mien), China and Vietnam" / "Yao (Malawi)" |
| `dsa.mina` / `waf.mina` | Mina / Mina | 4.9M / 0.57M | same name (India's Meena vs Togo's Gen) | "Meena (India)" / "Mina (Gen), Togo" |
| `bnt.kumu` / `nsa.komo` | Komo / Komo | 1.3M / 70k | same name | "Komo (DR Congo)" / "Komo (Ethiopia–South Sudan)" |
| `dsa.kurumba` / `waf.kurumba` | Kurumba / Kurumba | 137k / 585k | same name | "Kurumba (Nilgiris)" / "Kurumba (Burkina Faso)" |
| `horn.karo` / `aun.karo` | Karo / Karo | 3k / 687k | same name | "Karo (Ethiopia)" / "Karo Batak" |
| `tbu.naga.mao` / `horn.mao` | Mao / Mao | 77k / 155k | same name | "Mao Naga" / "Mao (Ethiopia)" |
| `tbu.kayan` / `aun.kayan` | Kayan / Kayan | 0 / 151k | same name | "Kayan (Padaung), Myanmar" / "Kayan (Borneo)" |
| `mix.ladino_gtm` | Ladino (Guatemala) | 10.0M (USA 1.7M) | clashes with Judeo-Spanish Ladino | "Ladino (Guatemalan mestizo)" |
| `sas.malbar` | Malbar | 0.22M | unknown outside Réunion | "Malbar (Réunion Tamil)" |
| `mix.indo` | Indo | 0.32M | ambiguous (Indian? Indonesian?) | "Indo-Dutch (Indo)" |
| `pma.itaukei` | iTaukei | 0.69M | endonym only | "iTaukei (Indigenous Fijian)" |
| `nwe.jersey` | Jersey | 0.10M | a place, not a people | "Jersey people (Jèrriais)" |
| `ind.kapon` | Kapon | 35k | obscure | "Kapon (Akawaio and Patamona)" |
| `edn.caldoche` | European (New Caledonia) | 82k | id and name disagree | "Caldoche and other Europeans (New Caledonia)" |
| `mix.mixed_ncl` | Several communities (New Caledonia) | 38k | odd wording | "Mixed, several communities (New Caledonia)" |
| `dsa.malayali_st` | Malayali (Tamil Nadu hill people) | 0.40M | easily confused with Malayali (Kerala) | "Malayali Gounder (Tamil Nadu hill tribe)" |
| `msea.southern_thai`, `msea.northern_thai` | Pak Tai, Khon Mueang | 5.0M, 6.7M | endonyms only | "Southern Thai (Pak Tai)", "Northern Thai (Khon Mueang)" |
| `mix.mestizo_mex` (in USA) | Mestizo (Mexico) | 38.7M in the USA | includes white and Indigenous Mexican Americans | "Mexican (mostly mestizo)" |

---

## A. Diaspora overrides added in this pass (`taxonomy/diaspora_overrides.csv`)

303 rows, 69 (destination, origin) pairs, 33 destinations. Every share sums to 1.0000 per pair. Every `group_id` is a current leaf of `taxonomy/groups.yaml`. No pair duplicates an existing one. The rows were generated by a scratch script (inputs: the KMS 2023 PDF table, ONS Nomis TS024, StatCan profile, ABS cultural-diversity xlsx, the project's IND C-16 state compositions). Each row's `note` gives the derivation and confidence.

| Destination | Origins (rows) | Main change | Effective now? |
|---|---|---|---|
| ARE, SAU, QAT, KWT, OMN, BHR | IND (12 rows each; SAU also MMR) | Malayali = KMS 2023 emigrants / MEA Indian nationals (UAE 0.19, SAU 0.13, QAT 0.24, KWT 0.12, OMN 0.20, BHR 0.25); rest by ECR clearances 2021–24 × state mother tongue; SAU←MMR Rohingya 0.95 | yes (OMN only via its 2.5% foreign row: regenerate `sources/OMN/national_targets.csv`) |
| USA | IND (13) | Hindi 0.25, Telugu 0.15, Gujarati 0.14, Tamil 0.10, Punjabi 0.09, Malayali 0.09 … (Pew 2021-23 ACS + ACS 2020) | yes (5.03M resolved) |
| GBR | IND (10), PAK (4), BGD (2) | Gujarati 0.29, Punjabi 0.29, Malayali 0.10 …; Pakistanis Pahari-Pothwari 0.60; Bangladeshis Sylheti 0.90 | yes (2.04M + 1.74M + 0.69M) |
| CAN | IND (14) | Punjabi 0.43, Gujarati 0.17, Hindi 0.13, Malayali 0.06, Tamil 0.05, Indo-Fijian 0.04 … (Census 2021 mother tongue) | yes (1.17M) |
| AUS | IND (14) | Hindi 0.23, Punjabi 0.20, Gujarati 0.12, Malayali 0.12, Telugu 0.09 … (Census 2021 home language) | yes (0.64M) |
| NZL | IND (10) | Hindi 0.36, Punjabi 0.22, Indo-Fijian 0.14, Gujarati 0.11 … (Census 2023) | yes (0.27M) |
| MYS | IND (7), MMR (8) | Tamil 0.80 (estimate, low); Myanmar-born Rohingya 0.38, Chin 0.05 | yes |
| DEU | KAZ, RUS, POL, ROU, UKR (17) | Spätaussiedler share as German: KAZ 0.91, RUS 0.56, POL 0.33, ROU 0.23, UKR 0.03 (Mikrozensus via bpb) | foreign nationals only (S9b) |
| GRC | ALB, GEO, RUS, KAZ, ARM, UKR, DEU (16) | Greek minority 0.25 of Albania-born; Pontic Greeks 0.70–0.95 of GEO/RUS/KAZ-born; Greek returnees from Germany 0.88 | yes |
| HRV, SRB | BIH, SRB / HRV, BIH (12) | Bosnian Croats 0.88; Serb refugees 0.90–0.92 | no-op once the new untracked targets are built (S9c) |
| ARM, AZE | AZE, GEO, SYR / ARM (9) | Armenian refugees 1.0; Azerbaijani 0.92 + Muslim Kurds 0.08 | yes |
| TUR | DEU, BGR (7) | Turkish-German returnees; Bulgarian Turks 0.92 | no-op once the new TUR targets are built |
| UZB, TJK, KGZ, BLR | RUS (+BLR←KAZ) (28) | Russia-born Russians capped by census totals (TJK 0.06, UZB 0.18, KGZ 0.28, BLR 0.50) | no-op once the new targets are built |
| BGD | MMR, MYS, CHN, IDN, LAO, USA (6) | Rohingya 1.0; implausible UN rows → Bengali | yes |
| KOR, HKG, MAC | CHN (4) | Korean-Chinese 0.65; mainland-born Han 1.0 | yes |
| IRN | AFG (9) | Hazara 0.39, Tajik 0.22, Pashtun 0.09 … | yes (via the new targets' 2.5% foreign row) |
| PSE | SAU, KWT, ARE, QAT, OMN, BHR (6) | Gulf-born → Palestinian 1.0 | yes |
| NPL | BTN, CHN, IND (9) | Lhotshampa → Nepali; Tibetans 0.9; India-born → Madhesi languages | yes |
| KAZ, PAK, IND | qandas (14), partition refugees (10) | Kazakh returnees; Muhajirs; Punjabi/Sindhi and Bengali refugees | no (census builds; documentation) |

Requested but **not added**, with reasons:
- ISR (handled elsewhere).
- HUN←ROU/SRB/SVK/UKR, FIN←RUS/EST, POL←UKR, ROU←MDA, IRL←GBR, BGR←TUR, RUS←Central Asia: these destinations are built from their own ethnic or language census and never call `origin_mix` for these pairs. No birthplace × ethnicity table was found to cite. Kosovo has no UN DESA rows.
- SGP: the census already separates Tamil, Malayalee, Hindi and Sikh (item 6).
- FJI, MUS, TTO, GUY, ZAF: India-born migrants there are recent migrants, not the Indo-descended populations, which come from the local censuses.
- MMR, KEN: no cited split (item 6).
- CYP←GEO/RUS, MLT returnees: no citable table found.

---

## Snapshot status

- Read 19:50–20:05 on 1 December 2026. The newest stats were USA (19:53) and France (19:45; the second-generation overlay commit `7a31fc6`). All other values are from the builds described in audit 3.
- Untracked `sources/*/national_targets.csv` for 33 countries were being written by another agent during this audit. None was built yet, so none of the map values above reflect them.
- `taxonomy/diaspora_overrides.csv` now has 318 data rows. The pre-existing pair (JPN, PER) sums to 1.0001 (rounding in the original rows; `origin_mix` renormalises).
