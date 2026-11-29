# Source verification: Americas and Europe (10 countries)

Checked 2026-11-29 from this container. The table version is in `americas_europe.csv`, with the same rows.

**Evidence labels.** *fetched* means I opened the page or file myself (curl or WebFetch). *search* means I saw only a search-result snippet. *memory* means I did not verify the fact this session.

**Reachability.** Every result comes from a plain `curl -sS -m 20` with no user-agent spoofing and no TLS bypass. Where a host returned 403, I recorded it and did not try to get around it.

## Summary

| ISO3 | Brief tier | Proposed tier | Best unit actually published | Host reachable from container |
| --- | --- | --- | --- | --- |
| USA | 1 | 1 | Tract (DDHC-A), block for race x Hispanic | Yes (www2.census.gov bulk). API data needs a key |
| BRA | 1 | 1 | Setor censitário (5 colours, indigenous, quilombola) | ftp.ibge.gov.br yes. www/SIDRA 403 |
| MEX | 3 | **2** | Self-identification: AGEB/locality for Afro, municipality for indigenous. Language spoken: AGEB/locality | Yes |
| COL | not listed | 2 | Municipality (1,122) | Yes |
| RUS | 2 | 2 (obtainability doubtful) | Subject nationally. Municipal only in scattered regional tables | **No** (TLS failure or connection reset) |
| DEU | 3 | 3 | 100 m grid: citizenship (12 countries + groups) and birthplace groups | Yes |
| GBR | 1 | 1 | OA (E&W, Scotland), Data Zone (NI) | Yes (all three offices) |
| FRA | 3 | 3 (weaker than the brief assumes) | IRIS: immigrant and foreigner totals only. Country of birth only for territories of 50,000+ | Yes |
| ITA | 3 (implied) | 3 (strong proxy) | Comune, 197 countries of birth and citizenship | Yes |
| CAN | 1 | 1 | DA, 250 origins (total responses) | Official hosts 403. **Borealis mirror reachable** |

---

## United States

**Primary source.** 2020 Census Detailed DHC-A (Census Bureau).
- Bulk download: `https://www2.census.gov/programs-surveys/decennial/2020/data/detailed-dhc-a/2020-ddhc-a.zip`. 39 MB, dated 2024-01-10, HTTP 200. *fetched*
- Technical document: `detailed-dhc-a-summary-file-technical-document.pdf` in the same directory. *fetched*

**Geographies.** Nation, states, counties, places, census tracts and AIANNH areas. The API `geography.json` lists `us, state, county, tract, place, american indian area…`. There is no block group or block. *fetched*

**Population thresholds.** These come from technical document Table 1. *fetched*
- 2,996 population groups are eligible:
  - 34 Hispanic origins
  - 104 detailed and 3 regional White groups
  - 62 detailed and 3 regional Black groups
  - 1,187 detailed and 8 regional AIAN groups
  - 47 detailed and 5 regional Asian groups
  - 35 detailed and 3 regional NHPI groups
  - 22 detailed and 2 regional Some Other Race groups
- Groups with a 2010 national population under 50 get nation and state totals only.
- At substate geographies, including tracts, the whole table is suppressed when a detailed group's noise-infused count is under 22, or a regional group's is under 94. Groups of 22–999 get a total only.
- MOE is ±11 for a detailed-group total at substate level and ±50 for regional groups.
- The SafeTab-P differential-privacy algorithm is applied independently per geography. Tracts do not sum to counties, and lower levels can exceed higher ones.

**ACS ancestry (B04006) as an alternative.**
- The 2020–2024 ACS 5-year file is out. The API vintage `2024/acs/acs5` exists, and the bulk file `acsdt5y2024-b04006.dat` is 176 MB, posted 2026-01-29. *fetched*
- The API geography list includes tract and block group. Whether B04006 itself is published at block group: *not verified*.
- B04006 has 109 ancestry categories and counts ancestry responses, not persons (up to two per person). It is a sample, so tract MOEs are large. *fetched for variable count; memory for the rest*

