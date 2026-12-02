# White Latin Americans by European ancestry (owner: "not enough northern and western Europeans in Argentina/South America")

Files written: `taxonomy/overlays/latam_ancestry_2026.csv` (955 rows; 84 country/region units; shares sum
to 1 in every unit; every `group_id` is a leaf of taxonomy/groups.yaml). No code, groups.yaml or build was touched.
The file name does not match any pattern the pipeline reads (`overlay._rows` reads `latam_white_origin*.csv`,
`latam_selfid*.csv`), so it has no effect until the lead wires it in (section 5).

## 1. Short answer

**The complaint is right, and for a simple reason: since D-041 the map shows no European origins at
all for white Latin Americans.** Each country's whole white population is one Iberian-coloured leaf
(White Argentine 23.6M, White Brazilian 92.0M, White Chilean 8.7M, White Uruguayan 2.9M …). The
origin mix in `latam_white_origin.csv` (Italian 50% / Spanish 34% … for Argentina) is no longer used:
`overlay.white_latam` replaces it with `NATIONAL_WHITE[iso3]` for all 20 countries, and Argentina's
White Argentine group comes from `sources/ARG/national_targets.csv` via the `split_keep` settler rule,
which keeps it as one leaf. The only Germans, British, Swiss, Ukrainians and others in South America on
the map today are recent foreign-born migrants (Argentina: about 6,700 Germans, 4,900 English, 2,300
Irish).

**Recommendation: a hybrid, not a full switch.**

- In the immigrant-shaped countries (**Argentina, Uruguay, Brazil, Chile, Paraguay, Venezuela and
  Bolivia**), split the White <nationality> leaf by the regional shares in the CSV. The **colonial
  (pre-mass-immigration) share stays White <nationality>**: about 28% of Argentina's whites, 15% of
  Uruguay's, 63% of Brazil's, 80% of Chile's. The immigrant-descended share becomes origin leaves:
  Italian, Spanish, German, Polish, Ukrainian, Welsh, Croat and the rest.
- In **Colombia, Peru, Ecuador, Mexico, Costa Rica and Cuba**, keep the nationality label for everyone.
  The CSV has national rows for them, but the immigrant share is 3–8% (Cuba 18%, almost all Spanish).
  It has no regional anchor and would come out as scattered noise. Cuba's extra share would be "Spanish"
  inside an already Iberian colour, which adds little against an explicit owner decision.

Why the hybrid:

1. **It keeps D-041's intent.** Someone whose ancestors came from Spain in the 1600s is a White
   Argentine or White Chilean, not a "Spaniard". The owner rejected exactly that label.
2. **It shows the communities the owner is missing.** A great-grandchild of a Volga German in
   Entre Ríos, a Welsh settler in Chubut or a Dalmatian in Punta Arenas has a known primary origin. The
   US, Canada and Australia already show their whites this way: `unit_european` resolves "American" and
   "White, no ancestry" answers to the unit's stated ancestries.
3. **It matches self-identification.** In the only official origin survey (IBGE PME 1998), 83% of
   white Brazilians named "Brazilian" as an origin, but 15.7% also named Italian, 14.5% Portuguese,
   6.4% Spanish and 5.5% German.
4. **The colonial share is the least certain number** (±10 points). Keeping it as the nationality leaf
   means an error there does not invent "Spaniards".

If the owner instead wants a **full switch**, read the nationality row as `seu.spanish`
(`seu.portuguese` in Brazil; in Chile 0.9 `seu.spanish` + 0.1 `seu.basque_people` for the
18th-century Basque–Navarrese elite). The `note` column of those rows says so.

## 2. Method

- **Basis: share of ancestry, not "descendants".** Each share is the fraction of the white
  population's total European ancestry that traces to that origin. Someone with one Italian
  grandparent counts 0.25 Italian. This is the US ACS-style "ancestry share of all European ancestry"
  approach. Because each person is one dot, drawing every dot from these fractions gives the expected
  number of dots per origin. This is the same logic `resolve.unit_european` uses for "American". It also
  explains why every figure here is 2–5 times below community "descendant" claims, which count anyone
  with any ancestry from the group (table in section 4).
