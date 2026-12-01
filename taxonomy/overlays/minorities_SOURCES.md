# minorities.csv: national minorities and descent communities

Owner decisions implemented here (proposal; nothing is built):

- **(a)** show national minorities that citizenship- or language-blind censuses fold into the majority;
- **(b)** show descent communities that no census counts,

each with a cited count and placed where the community lives (city or region level).
Generated 2026-12-01. No code, build or existing file was changed. No new leaves were needed: every
`group_id` and every donor is an existing leaf of `taxonomy/groups.yaml` (checked by script), so
`taxonomy/proposed/minorities_new_leaves.csv` was not written.

## Columns

| column | meaning |
|---|---|
| `iso3`, `group_id` | country and leaf to add |
| `people` | people to move **in this row's place** (sum over a group's rows = cited total minus the map value, see `note`) |
| `place_name`, `place_type` | `admin1` = exact geoBoundaries gbOpen ADM1 `shapeName` (checked against the current release); `city` / `point` = lon/lat + `radius_km` |
| `lon`, `lat`, `radius_km` | for admin1 rows lon/lat is a representative point of the polygon and radius is empty |
| `share_of_group_in_place` | `people` / group total; sums to exactly 1 per (iso3, group_id) |
| `donors` | existing leaves the people are taken from inside the place, `|`-separated **in priority order** (take from the first until exhausted, then the next). `*` = all groups present in the place, proportionally (used where there is no majority leaf, e.g. Abidjan, Lagos, Chaco colonies) |
| `year` | year the cited figure refers to |
| `confidence` | high = official count; medium = official survey/register or government-commissioned mapping, or a solid community head-count; low = community/embassy/academic estimate, or a split that is partly judgement |
| `note` | starts with `Cited total N; map before M` |

**Map values.** `people` = cited total minus the group's value in `data/stats/<ISO3>.json` ('people') read at
generation time. A build was running at the same time and some values moved by a few percent between reads
(e.g. ITA Roma 40,959 then 42,230), so **the build should recompute `people` as cited total minus the current
map value and keep the shares**. Where the map's value is a different population (e.g. Danish *citizens* in
Germany vs the German-citizen Danish minority) the note says so and nothing is subtracted.

**Admin1 caveats.** geoBoundaries ITA ADM1 is the 5 NUTS-1 macro-regions, MKD has 2 units, UGA/SLE 4,
PRT names are mis-encoded (`RegiÃ£o ...`), and the CHL API returned "Release data temporarily unavailable":
those countries use city/point rows. geoBoundaries NOR ADM1 still has the 2020-2023 counties
(`Troms og Finnmark`, `Viken`); BRA has upstream misspellings (`Rio de Jeneiro`, `Rio Granda do Norte`), which are
kept because they are the exact shapeNames. HUN ADM1 has no separate Budapest (merged into `Pest`).
Point coordinates are approximate (town centre / centre of the colony cluster).

**Conservative rule.** Census/official > government-commissioned > academic > community. Where only a
range exists, the low end is used and the range is in `source`/`note`.

## Europe