**Which is better for this map.** DDHC-A, plus a block-level base.
1. Use 2020 DHC P9 (Hispanic by race, 100% count, block level) to place dots within tracts. *memory*
2. Split each race or Hispanic group with DDHC-A tract counts ("alone" for single-race groups; "alone or in any combination" minus "alone" gives the multiracial share). Detailed groups suppressed below 22 go to an "unspecified" leaf under their race.
3. Use ACS B04006 only as the second source that rule 8 requires, to split the remaining "White, origin unspecified" into European ancestries (`basis: ancestry`).

ACS should not be the primary source. It omits Hispanic and Asian origins, double-counts multiple ancestries, and is too noisy at tract level.

**Census API.** Metadata calls (`/data/2020/dec/ddhca.json`, `variables.json`, `geography.json`) return 200. Every data call from this container returns 302 to `https://api.census.gov/data/missing_key.html` (`x-datawebapi-keyerror: 1`), including the PL file. So the API needs a free key here. The bulk zip makes the API unnecessary. *fetched*

**Licence.** CC0 1.0, per the API dataset metadata. *fetched*

**Brief claims checked**

| Brief claim | Verdict | Evidence |
| --- | --- | --- |
| Tier 1 | CONFIRMED | — |
| "2020 Census Detailed DHC-A gives detailed groups, including European and African origins, down to tract" | **CONFIRMED** | Tract is a published summary level. It includes 104 White groups (European, MENA) and 62 Black groups (African, Caribbean). Two caveats: the ≥22 suppression threshold and the noise. *fetched* |
| "ACS 5-year ancestry as fallback" | PARTLY | Useful as a secondary splitter for the White population, but not a full fallback because it excludes race and Hispanic groups. |
| Unit "Tract" | CONFIRMED | Tract is the finest unit for detailed groups. Blocks have only 7 race x Hispanic categories. |

---

## Brazil

**Released.** The Censo 2022 setor-level files with cor ou raça were released 14 Nov 2024 (*search*). On ftp.ibge.gov.br the files are dated 2024-11-12 (*fetched*).

**Files** (in `https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Setor_csv/`):
- `Agregados_por_setores_cor_ou_raca_BR.zip` (42 MB). Variables V01317–V01321 are persons who are branca, preta, amarela, parda and indígena, with sex and age crosses.
- `Agregados_por_setores_pessoas_indigenas_BR.zip` (V01690, "Pessoa indígena").
- `Agregados_por_setores_pessoas_quilombolas_BR.zip` (V03196, "Pessoa quilombola").
- Sector polygons with attributes: `malha_com_atributos/setores/`, `setores_Indigenas/` and `setores_Quilombolas/`.
- Data dictionary: `dicionario_de_dados_agregados_por_setores_censitarios_20261113.xlsx`.

All of the above is *fetched*.

**Indigenous peoples (etnias).** The "Etnias e Línguas Indígenas" release (2025-10-24) includes:
- **Tabela complementar 25:** indigenous persons by etnia by municipality (38,285 rows).
- **Tabela complementar 17:** etnia by Terra Indígena x UF.
- **Tabela complementar 26:** language by municipality.
- 391 etnias were declared in 2022 (305 in 2010).

All *fetched*.

**Units.** Between 452,338 and 468,097 sectors. IBGE documents give both figures. *search*

**Problems**
- **No ancestry.** About 43% of people (branco) go to a single "White Brazilian, unspecified" leaf, and amarela is not split into Japanese, Chinese or Korean. Rule 8 forbids splitting either.
- **Overlapping indigenous counts.** "Pessoa indígena" (about 1.7M) includes people in indigenous localities who chose another colour, so it overlaps the parda and preta counts. Use V01690 for the indigenous total and subtract from parda and preta pro rata, flagged as `basis: self-identification, adjusted`.
- **Quilombola overlap.** Quilombola is a separate identity, asked only inside quilombola localities. It overlaps preta and parda. Model it as an L4 or a tag under Afro-Brazilian.
- **Suppression.** Small sectors are suppressed with "X".

**Access.**
- ftp.ibge.gov.br returns 200.
- www.ibge.gov.br, sidra.ibge.gov.br, apisidra.ibge.gov.br and servicodados.ibge.gov.br return 403 with `cf-mitigated: challenge` (Cloudflare bot check). The FTP mirror is enough.

