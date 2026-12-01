# Overlays: white / European-descent shares (Latin America, Caribbean, other minorities)

Files in this folder:

- `latam_selfid.csv`: national share of people who identify as white, plus mestizo, one row per Latin American and Caribbean country. Shares are fractions (0 to 1).
- `latam_white_origin.csv`: European origin mix of each country's white population, using leaf ids from `taxonomy/groups.yaml`.
- `european_minorities.csv`: European-descent or European-born minorities in 25 countries outside the Americas.

Compiled 2026-12-01. No pipeline code was changed.

## 1. Rule for choosing a source (`latam_selfid.csv`)

1. **Census first**, where the census has a white category (or ancestry, for Uruguay). This applies to BRA 2022, CUB 2012, DOM 2022, ECU 2022, PER 2017, PRI 2020, URY 2011, VEN 2011 and the Anglophone and Dutch Caribbean. The exception is Cuba's LAPOP 2026 sample, which was not used because it is a non-probability web panel.
2. **Otherwise the AmericasBarometer 2026** (LAPOP Lab, Vanderbilt CGD), question ETID: "Do you consider yourself white, mestizo, indigenous, black, mulatto, or of another race?" The shares were computed from the microdata, weighted by `wt`, with "don't know" and no-answer excluded. This applies to MEX, SLV, HND, NIC, CRI, PAN, COL, BOL, PRY, CHL, ARG and HTI.
   - Why LAPOP: it is the latest wave (fieldwork Oct 2025 to Jul 2026), with probability samples drawn fresh from recent censuses. It asks the same read-aloud question in every country, and its methods are documented.
3. **Latinobarómetro 2024** (S7 "¿A qué raza/etnia se considera perteneciente?", weighted by `WT`) is used only for Guatemala. LAPOP Guatemala files from 2014 to 2026 record no "Blanca" answers (the Guatemalan questionnaire uses Ladina/Mestiza/Indígena/Garífuna-negra/Otra).
4. Every row's `method_note` gives the other estimates: LAPOP 2023 country file, Latinobarómetro 2024, and the census where one exists.

### What the shares measure

- **Survey shares are of adults.** LAPOP and Latinobarómetro sample people aged 18 and over, and Peru's and the Dominican Republic's census figures cover ages 12 and over. Whites are older on average in most of these countries, so a total-population share is probably slightly lower. No age adjustment was applied.
- **Survey error.** Samples are about 1,000 in 2026 (Brazil 1,500). The 95% confidence interval on the white share is about ±3 to 4 points, assuming a design effect of 1.5.
- **Surveys and censuses do not differ in one consistent direction:**
  - Brazil: census 43.5% white, LAPOP 26.5%.
  - Dominican Republic: census 18.7%, LAPOP 14.5%.
  - Ecuador: census 2.2%, LAPOP 7.3%.
  - Peru: census 5.9%, LAPOP 8.1%.
  - Uruguay: census ancestry 90.7%, LAPOP race 64.2%.

  The option lists, show cards and survey mode all move the answers. Treat any figure as ±5 points or more.
- **Large disagreements between sources:**
  - Mexico: LAPOP 20.7%, Latinobarómetro 8.1%.
  - Paraguay: LAPOP 45.4%, Latinobarómetro 23.9%.
  - Argentina: LAPOP 51.1%, Latinobarómetro 60.7%.
  - Venezuela: census 2011 43.6%, Latinobarómetro 2024 24.1%. Latinobarómetro has no "morena" option, and about 8 million people have emigrated since 2015.
- **Survey mode:** the 2026 Nicaragua and Haiti samples were collected by phone (CATI), and Cuba's by a web panel. All other countries were interviewed face to face.

### Comparison table (white share, %)

