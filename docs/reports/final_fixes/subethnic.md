# European sub-ethnicities (regional identities), task `subethnic`

## Final leaf ids (for the agent that handles these identities abroad)

| Leaf id | Name | Parent | Status | Home region(s) |
|---|---|---|---|---|
| `seu.asturian` | Asturian | seu.iberian | **new** (proposed) | Principado de Asturias (ESP) |
| `seu.aragonese` | Aragonese | seu.iberian | **new** | Aragón (ESP) |
| `seu.balearic` | Balearic (Mallorcan, Menorcan, Ibizan) | seu.iberian | **new** | Illes Balears (ESP) |
| `seu.navarrese` | Navarrese | seu.iberian | **new** | Comunidad Foral de Navarra (ESP) |
| `nwe.savoyard` | Savoyard | nwe.french | **new** | Savoie + Haute-Savoie (FRA) |
| `seu.venetian` | Venetian | seu.italian | **new** | Veneto (ITA) |
| `eeu.rusyn` | Rusyn | eeu.rusyns | existing; now also placed in Ukraine | Zakarpattia Oblast (UKR) |

The leaves already done before this task are listed in the request: Catalan, Basque, Galician, Valencian, Andalusian,
Canarian, Breton, Alsatian, Corsican, Sardinian and Friulian.

These were checked and **already exist as leaves with people on the map**, so nothing was added for them:

| Leaf | Map now |
|---|---|
| `nwe.scottish` | GBR 4.56M |
| `nwe.welsh` | GBR 2.77M |
| `nwe.cornish` | GBR 106k |
| `nwe.flemish` | BEL 5.66M |
| `nwe.walloon` | BEL 3.31M |
| `nwe.swiss_german` | CHE |
| `nwe.romand` | CHE |
| `seu.swiss_italian` | CHE |
| `seu.romansh` | CHE |
| `nwe.frisian` | NLD 277k, DEU 52k |
| `eeu.sorbian` | DEU 60k |
| `nwe.south_tyrolean` | ITA 314k |
| `seu.ladin` | ITA 21k |
| `nwe.valdotain` | ITA 20k |
| `eeu.silesian` | POL 517k, CZE 40k |
| `eeu.kashubian` | POL 146k |
| `eeu.moravian` | CZE 716k |
| `eeu.rusyn` | SVK 23k |
| `eeu.lemko` | POL 13k |
| `iac.gagauz` | MDA 109k |
| `nwe.finland_swede` | FIN 255k |
| `nwe.sami_people` | |
| `nwe.kven` | |
| `nwe.tornedalian` | |
| `eeu.cossack` | RUS 61k |
| `eeu.pomor` | RUS 2.5k |
| `eeu.csango` | |
| `seu.arbereshe` | |
| `seu.arvanite` | |
| `nwe.ulster_scots` | leaf exists; no GBR people (see below) |

## Files written

| File | Rows |
|---|---|
| `taxonomy/overlays/convert_subethnic.csv` | 7 home rows |
| `taxonomy/overlays/convert_subethnic_diaspora.csv` | 38 rows: ESP 19 (admin1), ITA 19 (admin2) |
| `taxonomy/proposed/subethnic_new_leaves.csv` | 6 leaves |

No code, groups.yaml or existing overlay was edited, and nothing was built.

- **Validation.** `from_group` and every `to_mix` id is either an existing leaf in groups.yaml or one of the proposed
  leaves. Every parent is an existing non-leaf node (seu.iberian, nwe.french, seu.italian). Every place name matches the
  cached geoBoundaries shapeName exactly after `strip()`:
  - ESP ADM1
  - ITA ADM2 (= regions)
  - FRA ADM2 (= departments)
  - UKR ADM1

  No place appears twice in a file, and all shares are in (0, 1].
- **File order.** `convert_subethnic.csv` sorts after `convert_rest*.csv` and before `convert_subethnic_diaspora.csv`, so
  the home rows act on the majority leaf left by the earlier rows (Basque in Navarre, earlier diaspora rows). The
  diaspora rows act on what the home rows leave.
- **Generator and logs.** The generator is
  `/tmp/claude-0/-home-user-peoples/131d9ac5-4963-5812-95fd-9812af017cd8/scratchpad/sub/gen/build.py`, with its log in
  `gen/build_log.txt` in the same folder.
