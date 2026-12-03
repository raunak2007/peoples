# Regional identities abroad, and how to show White Latin Americans

**Owner:**

- "Remember to reflect all of them in the diaspora if accurate. For example Basques show up in Argentina and
  Uruguay, but Catalans do not."
- "We just have the whites in latam as 'White Cuban/Colombian/Venezuelan' etc., not sure how best to handle."

**File written:** `taxonomy/overlays/convert_zz_regional_abroad.csv`, 23 rows. No code, groups.yaml or existing
overlay was edited, and no build was run.

Validation:

- Every `from_group` and `to_mix` id is a current leaf of groups.yaml, or one of the five leaves proposed in
  `taxonomy/proposed/subethnic_new_leaves.csv`: `seu.asturian`, `seu.aragonese`, `seu.balearic`,
  `seu.navarrese` and `seu.venetian`.
- Shares are in (0, 1].
- 22 rows use place_type `*`. The one admin1 name, `Rio Grande do Sul`, is the exact gbOpen shapeName already used in
  convert_zlatam_ancestry.csv.

## 1. The rule, stated once

**A person of regional origin gets the regional leaf only at the home identity rate; otherwise they stay Spanish or
Italian.** The rates are the home rows already on the map:

| Leaf | Rate | Home row |
|---|---|---|
| Galician | 0.265 | convert_rest.csv (CIS 3437) |
| Catalan | 0.434 | convert_rest.csv (CEO 2026) |
| Basque | 0.43 (Basque Country), 0.22 (Navarre) | convert_rest.csv |
| Canarian | 0.524 | convert_rest2.csv |
| Andalusian | 0.267 | convert_rest2.csv (policy flag) |
| Valencian | 0.072 | convert_rest2.csv |
| Asturian | 0.196 | convert_subethnic.csv (new leaf) |
| Aragonese | 0.161 | convert_subethnic.csv (new leaf) |
| Balearic | 0.294 | convert_subethnic.csv (new leaf) |
| Navarrese | 0.162 of Navarre-born, besides 0.22 Basque | convert_subethnic.csv (new leaf) |
| Venetian | 0.29 | convert_subethnic.csv (new leaf) |
| Friulian | 0.20 | convert_rest.csv |
| Sardinian | 0.398 | convert_rest2.csv |
| Corsican | 0.54 | convert_rest.csv |

Each row has `share_of_from = Σ over home regions (share of the Spanish- or Italian-origin people from that region × that region's rate)`.
`to_mix` holds the per-leaf terms. The rate is applied to ancestry-equivalents, the same basis as
convert_zlatam_ancestry.csv: someone with one Galician grandparent counts 0.25 Galician origin and then 0.265 of
that.

**Known exception, not changed here.** convert_zlatam_ancestry.csv gives **Basque** (Argentina 2.3%, Uruguay
4.9%, Chile 0.8% of whites) and **Corsican** (Venezuela 0.2%) at the full ancestry share, with no identity rate. Under
the rule above, the Basque leaf in those countries is about 2.3 times too large (1 / 0.43). I left it alone for three
reasons:

1. The owner cited it as the thing that already works.
2. Basque diaspora identity is unusually organised: Argentina's network of euskal etxeak is the largest outside the
   Basque Country.
3. That file belongs to D-047.

If the lead wants strict consistency, add rows that convert `seu.basque_people` back to Spanish/French at 0.57 in
ARG/URY/CHL, and `seu.corsican` to French at 0.46 in VEN. In the countries I added (CUB, MEX, PRI, BRA, VEN), Basques
and Corsicans follow the rule.

## 2. Source for regional origin: Spain's PERE, by country

INE, *Padrón de Españoles Residentes en el Extranjero*, 1 January 2026. I fetched it through the INE API, per country.

- **Table 71121**: Spanish nationals by country of residence × province of inscription. Someone born abroad is
  inscribed in the municipality of a parent or ancestor, so for old emigrant countries this table maps where the
  descendants come from.