| ISO3 | Chosen | LAPOP 2026 | LAPOP 2023 | Latinobarómetro 2024 | Census |
|---|---|---|---|---|---|
| MEX | 20.7 (LAPOP) | 20.7 | 18.4 | 8.1 | none |
| GTM | 3.7 (LB) | no option | no option | 3.7 | none (Ladino ~56) |
| SLV | 24.5 | 24.5 | 24.2 | 18.0 | 2024: not published |
| HND | 30.2 | 30.2 | 29.2 | 20.9 | none |
| NIC | 25.8 | 25.8 (phone) | 30.3 (phone) | n/a | none |
| CRI | 38.0 | 38.0 | 41.7 | 36.8 | 2011: white+mestizo 83.6 combined |
| PAN | 16.1 | 16.1 | 16.0 | 12.1 | none |
| CUB | 64.1 (census) | 47.9 (web panel) | n/a | n/a | 64.1 (2012) |
| DOM | 18.7 (census, 12+) | 14.5 | 14.2 | 16.9 | 18.7 (2022) |
| COL | 28.0 | 28.0 | 32.7 | 25.6 | none |
| VEN | 43.6 (census) | n/a (2016/17: 30.2) | n/a | 24.1 | 43.6 (2011) |
| ECU | 2.2 (census) | 7.3 | 6.3 | 3.6 | 2.2 (2022) |
| PER | 5.9 (census, 12+) | 8.1 | 10.1 | 7.3 | 5.9 (2017) |
| BOL | 9.5 | 9.5 | 11.5 | 3.9 | none |
| PRY | 45.4 | 45.4 | 41.8 | 23.9 | none |
| CHL | 47.5 | 47.5 | 46.5 | 54.0 | none |
| ARG | 51.1 | 51.1 | 50.5 | 60.7 | none |
| URY | 90.7 (census ancestry) | 64.2 | 71.5 | 69.6 | 90.7 (2011, principal ancestry) |
| BRA | 43.5 (census) | 26.5 | 30.1 | 39.7 | 43.5 (2022) |

LAPOP 2026 also asked about ancestry (ANCID, "European or white ancestry: yes") in seven countries:

| Country | Share reporting European or white ancestry |
|---|---|
| Uruguay | 73.9% |
| Brazil | 39.5% |
| Costa Rica | 37.4% |
| Dominican Republic | 35.5% |
| Panama | 31.2% |
| Colombia | 25.3% |
| Ecuador | 19.2% |

These measure partial ancestry, not identity, and were not used in the CSV.

### Mexico

The census (2020) and the 2025 intercensal survey (EIC) ask only about indigenous and Afro-Mexican identity. INEGI's MMSI 2016 social-mobility module and its ENADIS 2022 discrimination survey ask respondents to place themselves on the PERLA skin-colour palette (tones A to K, grouped by INEGI into A-E, F-G and H-K). That is a skin-tone question, not a race question, so it cannot give a "white" share and was not used (INEGI, *Estadísticas a propósito del Día Internacional de la Eliminación de la Discriminación Racial*, 2025: https://www.inegi.org.mx/contenidos/saladeprensa/aproposito/2025/EAP_DiscRacial.pdf). LAPOP is the most defensible self-identified figure.

## 2. Citations, `latam_selfid.csv`

- **LAPOP Lab / Center for Global Democracy, Vanderbilt University.**
  - *AmericasBarometer 2026 merged file*, v1.0p (`2026_merge_CGD_AmericasBarometer_v1.0p.dta`), free tier: https://www.vanderbilt.edu/center-for-global-democracy/data/?lp_download=2690
  - Technical report: *AB2026 General Technical Report v4.0* (download id 2718). Sampling design, fieldwork dates (Table 3), and modes (CATI in Haiti and Nicaragua; web, non-probability, in Cuba).
  - Codebook id 2681; core questionnaire id 2676 (ETID wording on p. 28).
  - Country files used for comparison: 2023 country files (ids 2417-2522); Guyana 2021 (2378); Nicaragua 2021 (2394); Guatemala 2014-2024 (2029, 2154, 2223, 2375, 2725); Venezuela 2012/2014/2016-17 (1970, 2020, 2195); Belize 2014 (2024); Barbados 2014 (2110); Eastern Caribbean 2016/17 (2114-2138).
  - Directory of all files: https://www.vanderbilt.edu/center-for-global-democracy/data/directory/
  - Citation: LAPOP Lab, *AmericasBarometer 2026*, Center for Global Democracy, Vanderbilt University.