**Licence.** Not found. IBGE product terms that I found require the credit "Fonte: IBGE". *search*

| Brief claim | Verdict | Evidence |
| --- | --- | --- |
| Tier 1, census sector, colour or race | **CONFIRMED** | The cor ou raça file exists at setor level. *fetched* |
| Indigenous and quilombola tables | **CONFIRMED** | Both exist at setor level (persons). Indigenous etnia is published by municipality and by Terra Indígena, not by sector. *fetched* |
| Basis "Race, self-identification" | CONFIRMED | — |

---

## Mexico

**Unit-level data from Censo 2020** (*fetched*). The AGEB and manzana urbana files (one zip per state, e.g. `ageb_mza_urbana_01_cpv2020_csv.zip`) and ITER (all localities, `iter_00_cpv2020_csv.zip`, 36.6 MB) contain:
- P3YM_HLI: speakers of any indigenous language, aged 3+.
- P3HLINHE / P3HLI_HE: monolingual and bilingual speakers.
- PHOG_IND: persons in indigenous households.
- POB_AFRO: Afro-Mexican or Afro-descendant self-identification.

**What is not at AGEB or locality level**
- **Which language is spoken.** This is published by municipality only, through census tabulados and OLAP using the INALI catalogue. *search*
- **Indigenous self-ascription.** This came from the 2020 extended questionnaire (a sample) and is published at state level in tabulados. Municipal figures exist via microdata and INPI. *search*

**New source: Encuesta Intercensal 2025.**
- Results were released 2026-09-22.
- The sample is 7.3M dwellings.
- It is representative for all 2,478 municipalities and for localities of 50,000+.
- National results: 7.42M speakers of an indigenous language (5.9%), 24.2M self-ascribed indigenous (18.6%), and 2.1M Afro-descendant (1.6%).

*fetched* (press release PDF).

**Licence.** INEGI "Términos de libre uso" (*fetched*). Copying, redistribution, adaptation and commercial use are allowed with the credit "Fuente: INEGI", and users must say what transformations were made.

**Proposed tier: 2, not 3.** Mexico publishes self-identification, not only a proxy: Afro self-identification at AGEB and locality level, and indigenous self-ascription by municipality. Recommended method:
1. Within each municipality, take the indigenous self-ascription total from EIC 2025 (or Censo 2020).
2. Split it among languages using the municipal language-by-name table (`basis: language`).
3. Distribute it below municipality in proportion to AGEB and locality HLI and PHOG_IND counts.
4. Use POB_AFRO directly.
5. Put the rest in "Mexican mestizo" (`basis: residual`).

**Problem.** Self-ascription (19%) is three times the number of language speakers (6%), so whichever base is chosen changes the map dramatically. That is an owner decision; see the rules section.

| Brief claim | Verdict | Evidence |
| --- | --- | --- |
| Tier 3 | **WRONG** (should be 2) | Self-identification is published (Afro at AGEB, indigenous at municipality). |
| "Indigenous language, self-ascription, Afro-descendant; municipality or smaller" | **PARTLY** | All three exist, at different levels. "Smaller" applies only to any-language speakers and Afro (AGEB, block, locality). Named language and self-ascription stop at municipality. *fetched and search* |
| Basis "Language, self-identification" | CONFIRMED | — |

---

## Colombia

**Source.** DANE CNPV 2018 ethnic self-recognition by municipality. The annex workbook `pertenencia-etnica-anexos-junio-2021.xlsx` has a "Municipios" sheet (1,122 units). For each unit it gives the 2005 census, the 2018 census and DANE's adjusted figures ("Ajuste FASE I–IV"). *fetched*

**Categories (7).** Indígena, Rrom, Raizal, Palenquero, NMAA (negro, mulato, afrodescendiente, afrocolombiano), Ningún, and Sin información.

**National sums from the annex** (*fetched*):

| Category | 2005 | 2018 census | Adjusted |
| --- | --- | --- | --- |
| Indígena | 1.39M | 1.91M | 2.13M |
| NMAA | 4.27M | 2.95M | 4.40M |
| Rrom | — | 2,649 | — |
| Total | — | 44.16M | 48.26M |

