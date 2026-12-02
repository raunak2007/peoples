# Final fixes: regional identities and placement (Europe, Middle East, Africa, Americas)

Files written: `taxonomy/overlays/convert_rest.csv` (13 rows) and `taxonomy/overlays/relocate_rest.csv`
(159 rows, 15 countries). No code was edited and nothing was built. Expected effects below are computed from the
current dots (`data/dots/<ISO3>.parquet`) and are approximate.

## How places are given (read this first)

`label_regions()` gives each census or model unit the ADM1 region that contains its population-weighted centre.
That works for fine-unit countries (ESP municipalities, FRA IRIS), so those rows use `admin1`. In tier-4 modelled
countries (SYR, IRQ, TUR, MAR, DZA, LBY, LBN, EGY, SDN, SRB, PER, ECU, VEN, HND, NIC) the units are a few dozen GREG
overlap classes. I tested SYR with the saved stage labels: As-Sweida, Tartous, Damascus and Rural Damascus get **no**
unit, and one class carries 15.9M people and is labelled "Homs". An `admin1` row there would do nothing or hit the
wrong governorate. Every row in those countries is therefore a `point` (lon, lat, radius_km). `refine()` then gives
those cells their own units. Italy also uses points, because its gbOpen ADM1 regions are the five NUTS-1 macro-regions
(Isole, Nord-Est …), not the regions.

Relocate shares were checked against the population inside each circle. The wanted count is at or below about 80% of
the people in the circle (Tutin and Bačka Topola are higher, as the census says), so the 95%-of-donors cap rarely
binds. Where the cap does bind, the code drops the excess from the group total. "Anchor" rows keep a place at the
group's current share there, so the other rows do not draw people away from a place that is already right
(Batman, al-Hasakah, Kassala, Nyala, Tripoli in Libya, İzmir/Adana/Mersin Kurds, Bilwi Miskitu).

## 1. Regional identities (convert)

| Place | From → to | Share | Source (self-identification) | About |
|---|---|---|---|---|
| Catalonia (admin1) | Spanish → Catalan | 0.434 | CEO Baròmetre 1/2026, P92: only Catalan 17.6 + more Catalan 25.8 | 2.38M |
| Basque Country (admin1) | Spanish → Basque | 0.43 | Basque Govt Sociómetro Vasco 89 (May 2026): only/more Basque 43 | 0.82M |
| Navarre (admin1) | Spanish → Basque | 0.22 | UPNA barometer for the Navarre Parliament 2016 (Navarrese-Basque 20.1 + only Basque 5.4); Navarrómetro 2019 (18.4 + 4.4) | 0.12M |
| Galicia (admin1) | Spanish → Galician | 0.265 | CIS 3437 (Jan 2024, n=11,011): only Galician 7.0 + more Galician 19.5 | 0.65M |
| Sardinia (point, 150 km) | Italian → Sardinian | 0.398 | Ixè for Fondazione di Sardegna 2025 (n=1,000): "si sente soprattutto sardo" 39.8 | 0.60M |
| Friulian Friuli (point, 42 km round Udine) | Italian → Friulian | 0.20 | derived: exclusive Friulian identity 3/10 of Friulian mother-tongue, 1/10 of others ("Lingua e identità" 2008 via Segatti & Guglielmi) × 51% Friulian-speaking parents (IRES FVG/ARLeF 2023) | 0.14M |
| Corsica (admin1) | French → Corsican | 0.54 | Ifop for R&PS, July 2025 (Corsica n=504): "d'abord un Corse" 54 | 0.14M |
| Pays basque nord (point) | French → Basque | 0.32 | same Ifop survey (n=534): "d'abord un Basque" 32 | 0.12M |
| Catalogne nord (point) | French → Catalan | 0.19 | same Ifop survey (n=500): "d'abord un Catalan" 19 | 0.08M |
| Qemant area west of Gondar (point) | Amhara → Qemant | 0.40 | 1994 census Qemant 172,327 (Hudson, Aethiopica 15, Table 1), not grown | 0.17M |
| Erbil city and plain (point) | Iraqi Arab → Kurd | 0.85 | EUAA COI Iraq 2022; map had Erbil 80% Arab | 0.95M |
| Mosul (point) | Kurd → Iraqi Arab | 0.80 | same; map had Mosul 24% Kurd | 0.34M |
| Khanaqin (point) | Iraqi Arab → Kurd | 0.60 | same | 0.05M |

Notes:
- Following the owner's rule, I used "only X + more X than nation" where the survey asks the Moreno question
  (Catalonia, the Basque Country, Galicia). "As X as Spanish" stays Spanish. Navarre has no Moreno series, so I took
  Basque identity with no Spanish component and rounded the lower survey value down. Sardinia, Corsica and the French
  Basque and Catalan areas have only a single-choice "primarily" question. For Friuli, only an exclusive-identity
  share could be derived.
- The three Iraq converts change national totals: Kurds rise by about 0.66M, to about 8.8M (18.9%), which is still
  inside the usual 15-20% range.