- **Table 71122**: Spain-born nationals × province of birth.

Regional shares (%; table 71121 unless marked):

| Country | Galicia | Asturias | Canarias | Catalonia | Basque Country + Navarre | Andalusia | Madrid | Base |
|---|---|---|---|---|---|---|---|---|
| Argentina | 35.2 | 7.0 | 1.1 | 7.0 | 5.1 | 13.7 | 6.2 | 543,971 |
| Uruguay | 58.4 | 5.3 | 3.2 | 6.3 | 5.5 | 3.9 | 6.4 | 77,365 |
| Brazil | 36.3 | 1.5 | 1.1 | 9.5 | 1.4 | 21.5 | 11.6 | 147,576 |
| Cuba | 28.3 | 9.8 | 42.4 | 1.9 | 1.0 | 2.8 | 2.1 | 181,384 |
| Venezuela (71122) | 28.4 | 3.8 | 41.2 | 4.5 | 3.9 | 3.2 | 4.7 | 38,586 |
| Mexico (71122) | 13.6 | 9.4 | 1.3 | 15.8 | 8.2 | 8.4 | 17.6 | 19,322 |
| Chile (71122) | 6.9 | 5.3 | 2.5 | 18.7 | 9.5 | 8.8 | 19.9 | 7,780 |
| Switzerland (71122) | 31.1 | 2.9 | 1.5 | 13.8 | 3.2 | 11.9 | 12.6 | 54,287 |
| Germany (71122) | 8.8 | 2.5 | 3.2 | 18.1 | 4.2 | 19.7 | 14.3 | 85,054 |
| France (71122) | 6.7 | 1.9 | 1.2 | 16.8 | 8.6 | 16.7 | 8.6 | 146,259 |
| UK (71122) | 9.2 | 2.3 | 4.0 | 17.8 | 6.0 | 14.7 | 20.5 | 91,645 |
| Belgium (71122) | 4.5 | 11.1 | 3.2 | 18.6 | 4.0 | 15.8 | 14.0 | 35,936 |
| Netherlands (71122) | 9.4 | 2.8 | 3.6 | 18.1 | 4.3 | 18.5 | 15.1 | 17,567 |
| Andorra | 7.6 | 1.1 | 0.4 | 60.2 | 1.8 | 9.5 | 3.6 | 28,240 |

The table matches the history the owner described: Galicians in the Río de la Plata (Uruguay 58%), Canarians in Cuba
and Venezuela, Asturians and Cantabrians in Mexico (Cantabria 9.1% in 71121), Galicians in Switzerland, Asturians in
Belgium, and Catalans in Andorra.

**Choice of table:**

- **71121 for Argentina, Uruguay and Brazil.** The waves are old, so nationals there are mostly inscribed
  descendants.
- **71122 for Venezuela, Mexico, Chile and Europe.** Table 71121 there is inflated by Madrid registrations (Mexico 37%,
  Chile 27%). Those are returned naturalised Latin Americans and default inscriptions, not ancestry. Spain-born people
  are also the right base for recent emigrants in Europe.
- **Madrid stays in the base.** Its share is unattributable, so it stays Spanish. This is conservative.
- **Not used for Colombia, Peru, Ecuador, Bolivia, Paraguay or the Dominican Republic.** PERE there is dominated by
  returnees: Colombia is 53% Madrid, Peru 50%. Their Spanish share stays Spanish.

## 3. Rows by country

People are estimates on the current map (data/stats, build of 2026-12-02); the build will differ slightly.

### Task 1: Spanish regional origins in Latin America

`from seu.spanish`, place `*`. These rows act on the Spanish leaf that convert_zlatam_ancestry.csv creates (ARG, URY,
BRA, CHL, VEN), or that the split rows below create (CUB, MEX, PRI).