| Group | Country | Cited total | Places | Source (short) | Conf. |
|---|---|---|---|---|---|
| Sorbian | DEU | 60,000 | Upper Lusatia 2/3, Lower Lusatia 1/3 | Germany 6th FCNM State Report (2024) | medium |
| Danish | DEU | 50,000 | Flensburg, Schleswig-Flensburg, Nordfriesland, Rendsburg-Eckernförde, Kiel | same | medium |
| Frisian | DEU | 52,000 | Nordfriesland mainland, Föhr/Amrum, Sylt, Heligoland, Saterland | same (North Frisians 50-60k; Saterland ~2,000 speakers) | medium |
| Sinti | DEU | 60,000 | 16 Länder | bpb (60,000 Sinti + 10,000 Roma, German citizens); Zentralrat ~70,000 | low |
| Frisian | NLD | 277,200 | Fryslân | CBS: 42% of Friesland residents usually speak Frisian at home (2021-2024) × 660,000 | medium |
| Sámi | NOR | 32,100 | top-20 roll municipalities + counties | SSB: 25,650 on the 2025 Sámi Parliament roll ÷ adult share 0.80 | medium |
| Sámi | SWE | 20,000 | Norrbotten 45%, Västerbotten 23% (roll), rest | Sametinget 20,000-40,000; roll 9,755 (2025) | medium |
| Sámi | FIN | 10,500 (adds 8,544) | homeland 40%, Oulu, Rovaniemi, Uusimaa … | Sámi Parliament statistic (after 2015 election) via Statistics Finland | medium |
| Kven | NOR | 10,000 | Finnmark/Nord-Troms settlements, Tromsø, Oslo | community estimate 10,000-15,000 | low |
| Tornedalian | SWE | 50,000 | Torne valley, Malmfälten, Luleå, Stockholm | community estimate (audit 5 note; not re-verified) | low |
| Finnish (Sweden Finns) | SWE | 426,000 (adds ~250,000) | 15 län | SR/SCB 2012: born in Finland or ≥1 Finland-born parent | low |
| South Tyrolean | ITA | 332,100 | 9 districts of Bolzano province | ASTAT language-group count 2024: German 68.61% | high |
| Ladin | ITA | 21,300 | Val Gardena, Val Badia | ASTAT 2024: 4.41% | high |
| Valdôtain | ITA | 20,500 | Aosta + valley | Fondation Chanoux 2001 mother tongue (patois/FP/French 16.8%) | medium |
| Slovene | ITA | 46,000 | Trieste Karst, Gorizia, Benecia, Resia, Val Canale | Europa Regional 2016 (46,000); 1971 census 52,194 | medium |
| Croat (Molise) | ITA | 1,000 | 3 villages | MRG; ISTAT village populations | low |
| Arbëreshë | ITA | 70,000 | 9 clusters (Calabria 56%) | MRG 70,000-100,000 | low |
| Gitano | ESP | 725,000 | 17 autonomous communities (Andalucía 40%) | Council of Europe 2012 average; Spanish strategy 725-750k | low |
| Gitano (ciganos) | PRT | 47,500 | 18 districts (points) | INE ICOT 2023, ages 18-74 (a floor) | medium |
| Roma | FRA | 400,000 | 13 regions | CoE 2012 average (gens du voyage, Manouches, Gitans, Roms) | low |
| Roma | ITA | 140,000 | 13 places | CoE 2012 average | low |
| Roma | SWE | 50,000 | 12 cities | Government 50,000-100,000 | low |
| Roma | ROU | 1,850,000 | 42 counties ∝ census 2021 Roma | CoE 2012 average | low |
| Roma | BGR | 750,000 | 28 districts ∝ census 2021 Roma | CoE 2012 average | low |
| Roma | HUN | 750,000 | 19 counties ∝ census 2022 Roma | CoE 2012 average (academic 876,000) | low |
| Roma | SVK | 450,000 | 8 regions | Atlas rómskych komunít 2019 | medium |
| Roma | SRB | 600,000 | 25 districts (approx.) | CoE 2012 average | low |
| Roma | MKD | 197,570 | 15 municipalities | CoE 2012 average | low |
| Pomak | BGR | 107,777 | 7 districts | NSI Census 2021: ethnic Bulgarians of Muslim religion | medium |
| Armenian | FRA | 400,000 | 11 cities | Ministère de la Culture, Langues et cité 11 (2008) | low |

Notes by item:

- **Sámi, NOR.** The roll counts adults who chose to register; SSB warns it is not a population count.
  Dividing by the adult share (0.80) adds children of registered adults only; the result (32,100) is
  below the usual 50,000-65,000 estimates, deliberately. 66% of the people are placed by the SSB top-20
  municipality table; the other 34% by county judgement.
- **Sámi, SWE.** The roll × ratio would give only ~12,400 (the Swedish roll is known to under-cover), so the
  low end of Sametinget's 20,000-40,000 is used; county shares follow the 2025 roll (SVT Sápmi).
- **Sweden Finns.** One Finland-born parent suffices here (the second-generation overlay requires the
  stated origin), and the map's Finnish (163k) and Finland Swede (9.5k) rows are subtracted. Some of the added
  people are Finland Swedes; no split exists. The third generation (SR/SCB 2017: ~720,000 in all) is not added.