- **Corporación Latinobarómetro.** *Latinobarómetro 2024*, v20250817, Stata file, variable S7, weight WT: https://www.latinobarometro.org/latinobarometro-2024. The terms do not allow redistributing the data file, so only the aggregates are given here.
- **IBGE.** *Censo Demográfico 2022, cor ou raça* (as already used in `sources/BRA`).
- **ONEI Cuba.** *Censo de Población y Viviendas 2012*; *El color de la piel según el Censo de Población y Viviendas 2012* (ONEI, 2016). Figures: blanca 64.1%, negra 9.3%; mestiza/mulata 26.6% is the remainder. National report: https://cubamemorias.com/wp-content/uploads/2023/12/Cuba_INFORME_NACIONAL_CENSO_2012.pdf
- **ONE República Dominicana.** *X Censo Nacional de Población y Vivienda 2022*, Vol. III cuadro 12: https://www.one.gob.do/media/rmfhr5tj/cuadro-12-volumen-iii.xlsx
  - This URL returned 403 to this session. The figures were taken from its transcription in Wikipedia's "2022 Dominican Republic census" article: population 12+ of 8,616,295; blanco 1,611,752 (18.7%), indio 34.2, moreno 26.1, mestizo 7.7, negro 7.5, mulato 3.8.
  - The answer is the household informant's perception of each member. **Verify against the xlsx.**