| Country | Share | ≈ people | Largest leaves | Basis |
|---|---|---|---|---|
| Argentina | 0.2008 | 1.09M | Galician 532k, Andalusian 209k, Catalan 174k, Asturian 78k, Canarian 34k, Balearic 33k | 71121; Basque Country and Navarre left out of the base (Basques have their own zlatam leaf) |
| Uruguay | 0.2422 | 228k | Galician 154k, Catalan 27k, Canarian 17k | 71121, same exclusion |
| Brazil | 0.2159 | 901k | Galician 401k, Andalusian 240k, Catalan 173k | 71121 |
| Chile | 0.1749 | 88k | Catalan 45k, Andalusian 13k, Galician 10k | 71122, same exclusion |
| Venezuela | 0.3475 | 288k | Canarian 179k, Galician 62k, Catalan 16k, Basque 13k | 71122 |
| Cuba | 0.2618 | 256k | Galician 99k, Canarian 62k, Asturian 46k, Catalan 19k | historical shares (below) |
| Mexico | 0.1969 | 77k | Catalan 27k, Galician 14k, Basque 12k, Asturian 7k | 71122 |
| Puerto Rico | 0.3134 | 11k | Catalan 3.7k, Canarian 2.1k, Balearic 1.2k | historical shares (below) |

Notes on these rows:

- **Galicians in Buenos Aires.** The owner's example is right: Galicians are the largest single regional group in
  every Río de la Plata row.
- **Within-country placement.** The rows are national (`*`), so the regional leaves follow each country's Spanish leaf
  province by province, wherever zlatam's provincial shares put it. I found no source of regional origin by province of
  residence; consulate-level CERA was not reached.
- **Cuba.** PERE 2026 gives Canarias 42%, but it also counts descendants of colonial-era Canarians, who stay White
  Cuban under the hybrid. The immigrant share is the 1902–1931 wave (780,400 Spanish arrivals). For that wave I used
  shares built from three figures:
  - Spaniards resident in Cuba in 1900 by region (Naranjo Orovio & Iglesias): Galicia 28.6, Asturias 23.7,
    Canarias 15.7, Catalonia 5.3, Andalusia 4.8, Basque 2.6.
  - Galicians about 40% of Spanish immigration 1882–1930 (Naranjo Orovio).
  - Asturians 24% to 33% of Spanish residents (López Civeira).

  Shares used: Galicia 38, Asturias 24, Canarias 12, Catalonia 4.5.
- **Puerto Rico.** PERE counts Puerto Rico under the USA, so the shares are judgement (low confidence): Catalonia 25,
  Asturias 15, Galicia 12, Balearics 12, Canarias 12, Basque 6, Navarre 2. They draw on:
  - Cifre de Loubriel (1964, 1975) on Catalan, Balearic and Canarian settlers;
  - the origins of late-19th-century San Juan merchants (Asturians 26%, Basques 24%, Galicians 17%, Mallorcans 12%,
    Catalans 10%);
  - the Catalan majority among Ponce and Mayagüez merchants.

### Task 2: Immigrant/colonial split, extended

`from` = the NATIONAL_WHITE leaf, place `*`. The method and shares are those of latam_ancestry.md, whose national rows
for these countries are in `latam_ancestry_2026.csv`. They were informational until now.

| Country | From | Immigrant share | ≈ people | Main origins | Colonial share kept |
|---|---|---|---|---|---|
| Cuba | edn.blanco_cub | 0.1799 | 1.09M | Spanish 978k, French 37k, Italian 24k | 82% White Cuban |
| Costa Rica | seu.white_cri | 0.12 | 225k | Spanish 80k, Italian 70k, German 30k | 88% |
| Peru | edn.blanco_per | 0.08 | 234k | Italian 88k, Spanish 59k, German 29k | 92% |
| Mexico | seu.white_mex | 0.06 | 782k | Spanish 391k, French 130k, Italian 78k, German 78k | 94% |
| Puerto Rico | edn.white_pri | 0.085 | 45k | Spanish 29k, French 7k (incl. 2.1k of Corsican origin who are not Corsican-identifying), Italian 3k, Corsican 2.9k | 91.5% |