- **South Tyrol.** The 2024 count reports shares; absolute numbers were not reachable (ASTAT astatinfo 56).
  Base used: ~484,000 residents with Italian citizenship (province ~537,000 minus ~53,000 foreigners).
  Ladins in Trentino (Fassa) and Belluno are not included (no current count).
- **Roma in census countries.** The brief asked for Council of Europe average estimates beyond census
  self-identification. The extra people are placed in proportion to each region's **census** Roma (read from the
  local census copies for ROU, BGR, HUN), i.e. assuming the undercount is uniform; SRB and MKD splits are
  judgement. The CoE table dates from 2012 and predates large emigration; ROU in particular may be high.
  For Slovakia the government-commissioned Atlas 2019 is used instead of the CoE number. If the SVK adapter
  change in `europe_notes.md` §2.4 (Roma by first or second nationality) is made, subtract those people here.
- **Pomaks.** Lower bound: Pomaks who declared Turkish ethnicity or skipped the religion question are not
  included. Greece's Pomaks and Western Thrace Turks are already on the map (GRC: Turkish 79k, Pomak 30k,
  consistent with ~120,000 Western Thrace Muslims), so no GRC rows.
- **Armenians, FRA.** Descendants of the 1915-1925 refugees are French citizens and invisible in the
  migration and second-generation data (map: 2,309 Armenia-born).

## Americas