- **INE Venezuela.** *XIV Censo Nacional de Población y Vivienda 2011, Resultados Total Nacional*, Cuadro 2.11 (blanca 43.6, morena 51.6, negra 2.9, afrodescendiente 0.7, otra 1.2): https://ine.gob.ve/wp-content/uploads/2024/09/Censo-Nacional-2011.pdf (fetched and read).
- **INEC Ecuador.** *Censo Ecuador 2022* (mestizo 77.5, indígena 7.7, montubio 7.7, afroecuatoriano 4.8, blanco 2.2), as reported by Primicias (https://primicias.ec/noticias/sociedad/censo-ecuador/resultados-poblacion-mestizos-afro-indigena). Key results deck: https://www.censoecuador.gob.ec/wp-content/uploads/2023/09/Presentacio%CC%81n_ResultadosClave_Censo_2022.pdf
- **INEI Perú.** *Censos Nacionales 2017*; *La autoidentificación étnica: población indígena y afroperuana* (Lib1642), population 12+: blanco 1,366,931 (5.9%), mestizo 60.2, quechua 22.3, afroperuano 3.6, aimara 2.4. https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1642/libro.pdf
- **INE Uruguay Censo 2011.** Cabella, Nathan and Tenenbaum (2013), *La población afro-uruguaya en el Censo 2011*, Atlas sociodemográfico fascículo 2, Cuadro 1: principal ancestry blanca 2,851,095 (90.7% of valid answers). https://uruguay.unfpa.org/sites/default/files/pub-pdf/88_file1.pdf (fetched and read). Census 2023: 88% report any white ancestry (multiple answers allowed), per Montevideo Portal's summary of INE.
- **US Census Bureau, 2020 Census, Puerto Rico.** White alone 17.06%, as computed in `sources/PRI/NOTES.md`.
- **Belize.** Statistical Institute of Belize, *Census 2022 Population* brief (Mestizo 51.7, Creole 25.2, Maya 11.2, Garifuna 4.0): https://sib.org.bz/wp-content/uploads/Census2022_Population.pdf. Mennonite 3.6% and White 1.2% are 2010 figures from the CIA World Factbook (2010 est.); 2022 does not publish them separately.
- **Anglophone and Dutch Caribbean**, transcribed via Wikipedia "Demographics of ..." pages (secondary; verify before use):
  - Guyana 2012 census, Compendium 2 (White incl. Portuguese 2,325)
  - Suriname ABS Censusstatistieken 2012 (White 1,667)
  - Jamaica STATIN 2011 (White 0.16%)
  - Trinidad and Tobago CSO 2011 ("European incl. Portuguese" 8,669)
  - Bahamas 2010 (White 4.7%)
  - Barbados 2010 (White 2.7%; another reading gives 3.5%)
  - Bermuda 2016 (White 30.5%)
- **Rows left blank** (no verified race data): Aruba, Curaçao, Sint Maarten, Caribbean Netherlands, Cayman Islands, US Virgin Islands, BVI, Turks and Caicos, Anguilla, Montserrat, Guadeloupe, Martinique, French Guiana, Saint-Barthélemy, Saint-Martin.

## 3. Citations and method, `latam_white_origin.csv`

Shares are **approximate** and say so in each row. Blank `share_of_white` means a component is known to exist but no source quantifies it. Those rows are left blank on purpose, not filled with a guess.

- **Argentina.** Dirección Nacional de Migraciones, *Inmigración 1857-1920*, arrivals by nationality, as tabulated in Wikipedia "Immigration to Argentina" (total 5,235,394).
  - Shares are taken over the 4,657,234 European arrivals: Italian 0.503, Spanish 0.344, French 0.048, Russian Empire plus Austria-Hungary 0.054 (as `eeu.unspecified`), German 0.015, British 0.013, and others.
  - Gross arrivals: Italian return migration was high.
  - Colonial criollo Spanish stock and post-1920 arrivals are not included, so the Spanish share is a lower bound.
- **Uruguay.** 1908 census foreign-born:
  - Italians 62,357, per Patat as cited by Dickinson College's "Italian Immigration and Uruguay" (https://blogs.dickinson.edu/italian-diaspora/?p=582).
  - Spaniards about 30% of 181,222 foreigners, per Wikipedia "Spanish Uruguayans".
  - Normalised over the two groups: Italian 0.534, Spanish 0.466. Colonial and Canarian stock are not included.
- **Brazil.** Transparent model, not an official figure:
  - The 1872 census white population (3,787,289) is assigned to Portuguese.
  - Immigration 1872-1972 (at least 5.3 million) is split as Portuguese 31%, Italian 30%, Spanish 13%, German 4% and other 16%, excluding Japanese (5%). Source: Levy (1974), via Wikipedia "Immigration to Brazil".
  - Equal growth is assumed for both stocks, giving Portuguese 0.62, Italian 0.18, Spanish 0.08, German 0.02 and other 0.10.
  - The immigrant-only shares are given in the row note.
- **Spanish-dominant countries** (MEX, COL, PER, ECU, BOL, GTM, HND, SLV, NIC, PAN, CRI, DOM, PRI, CUB): `seu.spanish` = 1.0 as an approximation. Support: Chacón-Duque et al. (2018), *Latin Americans show wide-spread Converso ancestry and imprint of local Native ancestry on physical appearance*, Nat Commun 9:5388, https://pmc.ncbi.nlm.nih.gov/articles/PMC6300600/.
  - Mexico, Colombia, Peru and Chile: mostly Central/South-Spanish European ancestry; Basque and Catalan small.
  - Brazil: Portugal/West-Spain dominant, with substantial Italian and German components in the south.
  - Minor components are listed in the row notes but not quantified.
- **Chile, Venezuela, Paraguay.** The Spanish component is dominant, but the immigrant minorities cannot be quantified from the sources found, so all shares are blank. Notes:
  - Chile: British nationals 9,935 in the 1907 census (Couyoumdjian 1986, via patbrit.org).
  - Venezuela: 121,838 Italian nationals in the 1961 census (Boletín de la Academia Nacional de la Historia, 1993).
- **Belize.** Mennonite 3.6% : White 1.2% (2010). Mennonites go to `nwe.german_people` (0.75), other whites to `nwe.british_unspecified` (0.25).
- **Small Caribbean territories.** Dominant origin only, with shares blank.

### Country leaves in `groups.yaml`

These already exist, all under `seu.latin_american` except `edn.white_west_indian`:

- `edn.argentine`
- `edn.blanco_ury`
- `edn.branco_bra`
- `edn.blanco_cub`
- `edn.blanco_dom`
- `edn.white_pri`
- `edn.blanco_ven`
- `edn.blanco_ecu`
- `edn.blanco_per`
- `edn.blanco_slv`
- `edn.white_west_indian` (under `nwe.diaspora`)

**Wanted (no leaf yet):**

- "White, no origin reported" for MEX, CHL, COL, CRI, PRY, BOL, GTM, HND, NIC and PAN.
- A Mennonite / Plautdietsch leaf (Belize, Paraguay, Mexico, Bolivia).

## 4. Citations and caveats, `european_minorities.csv`

- **Kenya.** KNBS, *2019 KPHC Vol. IV*, Table 2.31 (local copy `data/raw/ken/vol4_table2.31_pages422-424.pdf`): Europeans (non-Kenyan) 26,753 + Kenyan European 1,738 = 28,491. The "~42k" figure in the task brief is actually Asians (42,972).
- **Israel.** CBS, *Statistical Abstract 2025*, table 2.3 (2024 average): "others" are 6.3% of Jews and others (7,658.5k), about 482k (via `sources/ISR/NOTES.md`). These are mostly FSU immigrants who are not Jewish by religion, and their children.
  - The origin split is proportional to FSU-European-born migrant stock in Israel in UN DESA 2024 (Ukraine 151,855; Russia 126,688; Belarus 26,340; Moldova 10,053; Latvia 3,668; Lithuania 2,896). That is approximate.
- **Singapore.** Census of Population 2020: resident "Caucasian" 29,981 (local `data/raw/sgp/cop2020_others_detailed.csv`). Residents only; expatriates on passes are excluded.
- **Japan.** Immigration Services Agency, foreign residents at end-2025, table 25-12-01-1 (local `data/raw/jpn`). The "Europe" total of 108,466 includes Central Asian and Caucasus nationals (10,353) and BN(O) Hong Kong passport holders (2,068), so both were removed, leaving 96,045 foreign nationals.
- **All other rows.** UN DESA, *International Migrant Stock 2024*, destination by origin, mid-2024 (local `data/raw/migrant_stock` and `data/raw/undesa`), summed over European origin countries.
  - These are **foreign-born stocks, not settler-descended citizens.**
  - Several countries list only one to three origins (ZWE, MOZ, AGO, IDN, MYS, KOR, ARE, QAT, PHL), so treat those as floors.
  - For Morocco, Tunisia, Senegal and India, birth in France or the UK includes many people of local ethnicity, so European ethnicity is overstated.
- **Omitted for lack of a source:** Côte d'Ivoire (DESA gives no origin breakdown; the French consular register PDF was not reachable).
- **Not retrieved:**
  - Zimbabwe 2022 census race table (ZIMSTAT URLs return 404).
  - Namibia: no recent census race count found. The DESA figure (17,875 European-born) excludes Namibian-born whites.
  - Hong Kong 2021 census "White" count.

## 5. Reproduction

The Stata files were read with `pandas.io.stata.StataReader` (value labels via `value_labels()`). For each country:

- Valid answers are ETID codes below 10^6. Missing values are coded as large integers (DK 2147483622, NR 2147483623, not asked 2147483645).
- Each share is the weighted sum of `wt` for that category divided by the weighted sum over all valid answers.
- In Guatemala, codes 2 and 202 are Ladina and Mestiza. The 2026 merged file mislabels code 2; the 2023 country file labels it correctly.
- In Peru 2023, codes 4 and 5 (unlabelled) are Negra and Mulata.

The working scripts are in the session scratchpad and are not part of the repository.