- **Map counts used.** "Map now" counts come from the current `data/dots/*.parquet`, counted by region with the cached
  boundaries. They already include all existing overlays.

## 1. Home rows (convert_subethnic.csv)

| Place | From → to | Share | Source | Expected people |
|---|---|---|---|---|
| Principado de Asturias (admin1) | seu.spanish → seu.asturian | 0.196 | CIS 3409 (May 2023): únicamente asturiano 2.3 + más asturiano que español 17.3 (n=214) | 172k |
| Aragón (admin1) | seu.spanish → seu.aragonese | 0.161 | CIS 3409: 3.3 + 12.8 (n=211) | 161k |
| Illes Balears (admin1) | seu.spanish → seu.balearic | 0.294 | CIS 3409: 9.2 + 20.2 (n=163) | 222k |
| Comunidad Foral de Navarra (admin1) | seu.spanish → seu.navarrese | 0.2077 | CIS 3409: 9.6 + 28.7 = 38.2, minus the 22% already Basque (see below) | 84k |
| Savoie, Haute-Savoie (admin2) | nwe.french_people → nwe.savoyard | 0.30 | Ifop for R&PS 2025: "d'abord un Savoyard" 30% (Pays de Savoie, n=500) | 299k |
| Veneto (admin2) | seu.italian_people → seu.venetian | 0.29 | Demos & Pi, Osservatorio sul Nord Est (May 2020): 29% of Veneto residents choose the Region as their territorial identity | 1.23M |
| Zakarpattia Oblast (admin1) | eeu.ukrainian → eeu.rusyn | 0.010 | 2001 Ukrainian census: Rusyns about 10,100 of 1,010,100 Ukrainians in the oblast | 8.5k |

### The Spanish source: CIS 3409

CIS estudio 3409, *Estudio sobre identidades culturales, nacionales y europeas* (May 2023, CATI, n=7,643 Spanish
citizens 18+), question P10, which is the standard Linz-Moreno scale with the region's gentilicio.

