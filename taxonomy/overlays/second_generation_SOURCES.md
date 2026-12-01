# Second-generation overlay: sources and judgement calls

File: `second_generation.csv` (451 rows, 12 destination countries). It fixes audit_3 item 9 / mechanism S6: in countries whose source counts only foreign citizens or the foreign-born, naturalised immigrants and the destination-born children of immigrants appear as the majority group. All URLs were retrieved on 2026-12-01.

## Columns

- `iso3`: destination country.
- `origin_iso3`: origin country (ISO 3166-1 alpha-3; `XKX` for Kosovo).
- `people`: everyone in the destination with that origin. This is the first generation (born in the origin country) plus the destination-born children of immigrants, as the national statistic defines them. The third generation is included only where the note says so; no row here includes it.
- `year`: the reference year of the main table.
- `source`: the table name and URL.
- `note`: the first row of each country starts with what the **current build's source** counts (from `sources/<ISO3>/source.yaml` and `NOTES.md`), the overlay's definition and the national total. Every row then gives its components.

## Row tags (start of `note`, after `||` on a country's first row)

| Tag | Meaning | How the build should use it |
|---|---|---|
| *(none)* | First and second generation given directly by the statistical office for this country | Target total for this origin |
| `DERIVED_SPLIT` | The office publishes only a country group (for example INSEE "Maroc, Tunisie", or Statistik Austria "ehem. Jugoslawien"). The group total is split by a stated official ratio (the group's immigrant mix, or an older year's descendant mix). | Target, medium confidence |
| `PARTIAL_GEN2` | Includes the second generation only in part. In Belgium these are people whose first registered nationality was foreign. In Switzerland these are Swiss-born people who still hold a foreign citizenship. | Lower bound: never shrink a group below it |
| `GEN1_ONLY` | Born in the origin country only. No country split of the second generation exists. | Same concept as a birthplace source, so it adds nothing over a birthplace adapter. It does add the naturalised first generation where the source counts citizenship (ESP). |
| `SAME_AS_SOURCE` | ITA only: foreign citizens, as in the current source. No naturalisation ratio is published for this country. | No change |
| `ALREADY_IN_SOURCE` | NLD, NOR, DNK, FIN: the current adapter already counts the second generation. These rows exist only so the build can verify the totals. | Do **not** add on top |
| `MERGED` | Two source categories mapped to one ISO3 and summed. Example: SWE "Yugoslavia" + "Serbia" → SRB. | — |

Suggested use: added people = `people` − the people the current source already gives that origin. Place them in proportion to the source's own immigrant or foreign-citizen cells for that origin. Take them from the national residual group (French, German, Spanish…), never from other origins. Apply the origin country's ethnic mix as for the first generation (`pipeline.origin.origin_mix` with `diaspora_overrides.csv`).

## Definitions differ by country (no harmonised measure exists)

| Country | Second generation counted | Mixed parentage (one native parent) |
|---|---|---|
| DEU | Person or ≥1 parent not German by birth (incl. Spätaussiedler) | **included** |
| FRA | Born in France with ≥1 immigrant parent | **included** (55% of descendants have one immigrant parent) |
| AUT | Both parents born abroad (UNECE) | excluded |
| SWE | Swedish-born, both parents foreign-born | excluded (845,121 people) |
| NOR | Norwegian-born, both parents (and all grandparents) foreign-born | excluded |
| DNK | Danish-born, neither parent a Danish-born Danish citizen | excluded |
| FIN | Both parents (or only known parent) born abroad | excluded |
| NLD | Mother's (else father's) birth country abroad | **included** |
| BEL | Partial: first registered nationality foreign | no |
| CHE | Partial: Swiss-born foreign citizens only | no |
| ITA | Foreign citizens + naturalised ("nuovi italiani") | children born Italian excluded |
| ESP | Two foreign-born parents (Morocco and Romania only) | excluded |

## Countries