**Indigenous peoples.** `visor-pueblos-indigenas-06-2021.xlsx`, sheet "3", gives pueblo x municipality (about 17,700 rows, 115 pueblos). *fetched*

**Finest level.** Municipality. The DANE MGN-CNPV manzana layer has 80 census variables but none for ethnicity, only "in ethnic territory" flags and dwelling type. *fetched* REDATAM and anonymised microdata exist, but I did not find an ethnicity variable published below municipality.

**Licence.** No named licence. DANE's terms require citing DANE and forbid copying data onto electronic media for access by multiple users without written approval. That is fine for derived dots, but do not republish the raw files. *fetched*

**Recommendation.** Use DANE's adjusted municipal figures, not the raw 2018 census. DANE itself judged the 30.8% fall in Afro-Colombians implausible. *search*

**Tier.** Colombia is not in the brief's table. Section 3's description ("Indigenous or Afro-descendant identity only") is CONFIRMED. Proposed tier 2.

---

## Russia

**Sources.** The 2021 census (VPN-2020) Volume 5 "Национальный состав и владение языками" is on rosstat.gov.ru (*search*). Municipal tables ("Национальный состав населения по городским округам и муниципальным районам") are published separately by regional Rosstat offices, for example Tatarstan (table 4, xlsx), Kursk, Novosibirsk, Omsk, Buryatia and Rostov. Rostov publishes only the "most numerous nationalities". *search* No national bulk municipal file was found.

**"Not stated."**
- 2021: **16.6 million** people gave no nationality.
- 2010: 5.6–5.7 million.

Both figures come from a Rosstat official quoted in the press (*search*). This agrees with Wikipedia (*fetched*): 105,620,179 Russians are 71.76% of 147.18M and 80.85% of those who stated a nationality. That implies about 130.6M stated and about 16.5M (11.2%) not stated, against 3.9% in 2010 (*memory* for the 2010 share). Unstated answers are concentrated where people were enumerated from administrative records, mainly big cities (*memory*).

**Is 2010 the better base?** Not on its own: it is 15 years old and predates 2014–2022 migration. Use 2021 municipal shares of those who stated a nationality, keep "not stated" explicit, and use 2010 municipal composition (Rosstat 2010 regional volumes or IPUMS-I Russia 2010, *memory*) as a cross-check. 2010 could also serve as an allocation key if the owner allows imputation (see the rules section).

**Reachability.** Not reachable from this container.
- rosstat.gov.ru: curl fails TLS verification with "self-signed certificate in certificate chain" (Russian state CA).
- www.rosstat.gov.ru, 02.rosstat.gov.ru, 68.rosstat.gov.ru and demoscope.ru: connection reset.
- WebFetch of the Tom 5 pages: HTTP 503.

Under the brief's rule ("if the best source cannot be obtained, drop the country one tier"), Russia would currently fall to tier 3. I recommend asking the owner to download the regional tables manually instead.

**Other problems.** Coverage includes Crimea and Sevastopol, which is a borders issue (section 12). Enumeration quality is disputed: Levada estimated 42% were not actually interviewed. *fetched via Wikipedia*

| Brief claim | Verdict | Evidence |
| --- | --- | --- |
| Tier 2, 2021 nationality tables, municipal district | **PARTLY** | Municipal tables exist only as about 85 regional publications of uneven detail, and are unreachable here. *search* |
| "2010 as a cross-check" | CONFIRMED as sensible | — |
| "Russia's 2021 census has many 'not stated' answers" | **CONFIRMED** | 16.6M (about 11%) vs about 5.6M (3.9%) in 2010. *search* |

---

## Germany

All of the following are Zensus 2022 (reference date 15 May 2022), downloaded from destatis.de and *fetched* unless marked.

**100 m grid** (zips also contain 1 km and 10 km files; CSV in EPSG:3035):
- **Staatsangehörigkeit nach ausgewählten Ländern** (released 2025-07-08). Counts for Germany plus 12 countries: Bosnia and Herzegovina, Greece, Italy, Kazakhstan, Croatia, Netherlands, Austria, Poland, Romania, Russia, Türkiye and Ukraine.
- **Staatsangehörigkeit (Gruppen).** Germany, EU27, other Europe, rest of world, other.
- **Geburtsland (Gruppen)** (released 2025-02-17). Germany, EU27, other Europe, rest of world, other.
- Also available: foreigner share, number of citizenships, Germans aged 18+, and religion.