- **Skipped:**
  - **Bretons and Alsatians.** A defensible survey exists: the same Ifop 2025 study gives "d'abord Breton" 34% and
    "d'abord Alsacien" 31%. But there is no Breton or Alsatian leaf, and I may not add leaves. Add `nwe.breton` and
    `nwe.alsatian` if wanted; the rows would mirror the Corsica row.
  - **Valencia and the Balearics.** There is no Valencian or Balearic leaf. Converting them to `seu.catalan` would
    contradict self-identification there; I found no survey that measures Catalan identity in either region.
  - **Savoyards and Occitans.** No leaf (Occitan identity is 4% anyway).

## 2. Placement (relocate)

| Country | Groups | Basis | Confidence |
|---|---|---|---|
| SRB | Bosniaks (Sandžak 5 municipalities), Albanians (Preševo, Bujanovac, Medveđa), Hungarians (9 Vojvodina municipalities) | **2022 census by municipality** (RZS, "Ethnicity: data by municipalities"); shares = municipal count / national count | high |
| TUR | Syrians (24 provinces) | **PMM temporary-protection count by province, 26.11.2026** (total 2,194,018) | high |
| TUR | Kurds (14 eastern and south-eastern provinces + İstanbul; İzmir, Adana and Mersin anchored) | KONDA 2019 (13.4M, 17.7%; Istanbul about 17%); province Kurdish shares are judgement | low |
| SYR | Druze (Sweida anchor, Jaramana/Sahnaya, Hermon, Jabal al-Summaq), Alawites (Latakia, Tartus, Masyaf/Ghab, Homs), Kurds (Qamishli, Derik, Afrin, Kobani, Sheikh Maqsoud, Rukn al-Din; Hasakah anchor) | EUAA COI Syria Country Focus July 2025 (where each lives); shares judgement | low |
| IRQ | Yazidis (Sinjar, Duhok camps, Shekhan, Bashiqa), Assyrians (Qaraqosh, Ankawa, Tel Keppe/Alqosh, Duhok), Shabak (Nineveh Plains) | EUAA COI Iraq Targeting 2022 (Sinjar about 400k before 2014; Christians under 250k; Shabak villages) | low |
| LBN | Shia, Sunni, Alawite (voter registry shares by governorate), Maronite, Druze (heartlands, judgement); donors = other Lebanese confessions only | Ministry of Interior 2022 voter lists via L'Orient Today / Wikipedia | low (Alawite medium) |
| MAR | Shilha, Central Atlas, Riffian | **RGPH 2024 language use by region** (HCP via La Vie éco) × RGPH 2024 regional population, scaled to the circle | medium |
| DZA | Kabyles, Chaouis, Mozabites | MRG Algeria: Berbers (no census since 1966); shares judgement | low |
| LBY | Nafusi (Nafusa; Tripoli anchor), Other Amazigh (Zuwara, Ghadames, Awjila/Jalu, Sokna) | MRG Libya: Imazighen; shares judgement | low |
| EGY | Nubians (Aswan, Kom Ombo/Nasr al-Nuba) | DFAT Egypt CIR para 3.8 | low |
| SDN | Beja (Port Sudan, Red Sea hills; Kassala anchor), Nuba (Nuba Mountains), Fur (Jebel Marra, El Fasher/Tawila; Nyala anchor) | MRG Sudan (Beja 2018 profile) | low |
| ECU, PER, VEN, HND, NIC | Afro-Ecuadorians (Esmeraldas, Chota, Guayaquil), Afro-Peruvians (Lima, Chincha, Piura, Lambayeque, Trujillo), Wayuu (Guajira, Mara, Maracaibo), Afro-Venezuelans (Barlovento), Garifuna (north coast, Roatán), Creoles / Mestizos de la Costa Caribe / Miskitu (Caribbean regions) | national census counts already used in sources/<ISO3>; places = documented home areas; shares judgement | low |

Map problems these rows address (from the dots): Novi Pazar was 94% Serb; Bujanovac 5% Albanian; Gaziantep 2% Syrian;
Ağrı and Muş 14-16% Kurd, while Rize and Edirne were 8-10%; Qamishli and Afrin 5% Kurd; Alawites a flat 10%
everywhere; Sinjar 2% Yazidi and 60% "Kurd"; Qaraqosh 65% Kurd; every Lebanese district had the national mix
(Tripoli 27% Shia); Nador 3% Riffian and Marrakech 86% Central Atlas Amazigh; the Aurès 5% Chaoui; Nafusa 6% Nafusi;
Aswan 1% Nubian; Jebel Marra 2% Fur; Esmeraldas 1.6% Afro; Guajira 2% Wayuu; Garifuna under 1% on the coast;
Bluefields 0% Creole.

Already right, so no rows: As-Sweida (95% Druze), Tindouf camps (73% Sahrawi), Kirkuk and Tal Afar Turkmen, Kassala
Beja, Dilling Nuba. Ethiopia and Nigeria are placed by census zones or DHS regions, so the only Ethiopian item is
the Qemant convert. BOL, GTM, COL, BRA and MEX highland, Indigenous and Afro placement comes from their census units
or polygons and was not touched.

## 3. Not done (and why)