Puerto Rico is new. Its immigration wave came under the Real Cédula de Gracias (1815–1898) and the early US period.
Spain-born residents were 19,686 in 1897, against about 590k whites in 1899. Corsicans settled the coffee highlands
(Yauco, Adjuntas, Utuado). Corsican-origin ancestry (1%) is split by the Corsica rate: 0.54 Corsican, 0.46 French.

**Not split (kept 100% nationality):**

- **Colombia** (immigrant share 3%) and **Dominican Republic.** The foreign-born never exceeded about 1% in Colombia.
  Dominican foreign-born populations were dominated by Haitians and British West Indians. Dominican Canarians
  (1680s–1760s) are colonial stock, and the Sosúa Jews are handled by the Jewish overlay.
- **Ecuador and Central America** (not asked; 5% or less).

**Venezuela.** convert_zlatam_ancestry.csv already splits Venezuela nationally. I did not touch `edn.blanco_ven`, so
nothing is converted twice. My Venezuela row only splits the Spanish leaf zlatam creates.

Regional placement in Venezuela (Caracas, Miranda, Carabobo, Aragua) is **not possible from a convert file**, for two
reasons:

- An admin1 row from `edn.blanco_ven` would mark those states as covered, so zlatam's `*` row would skip them.
- An admin1 row from `seu.spanish` runs before zlatam's `*` row has created the Spanish leaf.

It needs a `relocate_*.csv` row for seu.spanish, seu.italian_people and seu.portuguese, with a state-level census
source, which I did not find.

### Task 3: Regional identities elsewhere

**Spanish emigrants in Europe and Andorra** (`from seu.spanish`, `*`, table 71122). Spanish migrants already carry
Spain's average regional mix through origin.py. Each row therefore adds only the identifiers still missing: the target
is Spanish-origin people × Σ(regional share × rate).

| Country | Share | ≈ people added | Largest additions |
|---|---|---|---|
| Switzerland | 0.1140 | 11.4k | Galician 7.6k (1.9k → 9.5k), Catalan 2.2k |
| Germany | 0.0555 | 10.4k | Catalan 5.0k, Galician 1.7k, Balearic 1.2k, Asturian 1.1k |
| France | 0.0600 | 28.1k | Catalan 9.9k, Basque 8.0k, Aragonese 3.0k, Galician 1.3k |
| United Kingdom | 0.2074 | 27.2k | Catalan 10.1k, Andalusian 5.1k, Galician 3.2k, Basque 3.1k, Canarian 2.7k |
| Belgium | 0.0931 | 5.9k | Catalan 2.9k, Asturian 1.6k |
| Netherlands | 0.2093 | 17.8k | Catalan 6.7k, Andalusian 4.2k, Galician 2.1k |
| Andorra | 0.3280 | 7.4k | Catalan 5.9k |

Notes:

- **United Kingdom and Netherlands.** Their Spaniards come from census write-ins or birthplace crosswalks with no
  regional mix, so the whole target is added.
- **France.** Its Catalan and Basque leaves include the home rows for Pyrénées-Orientales and Pays basque nord. The
  migrants' existing share of those two leaves was estimated from Germany's per-Spaniard ratio (low confidence).
  - These Catalans are Spain-born.
  - North Catalans born in Pyrénées-Orientales and living elsewhere in France, and descendants of the 1939 Retirada,
    have no source.
- **Andorra.** Andorrans keep their own leaf (`seu.andorran`, 40k); it is not touched. Only the Spanish residents
  (60% inscribed in Catalonia) are converted.

**Italian regional origins** (`from seu.italian_people`):