**Gemeinde level** (Zensusdatenbank). Tables 1000A-2021/2022/2023 cross Einwanderungsgeschichte (immigrated themselves, or both parents immigrated) with citizenship by continent. Country-of-birth and citizenship detail exist for larger municipalities; some tables are limited to Gemeinden with more than 10,000 inhabitants. *search* The GENESIS-style API returned 401 for the GAST guest account, so a free registration is needed for API or large tables.

**Licence.** dl-de/by-2-0, with "Vervielfältigung und Verbreitung … mit Quellenangabe gestattet" (reproduction and distribution permitted with attribution). *fetched*

**Problems**
- **Aussiedler.** About 2.5M+ (memory) Russlanddeutsche and Aussiedler born in Kazakhstan, Russia, Poland or Romania are ethnic Germans, so the birthplace rule would misassign them. They need `diaspora_overrides.csv`.
- **Missing origin countries.** Syria and Afghanistan, both large, are missing from the 12 grid countries and are lumped in "rest of world".
- **Naturalisation.** Naturalised citizens are invisible in the citizenship data.

| Brief claim | Verdict | Evidence |
| --- | --- | --- |
| "Germany's 2022 census offers grid-level data" | **CONFIRMED** | Variables at 100 m: citizenship (12 countries + groups) and birthplace (5 groups). No migration background on the grid. *fetched* |
| "2022 census citizenship and birthplace" | CONFIRMED | — |
| "migration background from the microcensus" | **PARTLY** | The census itself now publishes Einwanderungsgeschichte by Gemeinde, and the microcensus concept has been replaced by Einwanderungsgeschichte. Use the census, not the microcensus, which is only reliable at Land level (*memory*). |
| Tier 3, municipality or grid | CONFIRMED | — |

---

## United Kingdom

**England and Wales.** TS021 Ethnic group (Nomis dataset NM_2041_1):
- 19 detailed categories plus 5 high-level groups, at Output Area. *fetched* (codelist and an OA data call)
- Bulk download: `https://www.nomisweb.co.uk/output/census/2021/census2021-ts021.zip` (200).
- The unauthenticated API caps each call at 25,000 rows (the first call returned 25,000 OAs, mean 304 residents), so use the bulk zip or paging.
- **TS022 Ethnic group (detailed)**, NM_2095_1, dimension C2021_ETHNIC_288, is published down to **MSOA**. *fetched* It is the second source rule 8 needs to split "Other White", "African", "Other Asian" and so on.
- TS004 Country of birth is at OA. *fetched*

**Scotland's Census 2022.** OA topic tables, including "Ethnic group, national identity, language and religion", are on `https://www.scotlandscensus.gov.uk/documents/2022-output-area-data` (zip 73.6 MB, 200). *fetched* UV201 Ethnic group is available at OA. Its categories differ from E&W: Scotland has "Polish" and an undivided "Mixed or multiple". *search and memory*

**Northern Ireland 2021.**
- MS-B01 Ethnic group has 13 categories: White, Irish Traveller, Roma, Indian, Chinese, Filipino, Pakistani, Arab, Other Asian, Black African, Black Other, Mixed, Other.
- The xlsx covers Settlement, Ward, LGD and NI.
- The Flexible Table Builder returns **Data Zone** CSV: `build.nisra.gov.uk/en/custom/table.csv?d=PEOPLE&v=DZ21&v=ETHNIC_GROUP_INTERMEDIATE` returned 49,140 rows, which is 3,780 DZ x 13 categories. *fetched*

**Licence.** OGL v3. Memory for ONS; UKDS lists OGL for the Scottish and NI tables (*search*).

**Problems**
- Three censuses with different years and classifications.
- Broad leaves need MSOA detail to split.
- Mixed categories in Scotland and NI do not name the two groups.
- Cell-key perturbation adds noise to small counts.