| Group | Country | Cited total | Places | Source (short) | Conf. |
|---|---|---|---|---|---|
| Japanese | BRA | 2,000,000 | 13 states ∝ census 2022 'amarela' | Itamaraty: Nikkei "over 2 million" (MOFA Japan 2.7M) | medium |
| Japanese | PER | 200,000 | Lima-Callao 85% + 6 cities | MOFA Japan Nikkei estimate 2023 | medium |
| Japanese | MEX | 79,000 | 12 cities | MOFA Japan 2023 | low |
| Japanese | ARG | 65,000 | Buenos Aires 80% + 6 | MOFA Japan 2023 | low |
| Japanese | BOL | 13,000 | Santa Cruz, Okinawa, San Juan, La Paz … | MOFA Japan 2023 | medium |
| Japanese | PRY | 10,000 | Asunción, Itapúa, Yguazú … | MOFA Japan 2023 | medium |
| Lebanese (Syrian-Lebanese) | BRA | 1,379,000 | 27 states | IBGE PCERP 2008 family-origin rates (6 units), extrapolated | low |
| Mennonite | PRY | 38,731 | 10 colonies + Asunción | Menno-Welt 2022 colony figures | medium |
| Mennonite | BOL | 70,000 | 6 Santa Cruz clusters | Fundación TIERRA 70,000-100,000 (2023) | low |
| Mennonite | MEX | 74,122 | Cuauhtémoc, NW Chihuahua, Campeche, Durango, Zacatecas … | Mennonitische Post colony census 2022 | medium |
| Palestinian | CHL | 350,000 | Santiago 78% + 7 cities | Al Jazeera 2017 / Al-Monitor 2016 (350k; up to 500k) | low |
| Palestinian | HND | 280,000 | San Pedro Sula 55%, Tegucigalpa 25% … | Al-Monitor 2016 (historians' figure) | low |
| Palestinian | SLV | 70,000 | San Salvador, San Miguel, Santa Ana | 70,000-100,000 community estimates | low |

- **Brazil, Japanese.** Donor order: `eas.amarelo_bra` first, then white leaves and `mix.pardo_bra`. The build
  should cap the amarelo take at about 70% (amarela also holds Chinese and Korean Brazilians). North and
  Northeast states are left out of the split (their 'amarela' answers are largely non-Asian self-classification).
- **Brazil, Levantine.** PCERP 2008 (Tabela 2.18) asked 'origem familiar' in AM, PB, SP, RS, MT and DF only:
  Middle East/Syrian/Lebanese/Armenian 0.9% overall, SP 1.1%. Rates applied to each state's 2022 census
  population scaled to the 2026 grid; unsurveyed South/Southeast/Centre-West states get 0.7% (the RS rate),
  North/Northeast 0.3%. Multiple answers were allowed, so this is "any Levantine family origin"; Armenians are
  inside it. The 11.6M IBOPE/Arab-Brazilian Chamber survey figure is not used.
- **Honduras.** Only one cited figure (280,000) was found; it is large relative to the map's White Honduran
  row (859k). Flagged for the owner.

## Africa

| Group | Country | Cited total | Places | Source (short) | Conf. |
|---|---|---|---|---|---|
| Lebanese | CIV | 80,000 | Abidjan 81% + 6 towns | estimates 80,000-100,000 (Wikipedia summary of embassy/academic figures) | low |
| Lebanese | SEN | 15,000 | Dakar 90% + 3 | 15,000-30,000 (2006) | low |
| Lebanese | NGA | 30,000 | Lagos 60% + 5 cities | 30,000-100,000 | low |
| Chinese (Han) | ZAF | 300,000 | Gauteng 65% + 7 | MPI (Park 2012): >350,000 consensus; 300,000-400,000 (2015) | low |
| Chinese (Han) | AGO | 20,000 | Luanda 80% + 3 | SCMP 2022 (down from ~260,000 in 2012) | low |

ZAF donors: census 2022 has a single "Indian or Asian" category, so Chinese who were counted sit in
`sas.south_african_indian`; it is the first donor, `*` the fallback.

## Checked and skipped

| Item | Reason |
|---|---|
| Catalan, Basque, Galician, Sardinian, Friulian, Breton, Corsican … | open owner question in `docs/known_issues.md` |
| UK Gypsies/Travellers | already census (map: Irish Traveller 45k, Romanichal 37k) |
| Hungarians in ROU / SVK / SRB | already census (map 1.11M / 446k / 208k) |
| Russians in the Baltics; Volga Germans in KAZ; Koreans in UZB/KAZ | census |
| Aromanians (GRC, ALB, ROU) | no defensible figure: Greece has no census question, Romania's 2021 census has no Aromanian category, ALB/MKD census values are already on the map |
| Western Thrace Turks and Pomaks (GRC) | already on the map at plausible levels; no newer count |
| Ladins in Trentino/Belluno | no current count found |
| Lebanese/Syrians in Argentina, Mexico, Colombia (Barranquilla), Venezuela | no survey; cited ranges (ARG 1.2-3.5M, MEX 0.1-0.6M) span 3-6x with no primary source; Venezuela's map already has small Syrian/Lebanese rows |
| Chinese in Panama, Peru (Tusán), Cuba, Jamaica, Trinidad | PER/JAM/TTO census self-ID already on map (Han 24.9k / 5.5k / 4.8k); Panama 50k-300k range; Cuba negligible |
| Germans in Brazil | no self-identification count (map shows 2.2M German via the white-origin overlay) |
| Roma in Brazil and Argentina | no defensible figure; Colombia's census Rrom (2,649) already on map |
| Mennonites in Belize | already census (map 16,415) |
| Indians in Kenya, Tanzania, Uganda | counted (KEN census Asians ~90k; map TZA 209k Gujarati/Kutchi, UGA 45k); the KEN language mix is a separate known issue |
| Lebanese in Sierra Leone | map already 1,000; only an unsourced ~3,000 found |
| Chinese in Nigeria | no defensible figure found |
| Armenians in LBN, SYR, IRN, RUS, USA | census/registers already on map (93k, 50k, 90k, 1.16M, 333k ACS ancestry) |

## URLs used

- Germany FCNM 6th State Report: https://rm.coe.int/6th-sr-germany-de/1680adeb91
- bpb, Sinti und Roma in Deutschland: https://www.bpb.de/kurz-knapp/lexika/das-junge-politik-lexikon/339347/sinti-und-roma-in-deutschland/
- CBS home languages 2025: https://longreads.cbs.nl/the-netherlands-in-numbers-2025/what-languages-do-people-usually-speak-at-home
- SSB Sámi roll 2025: https://www.ssb.no/befolkning/folketall/statistikk/samiske-forhold/artikler/hvor-mange-samer-er-det-i-norge
- Swedish Sámi roll 2025 protocol: https://resultat.val.se/protokoll/protokoll_Omval_Sameting_2025_00_S.pdf
- Statistics Finland Sámi blogs: https://stat.fi/tietotrendit/blogit/2019/hyvaa-saamelaisten-kansallispaivaa ; https://stat.fi/tietotrendit/blogit/2021/oulusta-on-tullut-suomen-suurin-saamelaiskyla
- Finnish Sámi Parliament 2023 election result (turnout 51.63%, 3,129 voters): https://www.samediggi.fi/wp-content/uploads/2023/10/Saamelaiskarajavaalin-tulokset-2023-1.pdf
- Sweden Finns (SR/SCB figures): https://en.wikipedia.org/wiki/Sweden_Finns
- Eurac Autonomiereport 2025 (ASTAT 2024 shares): https://works.eurac.edu/Autonomiereport-Suedtirol-2025.pdf
- Fondation Chanoux 2001 survey: https://axl.cefan.ulaval.ca/europe/italieaoste_sondage2002.htm
- Slovenes in FVG (2016): https://reference-global.com/2/v2/download/article/10.1515/euco-2016-0004.pdf
- MRG Albanians in Italy: https://minorityrights.org/communities/albanians-2/
- INE ICOT 2023 (Roma, Portugal): https://cidadania.dge.mec.pt/sites/default/files/pdfs/inquerito-ine-2023.pdf
- Council of Europe Roma estimates (2012): https://www.coe.int/en/web/roma-and-travellers
- Atlas rómskych komunít 2019: https://www.institutmatejabela.sk/_files/ugd/1a16af_7b05b19393f749f9bd37451422dc68e3.pdf
- NSI Bulgaria Census 2021 ethnocultural report: https://www.nsi.bg/en/file/24020/Census2021-ethnos_en.pdf
- Armenian in France (Ministère de la Culture): https://www.culture.gouv.fr/espace-documentation/Publications-revues/Langues-et-cite-n-11-l-armenien-en-France
- Itamaraty, Brazil-Japan: https://www.gov.br/mre/en/subjects/bilateral-relations/all-countries/japan
- MOFA Nikkei estimate 2023 (via MOF Japan): https://www.mof.go.jp/public_relations/finance/202407/202407o.pdf
- IBGE PCERP 2008 tables: https://biblioteca.ibge.gov.br/visualizacao/livros/liv49891.pdf
- Mennonites: https://en.wikipedia.org/wiki/Mennonites_in_Paraguay ; https://anabaptistworld.org/mexico-colony-census-brings-surprises/ ; https://news.mongabay.com/2023/04/expansion-of-mennonite-farmland-in-bolivia-encroaches-on-indigenous-land/
- Palestinians: https://www.aljazeera.com/features/2017/1/15/chile-palestinians-gather-to-forge-unified-diaspora ; https://www.al-monitor.com/originals/2016/08/palestinian-diaspora-latin-america-investments-home.html ; https://en.wikipedia.org/wiki/Palestinian_diaspora
- Lebanese in West Africa: https://en.wikipedia.org/wiki/Lebanese_people_in_Ivory_Coast ; https://en.wikipedia.org/wiki/Lebanese_people_in_Senegal ; https://en.wikipedia.org/wiki/Lebanese_Nigerians
- Chinese in South Africa / Angola: https://www.migrationpolicy.org/article/living-between-chinese-south-africa ; https://www.scmp.com/news/china/diplomacy/article/3183912/end-angola-model-sees-number-chinese-oil-rich-african-country

Local files read: `data/raw/rou/Tabel-2.02.1-si-Tabel-2.02.2.xlsx`, `data/raw/bgr/Census2021_Ethnocultural_characteristics_EN.xlsx`,
`data/raw/hun/orszaggyulesi_egyeni_valasztokeruletek_adatai_2022.xlsx`, `data/raw/bra/Agregados_por_setores_cor_ou_raca_BR.zip`.
Some secondary figures (Tornedalians, Kvens, Lebanese in West Africa, Salvadoran Palestinians) were taken
from summaries of their sources and are labelled low confidence.