- **Two parts.** Each share is (a) a colonial or criollo part, stated explicitly as the nationality
  leaf, plus (b) the immigrant-descended part, split by net settlement. Net settlement is reconstructed
  from three things. First, arrivals by nationality: Argentina DNM 1857–1920 and Velez 1857–1940; Brazil,
  Levy 1974. Second, the return rate: about half of Italians, Spaniards and Irish went home or moved on.
  Third, census stocks of the foreign-born: Argentina 1895 and 1914, Uruguay 1908, Chile 1907, Venezuela
  1961. Early, rural, high-fertility colonists are weighted up and urban late arrivals weighted down: 1850s
  Irish, Swiss, Welsh and Volga Germans count for more per arrival than 1950s Italians.
- **Size of the immigrant part.**
  - Argentina: about 72% of white ancestry. Recchini de Lattes puts net migration 1857–1960 at
    5.1M, against a 1960 population of 20M and an 1869 population of 1.8M. That makes about
    55–60% of all Argentine ancestry immigrant-derived by 1960, and most of it is in today's
    self-identified whites.
  - Brazil: about 37%. Levy 1974 finds immigration gave about 15% of growth in 1890–1940, and
    immigrant-descended people are concentrated in the south and São Paulo.
  - Uruguay about 85%, Chile about 20%, Venezuela about 16%.
- **Regional rows** use exact geoBoundaries gbOpen ADM1 `shapeName`s:
  - Brazil: the cached `data/raw/adm1` file, typos included ("Rio de Jeneiro", "Rio Granda do Norte").
  - Argentina, Uruguay, Paraguay and Bolivia: fetched from gbOpen today ("Entre Rios" without the
    accent, "La Roja").
  - **Chile: gbOpen's Chile names are double-encoded UTF-8**, e.g. `RegiÃ³n de Los Lagos`, and
    `RegiÃ³n de La AraucanÃ­a` with an invisible soft hyphen. The CSV copies them byte-for-byte so
    `reg["shapeName"].isin(...)` matches. If geoBoundaries ever fixes the encoding, these 6 names must
    change.
- **Excluded from the European shares:**
  - Jews: the Jewish overlay handles them.
  - Lebanese, Syrians and Palestinians: MENA leaves, section 6.
  - Armenians: `iac`.
  - Japanese.
  - Mennonites in Paraguay, Bolivia and Mexico: already a separate `nwe.mennonite` group on the map.
  - Volga Germans have no leaf of their own and are shown as `nwe.german_people`.
- **Confidence:**
  - Brazil national: `medium`. It is anchored on PME 1998 and Levy 1974, and checked against both.
  - Everything else: `low`. The regional splits are judgement from settlement history, not counts.
  - The `source` column carries the specific evidence for each unit.

## 3. Per country

"People" = share × the current White <nationality> total on the map (data/stats, build of 2026-12-02).

### Argentina (White Argentine 23,574,438; currently 100% `edn.argentine`)

The national default is the provincial rows, weighted by a rough white population per province:

| Origin | Share of whites | ≈ people | Range |
|---|---|---|---|
| Italian | 33.7% | 7.9M | 28–40% |
| White Argentine (colonial criollo) | 27.9% | 6.6M | 20–35% |
| Spanish (post-1850 immigrants) | 23.0% | 5.4M | 18–28% |
| German (incl. Volga Germans, Brazilian Germans) | 3.5% | 0.84M | 2.5–5% |
| French | 2.4% | 0.56M | 1.5–3.5% |
| Basque | 2.3% | 0.54M | 1.5–4% |
| Polish | 1.1% | 0.25M | 0.6–1.5% |
| Swiss | 1.0% | 0.24M | 0.6–1.5% |
| Irish | 0.9% | 0.21M | 0.4–1.2% |
| Ukrainian | 0.9% | 0.21M | 0.5–1.2% |
| English / Scottish / Welsh | 0.6 / 0.3 / 0.1% | 144k / 61k / 21k | |
| Croat | 0.5% | 0.11M | |
| Portuguese, Danish, Russian, Austrian, Belgian, Dutch, Lithuanian, Slovene, Hungarian, Greek, Swedish, Czech, Bulgarian, Norwegian, Finnish | 0.0–0.4% each | | |