| Brief claim | Verdict | Evidence |
| --- | --- | --- |
| Tier 1, 2021 ethnic group (2022 in Scotland), output area | **CONFIRMED** for E&W and Scotland. **PARTLY** for NI | NI's finest unit is the Data Zone (about 500 people), not the OA. *fetched* |
| TS021 has 19 categories | CONFIRMED | Plus 5 high-level totals. *fetched* |

---

## France

**IRIS level.** The Base infracommunale (IRIS) Population (2022, and 2023 published 2026-10-15) has only totals for immigrants (P22_POP_IMM) and for French and foreign nationals. *fetched page / search for variable names*

**Fichier détail INDCVI 2022.** It locates individuals to IRIS where the IRIS has at least 200 inhabitants. Its origin variables are only:
- IMMI (immigrant yes/no)
- INATC (French or foreign)
- INAI (born in the département, elsewhere in France, a DOM, a TOM, or abroad)
- ORIDT (originates from the DOM-TOM)

It has **no country of birth or nationality**. *fetched* (`varmod_indcvi_2022.csv`)

**Commune and higher.** In the detailed tables "Immigration en 2022" (republished 2026-11-13):
- IMG1A and IMG2A (immigrant status) cover all communes.
- **IMG1B, immigrants by grouped country of birth, is available only for territories of 50,000+ inhabitants.**
- The detailed country-of-birth version is available only for territories of 500,000+.
- The 2023 vintage (published 2026-10-20) uses the same thresholds.

"Territories" here means communes, arrondissements, EPCI, départements, regions, aires d'attraction, bassins de vie, unités urbaines and zones d'emploi. *fetched*

**Licence.** Licence Ouverte 2.0 (Etalab), credited as "Source : Insee". *search*