- **Microdata.** I computed the regional distributions from the microdata (https://www.cis.es/documents/d/cis/MD3409),
  using the CIS regional weight PESOCCAA.
- **Why this survey.** It is the only recent survey that asks the only/more question in every region with one method.
- **Sample size.** The regional samples are small (157–214 in the four regions here), with a margin of error of about
  ±5–8 points, so confidence is medium or low.
- **Universe.** Spanish citizens, which is the population in seu.spanish.

| Region (CIS 3409) | only + more regional | n |
|---|---|---|
| Catalonia | 39.2 | 953 |
| Navarre | 38.2 | 157 |
| Basque Country | 37.6 | 306 |
| Galicia | 35.1 | 496 |
| Balearics | 29.4 | 163 |
| Canaries | 27.3 | 278 |
| Asturias | 19.6 | 214 |
| Andalusia | 18.6 | 1,336 |
| Aragón | 16.1 | 211 |
| Extremadura | 15.8 | 190 |
| Valencia | 12.7 | 782 |
| La Rioja | 11.8 | 76 |
| Cantabria | 10.1 | 179 |
| Castilla y León | 7.5 | 452 |
| Madrid | 7.4 | 1,208 |
| Murcia | 6.5 | 278 |
| Castilla-La Mancha | 4.9 | 345 |

Notes:
- **Asturias (low confidence).**
  - CIS 3409 gives 19.6%.
  - An older CIS regional study gives about the same: 2.0 + 17.2 = 19.2%.
  - The CIS 2012 postelectoral survey (estudio 2940, n=799) gives only 1.6 + 5.9 = 7.5%. I used the newest figure.
    The lead may prefer 0.075 (the Valencian row used the lowest available figure).
- **Aragón.** Cross-check: CIS estudio 1563 (Dec 1986) gives 3.4 + 15.2 = 18.6%.
- **Balearics.**
  - **What the survey measures.** It measures *Balearic* identity, not Catalan identity on Mallorca. I found no survey
    that asks for Catalan identity there. As with Valencians, the leaf is regional (`seu.balearic`, with Mallorcan,
    Menorcan and Ibizan as alt names), not `seu.catalan`.
  - **Cross-check.** Regio Plus for MÉS (2015), Mallorca: 26.4% "more Mallorcan than Spanish".
- **Navarre (low confidence).**
  - On this item Basque identifiers answer "Navarrese". In the microdata, 14 of the 60 only/more-Navarrese
    respondents voted EH Bildu, and so did 11 of the 15 "only Navarrese".
  - convert_rest.csv already converts 22% of seu.spanish in Navarre to `seu.basque_people`. Navarrese is therefore
    38.2 − 22.0 = 16.2% of the original Spanish. That is 0.162 / 0.78 = 0.2077 of what the Basque row leaves.
  - This assumes every Basque identifier is inside the only/more-Navarrese group, so it is conservative.
- **Savoyards.**
  - It is the same Ifop item and the same rule as the Breton (0.34) and Alsatian (0.31) rows. rest2.md held it back
    only because that brief named Bretons and Alsatians.
  - It applies to the two Savoy departments (France ADM2 = departments; neither name has the Indre-et-Loire NBSP
    trap).
- **Venetians (low confidence).**
  - No Linz-Moreno survey exists for Veneto. The Demos item asks for one main territorial identity (city, region,
    Nord Est, North, Italy, Europe, world), and 29% chose the Region. This is the same kind of item as the Sardinian
    row ("si sente soprattutto … cittadino della mia regione", Ixè, 0.398).
  - Demos's universe is all residents, but the share is applied to seu.italian_people.
  - The newest Demos wave I found (January 2026) does not repeat the item.
  - The row adds about 1.23M people, the largest change in this task. **Policy flag:** drop the leaf and its 20 rows
    if the lead does not accept a "first identity" item for Italy.
- **Rusyns in Ukraine.**
  - This is census self-identification: Rusyn was a separate nationality option in 2001. The map had no Rusyns in
    Ukraine.
  - Only the declared count is used. Most people of Rusyn descent in Zakarpattia declare Ukrainian.
  - The Rusyn figure is from Wikipedia's "Zakarpattia Oblast", which cites the 2001 census. The official
    ukrcensus.gov.ua regional pages now return 404, so confidence is medium.

## 2. Elsewhere in the same country (convert_subethnic_diaspora.csv)

The method is the same as regional_diaspora.md:

- one row per destination region, with a `to_mix` weighted by identifiers;
- identifiers = (people born in the home region living in the destination) × (identity rate), scaled by map population
  / census population;
- share = identifiers / map count of the majority leaf in the destination;
- in a destination that has its own new home row, the denominator is what that home row leaves.

**Identity rates** (the share of all residents with the identity, first generation only):

| Identity | Rate |
|---|---|
| Asturian | 0.196 |
| Aragonese | 0.161 |
| Balearic | 0.294 |
| Navarrese | 0.162 (non-Basque Navarrese identity) |
| Venetian | 0.29 |

- **Spain (19 rows).** Source: INE Censo anual de población, 1 Jan 2026, table 67219 (residence CCAA × birth
  province); the matrix is the one built for regional_diaspora.md.
  - Navarre-born residents of the Basque Country are included as Navarrese: the Basque home row measures Basque
    identity, not Navarrese.
  - Totals added and largest destinations:

    | Identity | Added | Largest destinations |
    |---|---|---|
    | Asturian | 27.8k | Madrid 7.6k, Castilla y León 3.6k, Galicia 3.2k |
    | Aragonese | 32.1k | Catalonia 11.8k, Valencia 5.2k, Madrid 5.1k |
    | Balearic | 18.7k | Andalusia 4.7k, Catalonia 3.6k, Valencia 2.7k |
    | Navarrese | 12.7k | Basque Country 3.3k, Madrid 1.9k, Aragón 1.6k |

- **Italy (19 rows).** Source: ISTAT 2011 census, region of residence × region of birth (DICA_POP_RS_DMP1), the newest
  matrix available.
  - 620,843 Veneto-born people lived elsewhere in Italy.
  - Venetian identifiers added: 173k. The largest groups are in Lombardy (64k), Piedmont (35k), Emilia-Romagna (18k),
    Friuli-Venezia Giulia (17k) and Trentino-Alto Adige (9k).
- **Not written:**
  - **Savoyards elsewhere in France.** INSEE (Flash Auvergne-Rhône-Alpes n°109, RP2019) gives only percentages:
    - 15.5% of Savoie-born and 14.3% of Haute-Savoie-born live in mainland France outside the region;
    - 21.7% and 15.8% live in another department of the region, which includes the other Savoy department.

    It gives no counts and no destinations, and no department-of-birth × residence matrix is open. The likely size is
    about 30–40k people.
  - **Rusyns elsewhere in Ukraine.** About 80 people (10,183 nationally against 10,100 in Zakarpattia).

## 3. Candidates rejected (stay with the national group)

| Candidate | Why not |
|---|---|
| Bavarian, Franconian, Swabian (DEU) | No representative survey with an "only/more Bavarian (Franconian, Swabian) than German" or a "first identity" item. YouGov (2025) measures support for independence (about a third), and the state's Heimatbericht measures attachment; neither measures identity priority. The CANS survey (2009) sampled Bavaria, but I could not get its identity tables. Swabian is a dialect area with no survey. |
| Tyrolean (AUT) | No survey with an identity-priority item found; the Schützenbund poll is from an advocacy group and measures attachment. |
| Sicilian, Neapolitan, Lombard, Piedmontese (ITA) | No representative regional-identity survey found. Ixè's national sample gives "cittadino della mia regione" only for Italy as a whole (about 15–18%), with no regional breakdown. |
| South Tyrolean, Ladin, Aostan (ITA) | Already leaves, set from the language-group declarations and census figures. |
| Leonese (ESP) | CIS asks Castilla y León residents about "castellano-leonés" (only/more 7.5%). No survey measures Leonese identity. |
| Asturian / Aragonese / Balearic / Navarrese | **Kept** (section 1). |
| Extremaduran, Cantabrian, Riojan, Murcian, Madrilenian, Castilian (ESP) | Under the same CIS item they score 5–16%. They are not sub-ethnicities "that make sense": no own language, and their statutes do not claim nationality status. Policy flag if the lead wants the rule applied mechanically: Extremadura 15.8% and La Rioja 11.8% would qualify, Cantabria 10.1% would be borderline. |
| Occitan (FRA) | Ifop 2025, same item as Breton: "d'abord Occitan" **4%**. The language movement does not translate into identity priority. |
| Norman, French Flemish (FRA) | No identity-priority survey (not among Ifop's R&PS regions). |
| Cornish (GBR) | Already a leaf (106k, census write-ins). |
| Ulster Scots (GBR) | The NI census asks only about Ulster-Scots language ability, not identity; no survey gives an Ulster-Scots-first share. The leaf stays for diaspora use. (`nwe.white_nir`, "identity not split", is a separate open issue: the NI census does give British / Irish / Northern Irish national identity.) |
| Belgium | Flemish and Walloon are already leaves. German-speaking Belgians are an alt name of nwe.german_people. |
| Limburgish (NLD) | The only identity-priority figure is a 2017 De Limburger / Limburgs Museum poll (n=561, not representative): "half of born-and-bred Limburgers feel primarily Limburger". I&O Research (2019 for NOS, 2023 for Binnenlands Bestuur) allows two answers, so 49% "province" overlaps with "Netherlands". Nearest miss: it could be added if a representative survey appears. |
| Frisian (NLD, DEU) | Already a leaf. |
| Górale / Highlanders (POL) | No census count found: GUS 2021 published Silesian (596k) and Kashubian (177k) but no góral total that I could find. No survey either. |
| Silesian, Kashubian (POL); Moravian, Silesian (CZE) | Already leaves from the census declarations. |
| Slovakia | Rusyn is already a leaf (23k). Nothing else. |
| Hutsul (UKR) | 2001 census: 21 people (Boykos 131, Lemkos 672). Too few. |
| Szekler (ROU) | Census self-identification as Székely is in the hundreds (2002: 532); Szeklers declare Hungarian, and "Székely" is an alt name of eeu.hungarian_people by design. No survey found. |
| Gagauz (MDA) | Already a leaf (109k). |
| Cretan (GRC) | No census or survey. |
| Scanian, Gotlandic (SWE) | SOM Institute surveys measure attachment to the region, not priority over Swedish. No figure that meets the rule. |
| Finland Swede | Already a leaf. |
| Pomors, Cossacks (RUS) | Already leaves (census self-identification). |

## 4. Notes for the lead

- **CIS 3409 against the existing home rows.** CIS 3409 also gives the regions already converted. I changed none of
  them, but the gaps are large in places:

  | Region | Existing row | CIS 3409 (May 2023) |
  |---|---|---|
  | Catalonia | 43.4 (CEO 2026) | 39.2 |
  | Basque Country | 43 (Sociómetro 2026) | 37.6 |
  | Galicia | 26.5 (CIS 3437, 2024) | 35.1 |
  | Andalusia | 26.7 (centrA 2026) | 18.6 |
  | Canaries | 52.4 (Gobierno de Canarias 2025) | 27.3 |
  | Valencia | 7.2 (CIS 2018) | 12.7 |

  Canarias is the outlier. It supports the policy flag already raised in rest2.md.
- **Expected change in total:** about 2.17M people at home plus 0.26M elsewhere, about 24,000 dots. Venetians account for
  1.40M of that, so the lead should decide on the Venetian flag first.
- **Policy flags:**
  - Venetian (a "first identity" item, not Moreno).
  - Navarrese (the subtraction for Basque identifiers).
  - Asturian (the 19.6% vs 7.5% conflict between surveys).

  Dropping any of them means deleting its leaf, its home row and its weights in the diaspora file (the Spanish rows
  carry several identities in one `to_mix`).

## Sources

- CIS 3409 microdata: https://www.cis.es/documents/d/cis/MD3409 ; marginals: https://www.cis.es/documents/d/cis/es3409marpdf
- CIS 2940 (Asturias postelectoral 2012): https://www.cis.es/documents/20117/1555246/Es2940pdf.pdf/286d074a-87d5-8542-a6f5-c541f462c367?version=1.0&t=1696364982549
- CIS 1563 (Aragón barometer V, 1986): https://www.cis.es/fr/etudes/barometro-de-la-comunidad-autonoma-de-aragon-v-
- Ifop for R&PS 2025: https://www.ehbai.eus/wp-content/uploads/2025/08/Enquete-RPS-Inkesta.pdf
- Demos & Pi, L'identità territoriale del Veneto (2020): http://www.demos.it/a01737.php ; 2026 wave: https://www.demos.it/a02404.php
- INE table 67219: https://www.ine.es/jaxiT3/Tabla.htm?t=67219
- ISTAT DICA_POP_RS_DMP1: https://esploradati.istat.it/databrowser/DWL/censtatv5db/Popolazione/DICA_POP_RS_DMP1-data.zip
- INSEE Flash Auvergne-Rhône-Alpes n°109 (natives by place of residence): https://www.insee.fr/fr/statistiques/6544109
- 2001 Ukrainian census, Zakarpattia (via Wikipedia): https://en.wikipedia.org/wiki/Zakarpattia_Oblast
- I&O Research, provinciegevoel 2023: https://ipsos-publiek.nl/wp-content/uploads/2023/03/bb-provinciegevoel.pdf ; Limburg 2017 poll: https://www.dutchnews.nl/2017/10/limburgers-see-other-dutch-people-as-a-threat-more-so-than-foreigners

## Summary

- Six new regional identities pass the owner's rule with a citable survey:
  - Asturian, Aragonese, Balearic and Navarrese (CIS 3409 Linz-Moreno, 2023);
  - Savoyard (Ifop 2025, the same item as Breton and Alsatian);
  - Venetian (Demos 2020, a "first identity" item like Sardinian).
- Rusyns get Ukraine's 2001 census count in Zakarpattia.
- In total that is 7 home rows (about 2.17M people) and 38 rows for people born in those regions living elsewhere in
  Spain and Italy (about 0.26M).
- Most other candidates already exist as leaves:
  - Sorbs, Frisians, Silesians, Kashubians, Moravians, Rusyns (Slovakia), Gagauz, South Tyroleans, Ladins, Finland
    Swedes, Cornish, Cossacks and Pomors;
  - the Swiss and Belgian groups.
- The rest are rejected for lack of a survey or census figure (Bavarian, Franconian, Swabian, Tyrolean, Sicilian and
  other Italian regions, Leonese, Norman, Limburgish, Cretan, Scanian), or because few people put the identity first
  (Occitan 4%, Szekler, Hutsul).
- The Venetian, Navarrese and Asturian rows carry policy flags for the lead.