- **Syrian Christians (Wadi al-Nasara, Qamishli, Damascus) and Ismailis (Salamiyah):** no leaf for either; they sit
  inside `mena.syrian`. The relocate format cannot create them.
- **Egypt Copts by governorate:** I found no retrievable official table (the 1996 census table is cited only second
  hand). Copts stay at the national 5.7% everywhere.
- **Turkey Zaza** (Tunceli, Bingöl, Elazığ): not placed; there is no citable province split.
- **Lebanon Greek Orthodox, Greek Catholic and Armenians:** not placed. The Maronite and Druze shares are judgement,
  because only the Shia, Sunni and Alawite registry splits were retrieved (the L'Orient Today page returned 403). The
  registry records where a voter's father was registered, not where the voter lives, so Shia shares were moved toward
  Dahiyeh by judgement.
- **Iraq:** there is no ethnic breakdown in the 2024 census, so every Iraqi share is judgement. Turkmen were left as
  they are.
- **Western Sahara proper** (Laayoune vs Dakhla vs the east): not changed. Sahrawi and Moroccan settlers are uniform
  inside ESH, and I found no cited split.
- **North Macedonia** (Albanians by municipality, 2021 census): not attempted, for lack of time. It is the obvious next
  candidate for an official-census relocate like Serbia's.
- **Serbia Slovaks, Romanians and Croats in Vojvodina:** not done, but the same census book has the counts (only
  Bosniaks, Albanians and Hungarians were done).
- **Morocco:** the relocation mostly drains the Central Atlas homeland polygon over Marrakech, because the code takes
  people from outside the listed places in proportion to where they are. Marrakech should end up at roughly 15%
  Central Atlas, not 0. A convert row (Central Atlas → Moroccan Arab/Shilha in Marrakech city) would finish the fix
  but would lower the national RGPH total, so I left it out.
- **Totals that look off but were not my task:** Beja 4.3M (MRG about 2.2M), Nuba 3.4M, Libyan Tuareg 331k, Algerian
  Chaoui 2.6M. Relocation keeps these totals, so where a place hits the donor cap the excess is dropped, which here
  works in the right direction.

## Sources (URLs)

- CEO BOP 1/2026 tables: https://documents.dadesobertes.gencat.cat/ceo/docs/REO1167_taules_estadistiques.pdf
- Sociómetro Vasco 89: https://www.euskadi.eus/contenidos/informacion/sociometro_vasco_89/es_def/adjuntos/26sv89.pdf
- UPNA 2016 (Noticias de Navarra): https://www.noticiasdenavarra.com/politica/2016/12/06/45-1-ciudadanos-consideran-navarros-2701104.html
- CIS 3437: https://cis.es/documents/d/cis/es3437mar_a
- Fondazione di Sardegna / Ixè 2025: https://www.fondazionedisardegna.it/media/51/04566123572207/il_rapporto_ix_2025.pdf
- ARLeF/IRES 2023: https://arlef.it/app/uploads/comunicati-stampa/arlef_ires_cs_furlan-contat_it.pdf ; Segatti & Guglielmi: https://air.unimi.it/retrieve/dfa8b993-9b0d-748b-e053-3a05fe0a3a96/
- Ifop / R&PS 2025: https://www.ehbai.eus/wp-content/uploads/2025/08/Enquete-RPS-Inkesta.pdf
- Qemant 1994: https://journals.sub.uni-hamburg.de/ojs-files/journals/5/articles/666/public/666-2011-1-PB.pdf
- RZS 2022 census, ethnicity by municipality: https://publikacije.stat.gov.rs/G2023/PdfE/G20234001.pdf
- PMM Syrians by province: https://www.goc.gov.tr/gecici-koruma5638
- KONDA 2019 (Hürriyet): https://hurriyetdailynews.com/134-million-kurds-in-turkey-report-says-45200
- EUAA Syria Country Focus 2025: https://www.ecoi.net/en/file/local/2127045/2025_07_EUAA_COI_Report_Syria_Country_Focus.pdf
- EUAA Iraq Targeting 2022: https://www.ecoi.net/en/file/local/2067451/2022_01_EUAA_COI_Report_Iraq_Targeting_of_individuals.pdf
- Lebanon 2022 voter lists: https://today.lorientlejour.com/article/1297803/data-and-statistics.html (tabulated in https://en.wikipedia.org/wiki/Islam_in_Lebanon)
- RGPH 2024 languages by region: https://www.lavieeco.com/au-royaume/rgph-un-marocain-sur-quatre-utilise-lamazigh-au-quotidien/
- MRG Algeria Berbers: https://www.refworld.org/reference/countryrep/mrgi/2008/en/111476 ; MRG Libya Imazighen: https://www.refworld.org/docid/5b9fb61e7.html ; MRG Sudan Beja: https://www.refworld.org/reference/countryrep/mrgi/2018/en/61721
- DFAT Egypt: https://www.dfat.gov.au/sites/default/files/country-information-report-egypt.pdf
- Latin America: the census sources already cited in sources/ECU, PER, VEN, HND, NIC national_targets.csv (URLs in each row); MRG Afro-Ecuadorians: https://minorityrights.org/communities/afro-ecuadorians/