**Method this allows.** IRIS immigrant count x the country-of-birth mix of the smallest enclosing territory of 50,000+ (an EPCI or zone d'emploi gives full coverage), with `basis: birthplace` and the coarser level recorded.

| Brief claim | Verdict | Evidence |
| --- | --- | --- |
| Tier 3, "Census birthplace and nationality", unit "IRIS neighbourhood" | **PARTLY / WRONG on unit** | IRIS has immigrant and foreigner totals only. Country of birth stops at territories of 50,000+ (grouped) or 500,000+ (detailed). *fetched* |
| Section 5: "Second generation invisible (France)" | CONFIRMED | No parents' birthplace in census outputs. |

**Additional problem.** The overseas départements (Guadeloupe, Martinique, Guyane, Réunion, Mayotte) are in the census. A residual "French" leaf is wrong there; see the rules section.

---

## Italy

**Source.** ISTAT demo.istat.it dataset **RCS**: "Popolazione residente al 1° gennaio per sesso, comune e singola cittadinanza o paese di nascita dal 2002".
- Download files: `https://demo.istat.it/data/rcs/Dati_RCS_nascita_2025.zip` (2.7 MB) and `Dati_RCS_cittadinanza_2025.zip` (2.0 MB).
- The 2025 birth file covers **7,896 comuni and 197 countries of birth**, 58.94M residents, of whom 11.8% were born abroad. *fetched and parsed*

**Census sections (secondary).** Census-section data from the permanent census exist (2021 and 2023 releases). They include citizenship variables, with a record layout "coherent with past rounds". 2011 had foreigners by continent at section level (*memory*), so continent-level data at section level is likely; *not verified*.

**Licence.** CC BY 4.0 ("Salvo diversa indicazione, tutti i contenuti … Creative Commons – Attribuzione – versione 4.0"). *fetched*

**Problems**
- Born abroad includes many Italians born to emigrant families: Argentina, Switzerland, Germany, Brazil, Venezuela, and Istrian and Libyan Italians. Prefer citizenship for the foreign-origin count, or apply a `diaspora_overrides.csv` entry.
- Historic minorities (South Tyrolean Germans, Ladins, Slovenes, Arbëreshë, Sardinians) are not counted. Rule 8 means they will not appear unless a provincial source is added: South Tyrol's language-group declaration is a candidate.

| Brief claim | Verdict | Evidence |
| --- | --- | --- |
| Italy in "majority with no ethnic data" (section 5), tier 3 implied | **CONFIRMED** | The proxy is very detailed (197 countries by comune). |
| Section 3 "Birthplace or citizenship only … most of Western Europe" | CONFIRMED | — |

---

## Canada

**Published at DA?** **Yes.**
- Census Profile 2021, catalogue 98-401-X2021006 ("Canada, Provinces, Territories, Census Divisions, Census Subdivisions and Dissemination Areas"), released 2022-12-15.
- It contains "Total – Ethnic or cultural origin for the population in private households – 25% sample data", characteristic IDs 1698–1948.
- That is **250 origins**: "the ethnic groups selected are the most frequently reported at the Canada level". About 500 exist nationally.
- It also includes visible minority (population group) and Indigenous identity and ancestry.

*fetched* (metadata file mirror at ubc-geomatics GitHub Pages; open.canada.ca package 750e6035…).

**Reachability**

| Host | Result |
| --- | --- |
| www12.statcan.gc.ca | 403 (Cloudflare challenge); WebFetch also 403 |
| www150.statcan.gc.ca | 403 |
| www.statcan.gc.ca | 200 (licence page only) |
| open.canada.ca CKAN API | 200, but the resource URLs point to www12 |
| **Borealis (Scholars Portal Dataverse), doi:10.5683/SP3/V8OZ4R** | **Reachable.** Unrestricted files: the full DA file (5.0 GB, datafile 441565) and regional DA files (Atlantic, Quebec, Ontario, Prairies, BC, Territories; datafiles 441554/441564/441560/441568/441561/441550). `api/access/datafile/441550` returns 303 to olrc2.scholarsportal.info, then 206. Licence listed as Statistics Canada Open Licence |
| geo.statcan.gc.ca ArcGIS REST, 2021 cartographic boundaries | Reachable. Layer 12 is DA; max 6,000 records per query |
| ftp.maps.canada.ca | Reachable, but holds older (apparently 2016) DA boundaries |
| abacus.library.ubc.ca | Returns a browser-verification page |

**Licence.** Statistics Canada Open Licence. *fetched*

**Problems**
- Multi-response totals, so the data must be scaled.
- "Canadian" is the top origin and must stay a leaf (rule).
- 25% sample, random rounding to base 5, and suppression in small DAs, low-response DAs and incompletely enumerated reserves.
- Only 250 origins and no "other" remainder at DA.
- The file is about 5 GB.

| Brief claim | Verdict | Evidence |
| --- | --- | --- |
| Tier 1, 2021 ethnic or cultural origin, dissemination area | **CONFIRMED** | Via the profile download. Official host unreachable; mirror works. |
| Basis "Ancestry" | CONFIRMED | — |

---

## Milestone 1: UK or Canada

**Recommendation: the United Kingdom, starting with England and Wales, then adding Scotland and NI. Canada moves to milestone 4.** This reverses the brief's default.

1. **Reachability.** Every UK source is reachable directly from the national statistics office (Nomis bulk and API, NRS zip, NISRA builder). Canada's official hosts return 403. Canada works only through a third-party academic mirror (Borealis), which the brief's "prefer the NSO" rule discourages, plus a REST boundary service that needs paging.
2. **Data shape.** UK ethnic group is a single-response, mutually exclusive classification that sums to the OA population. That makes the milestone 1 test "group totals match the census within 1%" well defined. Canada's DA profile counts total responses from a 25% sample with random rounding and only 250 of about 500 origins. The 1% test is ill-defined: totals exceed the population, and rounding to 5 in about 58,000 DAs biases small groups.
3. **Unit size.** OA has about 300 people (England and Wales), DA about 400–700.
4. **Size.** The TS021 zip and Scotland's 74 MB zip are small next to Canada's 5 GB profile.

**The cost of choosing the UK.** Harmonising three classifications. If time is short, run milestone 1 on England and Wales only: TS021 at OA plus TS022 at MSOA for splits.

---

## Rules in sections 3–5 that the verified data makes unworkable, with proposed changes

1. **Section 5 "Majority with no ethnic data → population minus foreign origin = national majority leaf".**
   - France's overseas départements (about 2.2M people, *memory*) would become "French". Germany's ethnic-German Aussiedler born in Kazakhstan or Russia would become Kazakh or Russian. Italy's born-abroad Italians would become Argentine, Swiss and so on.
   - **Change:** (a) allow per-territory residual leaves, e.g. "Réunionnais", "Antillean", "Guianese" and "Mahorais" for the DOM. (b) Make `diaspora_overrides.csv` mandatory for known return-migration streams: Aussiedler in DEU, oriundi in ITA, pieds-noirs and harkis in FRA. Each must cite a source.

2. **Section 6 Tier 3 method assumes the proxy exists at the stated small unit.**
   - France publishes origin mix only at territories of 50,000+, not at IRIS. Germany's grid has 12 named countries.
   - **Change:** define a "two-level proxy" method. The small unit gives the proxy total (immigrant, foreigner, born abroad). The smallest enclosing unit with detail gives the origin mix. Record both levels in `source.yaml` (`unit_level` and `mix_level`).

3. **Section 5 "Census 'Mixed' categories naming two groups → 50/50".**
   - Scotland 2022 and NI 2021 have a single unnamed "Mixed" category. The US DDHC-A gives "alone or in combination", not pairs.
   - **Change:** add a ruling. An unnamed mixed category goes to a "Mixed, unspecified (country)" leaf under the mixed-peoples L1. Alternatively it is split using the nearest-level named-mixed distribution (E&W MSOA TS022, US national combinations), flagged `basis: modelled`.

4. **Rule 7 "Residuals are explicit" vs Russia's 16.6M "not stated" (about 11%, much more in some cities).**
   - Workable, but it would paint large grey patches in Moscow and St Petersburg.
   - **Owner decision:** either keep "Unspecified (Russia)" as a visible leaf, or allow allocation in proportion to the stated composition of the same municipality, with 2010 as a fallback, under a new `basis: imputed` flag that the interface shows.

5. **Section 3 v1 leaf threshold ("or if a Tier 1 or Tier 2 census reports it").**
   - The US DDHC-A alone has 2,996 groups (1,195 AIAN), Brazil has 391 etnias and Colombia 115 pueblos. With Mexico, UK TS022 (288) and Canada (500), the leaf count would far exceed the 1,000–2,000 estimate.
   - **Change:** a census-reported group gets its own leaf only if it has at least 1,000 people in that country, or meets the 100,000 worldwide threshold. Smaller tribes and etnias become L4 entries, or roll into "Other <parent>", keeping counts in the raw store per rule 2.

6. **Section 5 "Only total-response counts are published → scale proportionally" plus milestone 1's "group totals match the census within 1%".**
   - For multi-response sources (Canada; US ancestry) and rounded or perturbed sources (Canada random rounding; US differential privacy; UK cell-key perturbation), census group totals are not a well-defined target.
   - **Change:** define the check as "scaled group totals match the source's own aggregated scaled totals within 1%", and compare with published national totals only for groups of at least 10,000.

7. **Section 6 "If the best source cannot be obtained, drop the country one tier".**
   - Russia (Rosstat unreachable, TLS and connection resets) and Canada (official hosts 403) would both drop even though the data exist and are obtainable another way.
   - **Change:** "obtainable" should include (a) a mirror that is a faithful copy and is named in `source.yaml` with its checksum, and (b) a one-off manual download by the owner, cached in `raw/`. Drop a tier only if neither works.

8. **Section 5 Latin American mestizo residual ("Indigenous and Afro-descendant categories take priority").**
   - For Mexico, the choice of indigenous base (language 6% vs self-ascription 19%) changes about 16M people. The brief's rules 1 and 6 favour self-identification.
   - **Change:** state explicitly that self-ascription (EIC 2025 or Censo 2020) is the indigenous total and that language is used only to split it into named groups.

9. **Section 5 "White or branco with no origin → one unspecified leaf per country".** Workable, but it will be the largest leaf in Brazil (about 88M) and large in the US. No change proposed. Flag it in the source panel.

10. **Section 6 "Prefer the national statistics office".** For Germany, the Gemeinde-level tables and the API require registration. This is not a blocker (the grid zips are open), but `source.yaml` needs an "account required" field.