Northern and western Europeans (German, French, Swiss, British Isles, Low Countries, Nordic) come
to about 9.5% of white ancestry, about 2.2M dots' worth. Today there are about 25,000.

Regional pattern (share of the province's whites):

- **Misiones:** German 23.8%, Ukrainian 13.5%, Polish 10.3%, Swiss 3.2%, Swedish 2.0%. Criollo
  only 22%.
- **Entre Rios:** German (Volga) 9.9%, Swiss 3.0%, French 3.8%.
- **La Pampa:** German (Volga) 11.2%.
- **Chubut:** Welsh 7.7%.
- **Santa Cruz and Tierra del Fuego:** Croat 4.6%, Scottish 4.6%, English 3.1%.
- **Buenos Aires province:** Irish 1.8%, Basque 3.6%, Danish 0.6%.
- **Santa Fe:** Italian 44%, Swiss 3.2%.
- **Chaco and Formosa:** Ukrainian 5.9%, Czech 1.5%, Bulgarian 1.1%.
- **North-west** (Salta, Jujuy, Tucumán, Catamarca, La Rioja, Santiago del Estero): 60% criollo.

Sources:

- Dirección Nacional de Migraciones, arrivals 1857–1920 (5.24M; Italy 44.7%, Spain 30.6%, France
  4.2%, Russian Empire 3.1%, Austria-Hungary 1.7%, Germany 1.3%, UK 1.2%, Switzerland 0.7%), and
  Velez 1990, 1857–1940.
- 1914 census, Spaniards 829,701.
- 1895 census, Italians 12.5% of the population.
- Recchini de Lattes, net migration 5.1M.
- Avena et al. 2012, PLoS ONE 7:e34695: European ancestry about 65%, highest in Buenos Aires.
- Irish: Korol & Sabato 1981 (10,500–11,500 settlers) to MacKenna and Murray (45,000–50,000 arrivals,
  half of whom left).
- Volga Germans: about 20,000 arrivals 1878–1920, with very high fertility.
- Welsh: Williams 1975 (no more than about 2,300 migrants; about 10,000 of Welsh descent around Trelew
  at the time).
- Ukrainians: about 9% of Misiones' population (Wasylyk 1994).

Not used, because they are inflated "any descent" claims: Italian 25–30M, German 3.5M, Volga German
2–2.5M, Irish 0.5–1M, Croat 250–400k.

**Separate problem, not fixed here:** `split_keep` divides White Argentine and Mestizo with one
national fraction in every unit. Whites are therefore spread evenly over Argentina rather than
concentrated in the city of Buenos Aires and the Pampas, and mestizos in the north-west and north-east.
The regional shares above apply to whoever is White Argentine in each province. A regional white share
would be a separate fix, for example from Avena 2012's regional European ancestry, or LAPOP by region.

### Uruguay (White Uruguayan 2,948,226; currently 100% `edn.blanco_ury`)

National default: Italian 35.4%, Spanish 32.5%, White Uruguayan (colonial) 15.0%, Basque 4.9%,
French 4.4%, Portuguese/Luso-Brazilian 2.0%, German 1.5%, Swiss 1.2%. English, Russian, Polish,
Irish, Lithuanian, Hungarian, Scottish, Greek, Austrian and Belgian are each 0.1–0.7%.

Regional rows:

- **Colonia:** Swiss 6.7% (Nueva Helvecia); Italians include the Waldensians of Colonia Valdense.
- **Río Negro and Paysandú:** Russian 2.8% (San Javier), German 2.8%, English 1.9% (Fray Bentos).
- **Artigas, Rivera, Cerro Largo and Tacuarembó:** Portuguese/Luso-Brazilian 21.6%.

Sources:

- 1908 census: Italian-born 62,357, Spaniards about 54,000 of 181,222 foreigners.
- Montevideo 1843: French, largely Basque and Béarnais, the largest foreign group, about a third of
  the city (HAL "French immigration to Uruguay").
- No official survey asks European origin. ENHA 2006 and the 2011 census ask only *ascendencia*
  (white, Afro, Indigenous, Asian), which is used for the white share, not the split.

### Chile (White Chilean 8,679,974; currently 100% `seu.white_chl`)

National default: White Chilean (colonial, including Basque–Navarrese) 80.0%, Spanish (post-1850)
5.3%, German 3.4%, Italian 3.1%, French 2.4%, Croat 1.6%, English 1.2%, Basque (post-independence)
0.8%, Swiss 0.6%, Scottish 0.5%, Irish 0.3%. Greek, Dutch, Polish, Russian, Austrian and others are
each 0.1–0.2%.

Regional rows:

- **Los Lagos:** German 20.6%.
- **Los Ríos:** German 15.5%.
- **Araucanía:** Swiss 5.2%, German 5.5%, French 4.3%, Italian 3.0% (Capitán Pastene), Dutch 0.9%.
- **Magallanes:** Croat 18.5%, Scottish 4.6%, English 3.2%.
- **Antofagasta:** Croat 6.7%, English 2.2%, Greek 1.4%.
- **Valparaíso:** English 3.2%, German 3.7%, Italian 4.8%, French 3.2%.

Ranges:

- German nationally 2–5%; Los Lagos 12–25%.
- Croat nationally 1–2.5%; Magallanes 12–25%.
- Colonial 75–85%.

Sources:

- 1907 census: 134,524 foreign-born (4.1%); Europeans 2.2% of the population.
- Magallanes territorial census: about a third foreign-born, with Austro-Hungarian Dalmatians the
  main colony (Memoria Chilena).
- German colonization of Valdivia, Osorno and Llanquihue from 1846.
- Araucanía colonization 1883–1901.
- Chacón-Duque et al. 2018, Nat Commun 9:5388: Chilean European ancestry mainly Spanish, with a
  Basque signal.

Community claims are used only as ceilings: German 0.5–1M, French 0.8M, Croat 0.4–0.5M, British
0.35–0.7M, Basque "10–27% of Chileans". Colonial Basque ancestry, perhaps 8–10% of white Chilean
ancestry, sits inside White Chilean by the hybrid rule.

### Brazil (White Brazilian 92,021,035; currently 100% `edn.branco_bra`)

National default, from state rows weighted by 2022 white population:

| Origin | Share | ≈ people | Range |
|---|---|---|---|
| White Brazilian (colonial Portuguese/Azorean, unattributed) | 63.4% | 58.4M | 55–70% |
| Italian | 15.6% | 14.3M | 12–20% |
| Portuguese (post-1822 immigrants) | 7.8% | 7.1M | 5–11% |
| German | 5.9% | 5.4M | 4–8% |
| Spanish | 4.5% | 4.1M | 3–6% |
| Polish | 1.3% | 1.2M | 0.8–1.8% |
| Ukrainian | 0.4% | 0.34M | |
| French, Swiss, Russian, Dutch, Lithuanian, Hungarian, English, Austrian, Greek, Mennonite | 0.0–0.3% each | | |

States (share of the state's whites):

| State | White Brazilian | Italian | German | Polish | Ukrainian | Portuguese | Spanish |
|---|---|---|---|---|---|---|---|
| Rio Grande do Sul | 45 | 24 | 22 | 2.5 | | 3 | 2 |
| Santa Catarina | 45 | 24 | 24 | 3 | | 2 | 1 |
| Paraná | 53 | 17 | 9 | 7 | 3 | 5 | 4 |
| Espírito Santo | 52 | 30 | 10 | | | 5 | 2 |
| São Paulo | 50 | 25 | | | | 11 | 9 |
| Rio de Janeiro | 64 | | | | | 20 | |
| Mato Grosso, Mato Grosso do Sul, Rondônia | 69 | 12 | 10 | 2 | | | |
| North-east and North | 91 | | | | | 5 | |

Other figures: Paraná Dutch 0.6%; Rio de Janeiro Swiss 0.8% (Nova Friburgo).

Sources:

- **IBGE PME July 1998 origin supplement**, six metropolitan areas (Schwartzman 1999, Novos Estudos
  CEBRAP 55, table 5; Petruccelli 2000, IBGE Textos para discussão 3). Among whites: Brazilian 83.1%,
  Italian 15.7%, Portuguese 14.5%, Spanish 6.4%, German 5.5%, Arab 0.7%, Jewish 0.25% (multiple
  answers).
- Levy 1974: entries 1872–1972 ≥5.35M (Portuguese 31%, Italian 30%, Spanish 13%, Japanese 4.6%,
  German 4.2%); immigration about 15% of growth 1890–1940.
- Oliveira 2009, Estudos Históricos: over 41,000 Poles to Paraná 1871–1914.
- Encyclopedia of Ukraine: about 45,000 Ukrainians in Paraná by 1914, 130–150k (just under 2% of
  the state) later.
- 1940 census: 644,458 people spoke German at home.

The national result's ratio Italian : post-1822 Portuguese : Spanish : German = 15.6 : 7.8 : 4.5 : 5.9
is close to PME's 15.7 : 14.5 : 6.4 : 5.5. PME's "Portuguese" also covers colonial descent, which here
is White Brazilian. No national origin tabulation exists beyond PME: the origin question it tested
for the 2000 census was not adopted, and Petruccelli's IBGE 2000 study analyses the same PME data.

### Paraguay (White Paraguayan 1,242,482; currently `seu.white_pry` plus 38,724 Mennonites shown separately)

National default:

| Origin | Share |
|---|---|
| White Paraguayan (colonial) | 72.0% |
| German | 10.1% |
| Italian | 7.0% |
| Portuguese (Brazilian) | 3.0% |
| Spanish | 3.0% |
| Polish | 1.5% |
| Ukrainian | 1.5% |
| French | 0.8% |
| Russian | 0.5% |
| Swiss | 0.5% |

Regional rows:

- **Alto Paraná, Canindeyú and Amambay** (brasiguayos): German 20%, Italian 18%, Portuguese 8%,
  Polish 5%.
- **Itapúa:** German 21.3%, Ukrainian 8.5%, Polish 7.4%, Russian 2.1%.

Sources: 2002 census, 81,592 Brazil-born; settlement history of Hohenau, San Bernardino, Fram and
Encarnación. Low confidence, judgement.

### Bolivia (White Bolivian 625,688)

- National default: colonial 85%, Spanish 4%, German 4%, Italian 2.5%, Croat 2%.
- Santa Cruz, Beni and Pando: German 5.1%, Croat 4%.
- Mennonites are excluded (already 69,895 on the map). Low confidence.
- Apply it or not: the effect is a few tens of thousands of dots.

### Venezuela (White Venezuelan 11,966,149)

- National only: colonial Spanish/Canarian 84%, Spanish (1948–70s, largely Canarian and Galician)
  6.5%, Italian 5.0%, Portuguese (Madeiran) 3.5%, German 0.4% (Colonia Tovar), Corsican 0.2% (Carúpano).
- Basis: 1961 census, Italian-born 121,838, plus Spanish and Portuguese post-war stocks. Discounted for
  return migration and for the disproportionate emigration of European-descended Venezuelans since 2015.
- Recommended for application: about 1.9M dots would show the well-known Italian and Portuguese
  communities.
- No regional row, because I found no census tabulation by state. If applied, the shares spread evenly.
  A later relocate to Caracas, Miranda, Carabobo and Aragua would be better.

### Colombia, Peru, Ecuador, Mexico, Costa Rica, Cuba (keep nationality labels)

National rows only (informational):

| Country | Colonial | Main immigrant origins |
|---|---|---|
| Colombia | 97% | Spanish 1.0%, Italian 0.8%, German 0.6% |
| Peru | 92% | Italian 3% (Ligurians), Spanish 2%, German 1% (Pozuzo) |
| Ecuador | 95% | |
| Mexico | 94% | Spanish 3% (incl. 1939 exiles), French 1% |
| Costa Rica | 88% | Spanish 4.2%, Italian 3.7% |
| Cuba | 82% | Spanish 16.2% (1902–1931 immigration, about 257,000 Spain-born in 1931) |

Basis: Chacón-Duque et al. 2018 (CANDELA) finds European ancestry in Mexico, Colombia and Peru
overwhelmingly Spanish, and foreign-born shares were historically about 1%. Mennonites in Mexico are
already shown (74,122).

## 4. Inflated claims compared with what is used

| Group | Community or embassy claim | This table (ancestry-equivalents) |
|---|---|---|
| Italian-Argentines | 25–30M | 7.9M |
| German-Argentines | 3.5M | 0.84M |
| Volga German Argentines | 2–2.5M | inside German |
| Irish-Argentines | 0.5–1M | 0.21M |
| Welsh-Argentines | 50–70k | 21k (any-descent about 50k is plausible) |
| Croat-Argentines | 250–400k | 113k |
| Italian-Brazilians | 30M+ | 14.3M |
| German-Brazilians | 5–12M | 5.4M |
| Polish-Brazilians | 1.8–3M | 1.2M |
| Ukrainian-Brazilians | 0.5–0.6M | 0.34M |
| German-Chileans | 0.5–1M | 0.29M |
| Croat-Chileans | 0.4–0.5M | 0.14M |
| British-Chileans | 0.35–0.7M | 0.17M (English, Scottish, Irish, Welsh) |
| French-Chileans | 0.8M | 0.20M |

An "any descent" figure is typically 2–4 times the ancestry-equivalent figure in mixed populations, so
most claims are consistent in order of magnitude. The French-Chilean and Volga German claims are not.

## 5. Interaction with the White <nationality> labels, and how to wire it

- **Where it applies.** The rows describe the people in the nationality leaf only. They do not change
  the white share (`latam_selfid.csv`) or the mestizo groups.
- **Simplest implementation, with no new mechanism.** Translate each CSV unit into one `convert` row:
  - `place_type admin1`;
  - `place_name` = the region. For `*`, use all of the country's ADM1 names that have no row of their
    own, joined with `|`. Argentina and Brazil need no `*` row, because every province or state has one.
  - `from_group` = the nationality leaf;
  - `share_of_from` = 1 − the nationality row's share;
  - `to_mix` = the other rows.

  Convert runs after `white_latam` and `minorities`, so it also catches whites added by the overlay.
  The Jewish overlay runs last and then draws on these European groups, which is correct. A full switch
  is the same with `share_of_from` = 1 and the nationality row read as Spanish or Portuguese.
- **Brazil's census crosswalk** (`COR|branca` → `edn.branco_bra`) and Argentina's `split_keep` both
  produce the nationality leaf before overlays, so a convert step catches both.
- **Migrants abroad.** People counted abroad by birthplace (migrant stocks, `migrants.py`) take the
  origin country's build mix (`pipeline/origin.py`). After the switch, Argentine-born people in Spain or
  Brazilians in Portugal would partly become Italian, German and other dots.
  - Option 1: accept this. They do have those ancestries.
  - Option 2, recommended for consistency with D-041: add `diaspora_overrides` rows for the main pairs
    (ESP–ARG, ESP–URY, ITA–ARG, USA–BRA, PRT–BRA, ESP–VEN, ESP–COL …) that keep the white part as the
    nationality leaf. These pairs already exist for Venezuelans in other Latin American countries.

  Census ancestry answers ("Argentinian" in Australia, Canada and Britain) and US White Hispanics by
  stated origin map straight to the nationality leaf through crosswalks and are unaffected.
- **Colours.** The origin leaves keep their own family colours: Italian under Southern European, German
  under north-western, Ukrainian under Eastern. The northern and western European share therefore becomes
  visible exactly where the owner expects it: southern Brazil, southern Chile, Misiones, Entre Ríos,
  La Pampa and Chubut.

## 6. What I could not source, plainly

- **Argentina has no ancestry question.** No census since 1914 tabulates the foreign-born by
  nationality *and* province in a form I could reach. The provincial splits are judgement from
  settlement history, anchored on national arrival totals. The colonial share (28%) is my
  reconstruction from Recchini's net migration and population growth; I could not reach the full text
  of the Lattes/Recchini counterfactual (CEPAL returned 403).
- **Uruguay's 2006 ENHA and 2011 census ask *ascendencia* (race), not European country.** No official
  European split exists. Its split rests on the 1908 census and the 19th-century French/Basque record.
- **Brazil:**
  - PME 1998 covers six metro areas only.
  - The IBGE "Brasil 500 anos" immigration tables were behind a bot wall. Levy 1974 was used instead.
  - State splits are judgement checked against PME, Levy, the Polish and Ukrainian counts for Paraná,
    and the 1940 German home-language count.
- **Chile:** the national breakdown of the 1907 census by nationality could not be retrieved, only the
  totals (134,524 foreign-born; Europeans 2.2%). Croat arrivals ("about 58,000") come from a
  Wikipedia statement without a census behind it, and were not relied on.
- **Volga Germans** rest on press and community sources (about 20,000 arrivals; 1,003 in Entre Ríos at
  the end of 1878). No academic count was reached; Göttig's work is the lead.
- **Not done, and noted for follow-up:**
  - Boers of Sarmiento (Chubut) and Afrikaners in Araucanía: `edn.afrikaner`, a few thousand at most.
  - A Galician/Canarian split of the Spanish share. About half of Spanish immigrants to Argentina,
    Uruguay and Cuba were Galician. Using `seu.galician` should follow the Spain rule (26.5%
    self-identification), not ancestry.
- **MENA gap (outside this CSV).** Argentina shows only about 1,400 Syrians and no Lebanese, against
  141,622 Ottoman arrivals in 1857–1920. Uruguay, Colombia and Mexico show none. Venezuela shows about
  20,000. Brazil (1.38M Lebanese) and Chile (350,000 Palestinians) are covered. Arab-descended Argentines
  and Colombians would need rows in `minorities.csv`. The same applies to Armenian-Argentines (about 1,000
  on the map; community estimates 70–135k).

## Summary

- The map shows white South Americans as one nationality leaf per country, so northern and western
  Europeans are invisible apart from recent migrants.
- The new CSV splits each White <nationality> group into a colonial share, kept under the nationality
  label, and immigrant origins by region. Examples:
  - Argentina: about 34% Italian, 23% Spanish, 3.5% German, 2.4% French, 2.3% Basque, about 1% each
    Swiss, Irish, Polish and Ukrainian. Welsh are 7.7% in Chubut.
  - Brazil: 15.6% Italian, 5.9% German (22–24% in Rio Grande do Sul and Santa Catarina), 1.3% Polish.
  - Chile: German 21% in Los Lagos, Croat 18.5% in Magallanes.
- Recommendation: apply it to Argentina, Uruguay, Brazil, Chile, Paraguay, Venezuela and Bolivia as
  convert rows, keeping the colonial share as White <nationality>. Keep nationality labels in Colombia,
  Peru, Ecuador, Mexico, Costa Rica and Cuba. Optionally pin migrants abroad to the nationality leaf with
  diaspora overrides.