| Row | Share | ≈ people | Basis |
|---|---|---|---|
| BRA admin1 Rio Grande do Sul | 0.1656 | 339k: Venetian 321k, Friulian 18k | Serra Gaúcha colonists: Veneto 54%, Lombardy 33%, Trentino 7%, Friuli 4.5% (De Boni & Costa 1984). Talian is listed as Brazilian heritage (IPHAN 2014) |
| BRA `*` (rest of Brazil) | 0.0779 | 962k: Venetian 790k, Friulian 148k, Sardinian 23k | 1870–1959 arrivals: Veneto 26.6%, Friuli-Venezia Giulia 5.8%, Sardinia 0.4%, with Rio Grande do Sul removed; 1876–1920 Veneto 365,710 of 1.24M (Annuario statistico della emigrazione 1876–1925) |
| ARG `*` | 0.0221 | 153k: Venetian 110k, Friulian 35k, Sardinian 8k | Baily: Veneto (incl. Friuli) 7.2% of 1876–1915 arrivals; 1950s 13% Veneto and Friuli. Shares used: Veneto 5.5, Friuli 2.5, Sardinia 0.3 (judgement) |

Notes:

- **Size.** Venetians abroad come to about 1.2M, about as many as the 1.23M Venetian identifiers in Veneto. That is the
  literal result of the rule. If the lead finds it too much, keep only the Rio Grande do Sul row: Talian and Venetian
  identity are anchored there, while in São Paulo, Italian descendants are mostly 4th or 5th generation.
- **Sicilians.** There is no Sicilian leaf: the subethnic agent did not add one. Sicilians therefore stay Italian in the
  US, Argentina and Australia.

**Already present, so no row was written:**

- **Basques in the US.** They come from ACS ancestry and the W|Basque write-in in sources/USA/crosswalk.csv, placed by
  tract: California 7.7k, Idaho 5.7k, Nevada 3.5k, about 31–34k in all.
- **Basques in Chile.** They are in convert_zlatam_ancestry.csv (0.8% post-independence); the colonial Basque–Navarrese
  are inside White Chilean.
- **Basques in Mexico** come from the new Mexico row (12k).

## 4. Double counting and order

- **Order of rows.** `overlay.convert` reads the convert files in sorted order. This file sorts last, after
  convert_zlatam_ancestry.csv. All `*` rows run after all regional rows, in file order. So:
  - zlatam's admin1 and `*` rows create the Spanish and Italian leaves first;
  - in Cuba, Mexico and Puerto Rico, my White→origins row comes before my Spanish→regional row in the file;
  - the Rio Grande do Sul admin1 row runs after zlatam's Brazil admin1 rows.
- **No overlaps.**
  - No other convert file has rows for CUB, MEX, CRI, PER, PRI, AND, CHE, DEU, BEL or NLD.
  - GBR (convert_multiracial.csv) and FRA (convert_rest*.csv) rows use other `from_group`s.
  - ESP and ITA rows (home and internal diaspora) are untouched.
  - `edn.blanco_ven`, `edn.argentine` and the other zlatam `from` groups are not used here.
- **Small overlap 1: Spain-born migrants in Latin America.** They already carry Spain's average regional mix, and the
  national `*` rows then convert part of their remaining Spanish leaf as well. In Argentina these are about 76k
  Spain-born against 5.4M zlatam Spaniards, so the effect is a fraction of a percent.
- **Small overlap 2: new leaves in Europe.** After the subethnic leaves are merged, Spain's own mix will contain
  Asturian, Aragonese, Balearic and Navarrese, so Spanish migrants in Europe will already carry about 0.5% of them. My
  Europe rows assumed 0 for those leaves. The overcount is at most a few hundred people per country. Recompute the
  Europe shares after the next build if exactness matters.