### Germany (DEU): 41 rows, year 2025
- **Current source:** Zensus 2022 grid by citizenship. This counts foreign citizens only.
- **Overlay:** Destatis, Mikrozensus 2025 first results, table "Bevölkerung in Privathaushalten nach Migrationshintergrund im weiteren Sinn nach ausgewählten Geburtsstaaten" (dated 13.04.2026), https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Migration-Integration/Tabellen/migrationshintergrund-staatsangehoerigkeit-staaten.html. Country groups: https://www.destatis.de/EN/Themes/Society-Environment/Population/Migration-Integration/Tables/migrant-status-groups-of-countries.html.
- **Totals:** 25,765,000 people with a migration background (about 31%), of whom 16,254,000 have their own migration experience.
- **Top origins:** Turkey 3,081,000; Poland 2,245,000; Russia 1,365,000; Ukraine 1,355,000; Kazakhstan 1,335,000; Syria 1,281,000.
- **Caveats:**
  - Kazakhstan, Russia, Poland, Romania, Kyrgyzstan and others include ethnic German (Spät)Aussiedler and their children, as the audit noted. The build should not turn these whole rows into Kazakhs or Russians. A `diaspora_overrides` share for German ethnicity would be needed; no official split was found.
  - Destatis labels one row "Ägypten, Algerien, Libyen, Tunesien" (165,000). It is really Egypt + Algeria + Libya: North Africa is 575,000, which equals 165,000 + Morocco 284,000 + Tunisia 126,000. The row is omitted because it is an aggregate with no stated largest country.
  - The table names only 42 countries. Others above 0.1%, such as Albania, Belarus, Lithuania and Latvia, may exist unlisted. Regional totals: Former Yugoslavia 2,220,000; Former Soviet Union 4,863,000.