- **Dependency on the new leaves.** `convert` drops non-leaf ids from `to_mix`, renormalises the rest and keeps
  `share_of_from`. **If subethnic_new_leaves.csv is not merged, the other leaves would be inflated.** In that case lower
  the shares to:

  | Country | Share without the new leaves |
  |---|---|
  | ARG | 0.1780 |
  | URY | 0.2237 |
  | BRA | 0.2083 |
  | CHL | 0.1541 |
  | VEN | 0.3358 |
  | CUB | 0.2079 |
  | MEX | 0.1692 |
  | PRI | 0.2455 |
  | CHE | 0.1004 |
  | DEU | 0.0373 |
  | FRA | 0.0412 |
  | GBR | 0.1911 |
  | BEL | 0.0476 |
  | NLD | 0.1948 |
  | AND | 0.3188 |
  | BRA Italian, Rio Grande do Sul | 0.0090 |
  | BRA Italian, `*` | 0.0139 |
  | ARG Italian | 0.0062 |

- **Andalusian policy flag.** If the lead drops `seu.andalusian`, also drop its weights here and lower the shares by
  that weight.
- **Migrants of these countries abroad.** origin.py takes a country's built mix, so after this file Argentine-born
  people in Spain will partly become Galician, Venezuelan-born people in Canarias partly Canarian, and so on. This is
  plausible, but latam_ancestry.md §5 already recommends `diaspora_overrides` rows to keep emigrants' white share as the
  nationality leaf. The same applies here.

## 5. Not done, and why

- **Italian regions abroad by AIRE.** ISTAT and the Ministry publish AIRE by region and by country separately. I found
  no region × country table online (Fondazione Migrantes has it in print).
  - Sardinians and Friulians in Germany, Switzerland, Belgium and France therefore keep Italy's average mix, which
    origin.py already applies.
  - There are no Venetian or Sicilian rows for the US, Australia or Canada: no source gives regional origin for these
    ancestry populations, and Canada's census "Sicilian" answer maps to Italian because no leaf exists.
- **Spanish regional identity in the USA, Australia and Canada.** These Spaniards come from self-reported ancestry, and
  the census offered Basque and, in Australia, Catalan as answers; few chose them (Australia: Catalan 460). Imposing
  home rates would override self-report. The Isleños of Louisiana (Canarian, 1778–83) have no count.
- **Philippines.** The map has 66 Spaniards there; PERE has 6,360, with the Basque Country at 8.6%. Basque identifiers
  would be fewer than 300 people, so I wrote no row.
- **Bavarian or other German regional ancestry abroad.** There is no leaf, and no source gives regional origin by
  destination.
- **Point anchors** were not written. Examples: Chipilo (Venetian, Mexico), Pozuzo and Oxapampa (Tyrolean and German,
  Peru), San Vito (Italian, Costa Rica), Colonia Tovar (Venezuela). A point row from the national leaf would need the
  place's full mix, and the local white count is arbitrary at this scale.
- **Paraguay and Bolivia** Spanish regional split: the Spanish leaves there are 37k and 25k, and PERE is dominated by
  returnees.

## 6. How to present White Latin Americans: options and recommendation

The owner's question is what a White Colombian, Argentine or Cuban dot should *say*.

| Option | What a white dot is | For | Against |
|---|---|---|---|
| **A. Nationality only** (D-041 before D-047) | "White Argentine" everywhere | Matches how almost all respondents self-identify (IBGE PME 1998: 83% of white Brazilians name "Brazilian"); simple | Hides every immigrant community the owner asked for (Italians, Germans, Welsh, Galicians, Canarians); inconsistent with the US, Canada and Australia, whose whites are shown by ancestry |
| **B. Hybrid** (D-047, extended here) | Colonial-era descent = "White <nationality>"; immigrant-descended share = origin leaves (Italian, German, Spanish → Galician …) | Shows the communities with known origins; keeps the 400-year-old criollo stock from being called "Spanish"; same logic as the US "American/no ancestry" handling; an error in the uncertain colonial share cannot invent "Spaniards" | Two kinds of white leaf in one country; the colonial/immigrant line is a reconstruction (±10 points); it relies on judgement where no ancestry question exists |
| **C. Full ancestry** | Everyone by origin; colonial stock becomes Spanish or Portuguese | Single principle worldwide; no "nationality" leaves for a racial category | Labels 25M+ old-stock Mexicans, Colombians and Chileans as "Spaniards"; the owner rejected this in D-041; overwhelms the map with Iberian dots |
| **D. Nationality on the map, ancestry in the tooltip** | "White Argentine" dots; the side panel lists the origin mix | Truest to self-ID | Does not change what the map shows, which is the owner's complaint |