### France (FRA): 28 rows, year 2025
- **Current source:** RP2022 immigrants (IRIS + IMG1B). This counts immigrants only.
- **Immigrants:** INSEE, "Répartition des immigrés par groupe de pays de naissance", annual data 2006–2025 (published 04/06/2026), https://www.insee.fr/fr/statistiques/2381755. The 2025 figures are provisional.
- **Descendants:** INSEE, "Origine géographique des descendants d'immigrés", annual data 2025 (Enquête Emploi; France excluding Mayotte; ordinary housing; published 22/06/2026), https://www.insee.fr/fr/statistiques/4186761.
- **Totals:** 7,970,000 immigrants and 8,030,000 descendants, so 16.0M (23%). Maghreb immigrants 2,333,000 plus descendants 2,538,000 make 4.87M (7.1%), against about 2.9% on the map. Sub-Saharan Africa ("autres pays d'Afrique") is 1,590,000 + 1,341,000 = 2.93M.
- **Exact rows:** Algeria 2,258,000; Portugal 1,246,000; Turkey 586,000.
- **DERIVED_SPLIT rows:**
  - "Maroc, Tunisie" and "Espagne, Italie": immigrants are split by RP2022 `TD_IMG1B_V2` national counts (https://www.insee.fr/fr/statistiques/8582054). Descendants are split by the last INSEE year with country detail: Enquête Emploi 2018 in *France, portrait social 2019*, fiche 2.3, figure 3 (Morocco 922k, Tunisia 342k, Italy 845k, Spain 539k), https://www.insee.fr/fr/statistiques/fichier/4238373/FPS2019-F2.3.pdf. Results: Morocco 1,889,525; Italy 1,005,213; Tunisia 722,475; Spain 701,787.
  - "Afrique sahélienne", "Afrique guinéenne ou centrale", "Moyen-Orient" (descendants = 402k − Turkey 311k) and "Asie du Sud-Est": each group's immigrants + descendants are split by each named country's share of the group's RP2022 immigrants. Unnamed members (Burkina Faso, Niger, Chad, Benin, Togo, Laos…) are left out.
  - Group membership follows the INSEE/TeO2 nomenclature as I understand it: Sahel = SEN/MLI/MRT; Gulf of Guinea or Central Africa = CIV/CMR/COD/COG/GIN. I did not check this against the nomenclature file.
- **GEN1_ONLY rows:** RP2022 immigrants for GBR, ROU, BEL, DEU, CHN, HTI, POL, SRB, BRA, MDG, RUS, CHE, LKA, COM, IND, USA, COL, MUS, NLD, PAK. INSEE gives descendants for these only as regions.
- **Caveats:**
  - INSEE's 2025 immigrant series has a break in 2024, caused by a change in census collection.
  - Antilleans and Réunionese in mainland France are French-born, not immigrants. They are not in this overlay.

### Belgium (BEL): 37 rows, year 2025 (lower bounds)
- **Current source:** Census 2021 grid by birthplace. This counts the foreign-born only.
- **What Statbel publishes:** the "herkomst" (origin) total is 4,254,213 (36%): 1,634,924 foreign nationals plus 2,619,289 Belgians of foreign origin. Of those Belgians, 1,320,256 had a foreign first nationality, 751,033 have one foreign-origin parent and 548,000 have two. **Statbel does not release origin by individual non-EU country.** Statistiek Vlaanderen's metadata says this is to avoid profiling: https://www.vlaanderen.be/statistiek-vlaanderen/bevolking/bevolking-naar-herkomst/metadata-bevolking-naar-herkomst. Statbel's own site and open-data files are behind a bot wall from this machine.
- **PARTIAL_GEN2 rows:** Statbel's first registered nationality by country, 1 Jan 2025, reported by Myria, *Population et mouvements 2026*, p.7, https://www.myria.be/files/2026_MYRIA_Population_et_mouvements.pdf. Morocco 359,491; Italy 275,579; France 231,450; Netherlands 203,863; Turkey 171,322. These miss Belgian-at-birth children of naturalised parents, about 1.3M people across all origins.
- **Other rows:** GEN1_ONLY, from Eurostat `migr_pop3ctb` BE 2025.
- **Cross-check, Flanders only, 1 Jan 2026:** Maghreb origin 294,258; Turkish origin 177,393 (Statistiek Vlaanderen datawrapper `nT8mU`, page https://www.vlaanderen.be/statistiek-vlaanderen/bevolking/bevolking-naar-herkomst). Brussels (IBSA) and Wallonia (IWEPS) publish similar group tables. Summing the three regions would give national Maghreb and Turkish totals; this is not done here.

### Netherlands (NLD): 45 rows, year 2025, ALREADY_IN_SOURCE
- **Source:** CBS 85458NED, 1 January 2025, national row, taken from the project's own raw file `data/raw/nld/cbs_85458NED_2025.json`.
- **Totals:** herkomst outside the Netherlands is 5,141,838 of 18,044,027.
- **Top origins:** Turkey 468,726; Morocco 433,337; Suriname 367,771; Indonesia 352,259; Germany 342,649.
- **Omitted:** the aggregates former USSR, former Yugoslavia, former Czechoslovakia and Dutch Caribbean.

### Sweden (SWE): 55 rows, year 2025
- **Current source:** counts the foreign-born only.
- **Overlay:** SCB BE0101Q `FolkmForUrspCKMv2`, 31 Dec 2025, https://api.scb.se/OV0104/v1/doris/en/ssd/BE/BE0101/BE0101Q/FolkmForUrspCKMv2. Rows are foreign-born + Swedish-born with two foreign-born parents. When the parents were born in different countries, the father's country is used, so nobody is counted twice.
- **Total:** 2,936,840. A further 845,121 people have one foreign-born parent; they are excluded.
- **Top origins:** Syria 249,646; Iraq 218,199; Finland 187,938; Serbia incl. former Yugoslavia 127,187; Poland 118,706.
- **Mapping:** "Yugoslavia" (104,180) → SRB, flagged as mixed. Two small codes did not map (`QT` 6,377 and `ÖOF` 5,913, both below 0.1%).

### Norway (NOR): 42 rows, year 2026, ALREADY_IN_SOURCE
- **Source:** SSB 05183 (immigrants + Norwegian-born to immigrant parents) and 05184 (immigrants), 1 Jan 2026, https://data.ssb.no/api/v0/en/table/05183.
- **Top origins:** Poland 129,772; Ukraine 88,235; Lithuania 51,467; Syria 50,668; Somalia 44,744.

### Denmark (DNK): 41 rows, year 2026, ALREADY_IN_SOURCE
- **Source:** DST FOLK1C 2026Q1, https://api.statbank.dk/v1/data.
- **Totals:** 1,011,036 people: 780,954 immigrants and 230,082 descendants.
- **Top origins:** Turkey 68,235; Ukraine 58,682; Poland 56,612; Romania 47,211; Syria 46,303.

### Finland (FIN): 24 rows, year 2025, ALREADY_IN_SOURCE
- **Source:** StatFin 11rv, 31.12.2025, https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/vaerak/11rv.px.
- **Totals:** foreign background 660,800 (11.7%).
- **Top origins:** former USSR + Russia 129,622 (MERGED: USSR 114,779 → RUS); Estonia 51,165; Iraq 31,215; Somalia 27,999; Ukraine 25,065.
- **Note:** the FIN adapter sends "former Soviet Union" to `eeu.unspecified`, so the RUS row will not match the source.

### Switzerland (CHE): 56 rows, year 2025 (lower bounds)
- **Current source:** Census 2021 grid by birthplace. This counts the foreign-born only.
- **Overlay:** BFS STATPOP, `px-x-0103010000_425` (nationality × country of birth, permanent resident population, 2025), https://www.pxweb.bfs.admin.ch/pxweb/de/px-x-0103010000_425. Each row is people born in the country (any citizenship) + Swiss-born citizens of that country.
- **Not covered:** the naturalised Swiss-born second generation. BFS publishes migration status only from the Labour Force Survey (SAKE, population aged 15+), and only by broad group. About 41% of the 15+ population has a migration background (about 3.0M in 2024). Group table for 2022: https://www.bfs.admin.ch/asset/de/30165979.
- **Top origins:** Germany 436,278; Italy 374,519; Portugal 262,422; France 234,073; Kosovo 169,526; Turkey 116,047.
- **Caveat:** "born in" includes Swiss citizens born abroad. 128,721 of the Germany-born are Swiss citizens, some of them Swiss expatriates' children.

### Austria (AUT): 29 rows, year 2025
- **Current source:** Census 2021 grid by birthplace. This counts the foreign-born only.
- **Overlay:** Statistik Austria, Mikrozensus 2025. Two tables are used:
  - Tabellensammlung Migrationshintergrund 2025, table A1, https://www.statistik.at/fileadmin/pages/435/Tabellensammlung_Migrationshintergrund_2025.ods.
  - *Migration & Integration 2026*, figure "Bevölkerung mit Migrationshintergrund 2025 nach Geburtsland der Mutter und Zuwanderungsgeneration" (p.25), https://www.statistik.at/fileadmin/publications/Migration_Integration-2026.pdf.
- **Totals:** 2,553,637 people (gen1 1,901,236, gen2 652,401).
- **Turkey:** exact, 302,205.
- **Groups split by Eurostat `migr_pop3ctb` AT 2025 birthplace shares (DERIVED_SPLIT):**

  | Group | Gen1 (k) | Gen2 (k) |
  |---|---|---|
  | Former Yugoslavia outside the EU | 415.8 | 195.9 |
  | EU before 2004 + EFTA + GB | 293 | 47 |
  | EU 2004 accession | 264 | 77 |
  | EU 2007+ accession | 222 | 73 |
  | Afghanistan/Syria/Iraq | 156 | 35 |

- **Other rows:** "Sonstige Staaten" (gen1 383k, gen2 92k) is not split; its countries are GEN1_ONLY.
- **Top origins:** Turkey 302,205; Bosnia 278,645 (derived); Germany 231,266 (derived); Serbia 224,006 (derived); Romania 180,502 (derived).

### Italy (ITA): 17 rows, year 2025
- **Current source:** counts foreign citizens only.
- **Foreign citizens:** RCS 1 Jan 2025, from the project's raw file `data/raw/ita/Dati_RCS_cittadinanza_2025.zip`. The CSV has 5 rows per municipality × citizenship, so national sums are divided by 5; the result matches Romania 1.05M and the total 58.94M.
- **New Italians:** ISTAT, *I comportamenti familiari dei nuovi italiani* (December 2025), https://www.istat.it/wp-content/uploads/2025/12/Istat-I-comportamenti-familiari-dei-nuovi-italiani.pdf.
  - About 2,090,000 new Italian citizens lived in Italy at 31 Dec 2024, 1,790,000 of them of non-EU origin.
  - Figure 4 gives new Italians per 100 resident foreigners of the same origin. Albania 94 and Morocco 73 are stated in the text. The rest were read from the chart to about ±1: India 49, Egypt 48.5, Pakistan 31, Philippines 30.5, Bangladesh 24, Nigeria 21, Ukraine 12, China 7.
- **Top origins:** Romania 1,053,042 (no naturalisation ratio); Albania 804,367; Morocco 713,551; China 333,038; Ukraine 321,649.
- **Not covered:** children born Italian to naturalised parents.
- **Not found:** ISTAT's 2023 survey "Identità e percorsi di integrazione delle seconde generazioni" gives no national stock by origin.

### Spain (ESP): 36 rows, year 2025
- **Current source:** padrón 2022 by nationality. This counts foreign citizens only.
- **Overlay:**
  - First generation: Eurostat `migr_pop3ctb` ES 2025 (INE data). Foreign-born total 9,464,210.
  - Second generation: Miyar-Busto (2025), *Panorama Social* 41 (Funcas), cuadro 1 and p.29, from INE EPA 2024 microdata, https://www.funcas.es/wp-content/uploads/2025/09/Miyar_PS41.pdf. Spain-born with two foreign-born parents: 1,772,368. Mother's origin: Morocco 33%, Romania 9%. Other origins are shown only in a chart and are not allocated.
- **Top origins:** Morocco 1,750,836 (1,165,955 + 584,881); Colombia 978,041; Venezuela 692,316; Romania 680,694; Ecuador 468,751; Argentina 450,883.
- **Caveat:** birthplace rows for France, Germany, Switzerland, Venezuela, Argentina, Cuba, Uruguay, Mexico and others include many Spanish emigrants' children, who are ethnically Spanish. This is flagged in the notes.
- **Not found:** INE ECEPOV-2021 tables (https://ine.es/jaxi/Tabla.htm?tpx=55436) give parents' birthplace only as in Spain or abroad, with no country.

## Countries checked and left out (no rows)
- **Portugal:** Census 2021 and INE estimates have no parents' birthplace, and Eurostat has no country-of-birth detail for PT. The current source is already birthplace-based. Retornados born in Angola or Mozambique are a bigger error than the second generation (see `sources/PRT/source.yaml`).
- **Ireland:** the source is self-identified ethnicity (Census 2022), which already covers the second generation within ethnic categories.
- **Greece:** ELSTAT Census 2021 has citizenship and birthplace only. There is no official count of the Albanian-origin second generation or of naturalised people.
- **Luxembourg:** STATEC Census 2021 reports 73.7% of residents with a direct or indirect migration background, but I found no table by origin country (the RP2021 "arrière-plan migratoire" PDF did not download). The population is below 1M.
- **Japan:**
  - There is no official count of Japanese citizens of Korean or Chinese descent. MOJ naturalisation statistics by former nationality (`moj.go.jp/MINJI/toukei_t_minj03.html`) returned 403 here. A secondary report puts cumulative naturalisations at about 610,000 for all nationalities. Special permanent residents (Zainichi) are in the ISA nationality data the source already uses.
  - Nikkei Brazilians and Peruvians are already Brazil/Peru nationals with Nikkei overrides.
- **South Korea:** MOIS "지방자치단체 외국인주민 현황" counts naturalised citizens (about 235k in 2023) and children of foreign residents (about 290k), but I could not obtain the table by former nationality. Worth adding later, since there is no KOR adapter yet.
- **UK, Israel, Gulf, Russia, Latin America:** out of scope per the task. Brazilian and Argentine European or Levantine descent is ancestry, not migration, and has no census count.

## Reproduction
The rows were assembled from the downloaded tables by a throw-away script (not kept in the repo): SCB, SSB, DST, StatFin, BFS PX-Web and Eurostat through their APIs; Destatis and INSEE from their HTML tables; Statistik Austria from ODS; ISTAT and INSEE IMG1B from the project's raw files. Every figure in `note` can be re-derived from the cited tables.