**Recommendation: B, applied by one explicit threshold, plus clearer naming.**

1. **Threshold.** Split a country when the immigrant-descended share is at least about 5% of its whites and an
   immigration record exists. After this file that means ARG, URY, BRA, CHL, PRY, BOL, VEN, CUB, CRI, PER, MEX and PRI.
   COL, ECU, DOM and Central America stay nationality-only.
2. **Rename the nationality leaves to say what they now are.** "White Argentine" becomes "Criollo Argentine" or
   "White Argentine (colonial descent)", and likewise elsewhere, in the leaf `name` or the legend only; ids stay. Then
   a reader sees "White Argentine (colonial)" next to "Italian" and "Galician" in Buenos Aires, and understands why
   both exist. Today the label reads as if it were all whites.
3. **Keep them in the Iberian colour family** under one legend heading, "White Latin American (colonial)". The origin
   leaves keep their own families, so northern and western Europeans in southern Brazil and Chile stand out.
4. **Abroad, keep nationality.** US White Hispanics by origin already map to the nationality leaf (WHITE|Argentinean →
   edn.argentine). Add `diaspora_overrides` so that Argentines in Spain or Brazilians in Portugal do the same, instead
   of inheriting the home country's origin mix.
5. **Apply the identity rule everywhere, Basques and Corsicans included** (section 1), or state the Basque exception
   in DECISIONS.md.

## Summary

- **Spanish regions in Latin America.** New national rows split the immigrant-descended Spanish leaf by region of
  origin, using Spain's 2026 register of Spaniards abroad (PERE) and, for Cuba and Puerto Rico, historical
  immigration shares. Each regional leaf is given only at its home identity rate.
  - Galicians: about 1.29M abroad in all; Argentina 532k, Brazil 401k, Uruguay 154k, Cuba 99k.
  - Canarians: Venezuela 179k, Cuba 62k.
  - Catalans: Argentina, Brazil, Chile, Mexico and Puerto Rico.
  - Asturians: Cuba, Argentina and Mexico.
- **Colonial/immigrant split extended** to Cuba (18%), Costa Rica (12%), Peru (8%), Mexico (6%) and Puerto Rico (8.5%,
  including 2.9k Corsicans). Colombia and the Dominican Republic stay nationality-only. Venezuela is not converted
  twice.
- **Europe.** Spanish emigrants in Switzerland, Germany, France, the UK, Belgium, the Netherlands and Andorra get the
  missing regional identifiers: Galicians in Switzerland, Catalans in Andorra and France. Venetians and Friulians are
  added in Brazil (Serra Gaúcha) and Argentina.
- **Already on the map.** US Basques come from ACS (Idaho, Nevada, California) and Chilean Basques from zlatam.
- **Open issues for the lead:**
  - The rows depend on the five new subethnic leaves being merged (fallback shares in section 4).
  - Andalusian is policy-flagged.
  - Basque and Corsican in convert_zlatam_ancestry.csv are at ancestry level, not identity level.
  - Venezuela's regional placement needs a relocate file.
  - Italian AIRE region × country data was not reachable.
- **Recommendation:** keep the hybrid, apply it by a stated threshold, and relabel the nationality leaves as
  "colonial descent". Keep nationality labels for Latin Americans abroad.
