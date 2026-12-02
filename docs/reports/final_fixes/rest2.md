# Final fixes round 2 (task `rest`): regional identities, Syrian Christians and Ismailis, census placement, totals

Files written:
- `taxonomy/overlays/convert_rest2.csv` (30 rows)
- `taxonomy/overlays/relocate_rest2.csv` (314 rows)
- `taxonomy/proposed/final2_rest_new_leaves.csv` (7 leaves)
- `sources/SDN/national_targets.csv` (2 rows changed: Beja and Sudanese Arab)
- `sources/LBY/national_targets.csv` (2 rows changed: Tuareg and Libyan Arab)

No code was edited and nothing was built. I followed the lead's note that `admin2` now works: wherever a municipality,
district or department table exists, rows use real boundaries (admin1 or admin2), not circles. Expected sizes below
come from the current dots and are approximate. The generator is
`/tmp/claude-0/-home-user-peoples/131d9ac5-4963-5812-95fd-9812af017cd8/scratchpad/rest2/gen/build.py` (its log is
`gen/build_log.txt` in the same folder).

**The lead must delete 5 rows of convert_rest.csv and 73 rows of relocate_rest.csv** (listed at the end). The new rows
replace them. Relocate rows are grouped by group across all relocate_*.csv files, so an old row left in place would be
combined with the new rows for the same group.

## 1. Regional identities (convert)

| Place | Rows | From → to | Share | Source | About |
|---|---|---|---|---|---|
| Région Bretagne (admin1) | 1 | French → **Breton** (new) | 0.34 | Ifop for R&PS, Aug 2025: "d'abord un Breton" 34% (historic Brittany, n=500) | 1.08M |
| Bas-Rhin, Haut-Rhin (admin2) | 1 | French → **Alsatian** (new) | 0.31 | same survey: "d'abord un Alsacien" 31% (Alsace sub-sample, n=323) | 0.47M |
| Comunitat Valenciana (admin1) | 1 | Spanish → **Valencian** (new) | 0.072 | CIS barometer, Sept 2018: only Valencian 1.0 + more Valencian 6.2 | 0.26M |
| Canarias (admin1) | 1 | Spanish → **Canarian** (new) | 0.524 | Gobierno de Canarias identity study, July 2025 (n=2,000): only 11.1 + more Canarian 41.3 | 0.92M |
| Andalucía (admin1) | 1 | Spanish → **Andalusian** (new) | 0.267 | centrA "Identidad de Andalucía 2026" (n=2,800): only 1.8 + more Andalusian 24.9 | 1.85M |
| Pyrénées-Orientales (admin2) | 1 | French → Catalan | 0.19 | as before (Ifop 2025); replaces the 50 km circle | 0.06M |
| Sardegna (admin2) | 1 | Italian → Sardinian | 0.398 | as before (Ixè 2025); replaces the 150 km circle (ITA ADM2 = regions) | — |

Notes:
- **Bretons.** The share applies to the four-department region only. Loire-Atlantique was in the survey area but gets no
  department split, so it is left French (conservative). As for Corsica, the survey has a single "first of all" item,
  not the Moreno scale.
- **Alsatians.** France's ADM2 units are departments, so Bas-Rhin and Haut-Rhin follow the real Alsace boundary.
  Moselle ("Mosellan" 11%) has no leaf and is not converted.
- **Valencians.** A survey does exist. Under the owner's rule the share is 7.2% (CIS, Sept 2018, as reported by
  Valencia Plaza; regional subsample about 400). Two cross-checks:
  - the Generalitat's June 2017 survey gives 12.3% (1.5 + 10.8);
  - the Generalitat/Cotesa survey of Dec 2023 (n=3,500) leaves at most 14.7% for only/more Valencian (the article
    gives only the other categories).

  I used the lowest figure (low confidence). The CIS 2023 pre-election study (3402) has no identity item. Valencians
  get their own leaf (`seu.valencian`), not Catalan, because they self-identify as Valencian.
- **Canarians and Andalusians (POLICY FLAG).** Both surveys ask the only/more question, so they meet the owner's rule.
  Together they add about 2.8M dots, and Andalusia's share has doubled since 2022 (13.9% to 26.7%). The lead should
  confirm. To drop either one, delete its leaf and its single row.
- **Not added:**
  - **Balearics:** no only/more survey found (an IBES/EOIB search found no identity item).
  - **Asturias:** the only Moreno figures found (2.0 + 17.2) come from an undated, old CIS regional study.
  - **Savoyards:** the 2025 Ifop figure is 30%, but the item is not the Moreno question and the brief asked only for
    Bretons and Alsatians.
  - **Italy (Sicily, Veneto):** no representative only/more survey found.
  - **Friuli:** kept as the point row. The Friuli Venezia Giulia region (ADM2) includes Trieste, which is outside the
    Friulian-speaking area.
- The alt_names "Bretons" and "Alsatians" on `nwe.french_people` should be removed when the leaves are merged.

## 2. Syrian Christians and Ismailis (new leaves; convert from `mena.syrian`, Syrian districts as admin2)

- **`mena.syrian_christian`, about 200,000.**
  - **Source.** EUAA COI Syria Country Focus (July 2025), §2.4.5: there is no official data. Estimates are 2% (Vatican
    News, March 2025) or about 300,000 (Church Times, Dec 2025).
  - **Total.** 2% of the map's 25.2M is about 500k. The Assyrian/Syriac (1.0%) and Armenian (0.2%) leaves already hold
    300k of that, which leaves about 200k Arabic-speaking Christians (Greek Orthodox, Greek Catholic, Maronite, Latin,
    Protestant) inside "Syrian".
  - **Placement.** 16 district rows split this by judgement among the places EUAA and MRG name:

    | District | Share converted | Places |
    |---|---|---|
    | Tall Kalakh | 23% | Wadi al-Nasara |
    | Safita | 24% | Safita, Mashta al-Helu |
    | Muhradah | 16% | Mhardeh |
    | As-Suqaylabiyah | 11% | Suqaylabiyah |
    | Damascus | 2.9% | Bab Touma, Qassa |
    | Homs | 2.3% | |
    | Lattakia | 5.5% | |

    Smaller shares go to Saidnaya/Maaloula/Yabroud, Jaramana, Aleppo, Hama, Tartus and the Hauran. Syriac Orthodox
    stay `mena.assyrian`. Confidence: low.
- **`mena.syrian_ismaili`, about 153,000 of EUAA's 250,000** (§2.4.3: Salamiyah, Masyaf, Qadmus).
  - As-Salamiyeh district: 56% of "Syrian".
  - Masyaf: 35%.
  - Qadmus: a 5 km point. It is a sub-district of Banyas, so no admin2 polygon exists for it.
  - Ismailis in Damascus, Hama city and Latakia are not placed (conservative).
  - The id is country-specific, like the Alawite leaf, because Ismailis elsewhere are not Arab.
- **Lebanese and Iraqi Christians:** leaves already exist (Lebanese confessions; `mena.assyrian` covers
  Iraq), so nothing new.
- **Also in Syria (relocate, low):**
  - `mena.assyrian`: Qamishli 0.15, Al-Hasakeh 0.15, Al-Malikeyyeh 0.05, Aleppo (Jebel Saman) 0.15, Damascus 0.08,
    Homs 0.07. Before, it was a flat 1% everywhere.
  - `iac.armenian_people`: Aleppo 0.60, Damascus 0.12, Qamishli/Hasakah 0.10, Latakia 0.05. The map had most
    Armenians in Deir ez-Zor.
- **Al-Hasakeh district fix (convert, low).** The map had Hasakah city 99% Kurdish (Kurdish homeland polygon plus the
  relocate_rest anchor). 55% of the Kurds in the district are converted to Arab 0.8 / Assyrian 0.2, which leaves about
  a third Kurdish. EUAA describes the area north of the city as Kurdish or mixed and the south as Arab. The anchor row
  must be deleted.
- **Iraq.** The three convert_rest points (Erbil, Mosul, Khanaqin) are now district rows with the same shares. Four IRQ
  relocate points are now districts (Sinjar, Al-Shikhan for Yazidis; Al-Hamdaniya, Tilkaef for Assyrians). The Duhok
  camps, Bashiqa, Ankawa, Duhok villages and Shabak rows stay as points: none of them matches a whole district.

## 3. Copts and Zaza

- **Copts (EGY, 7 governorate rows, low).** I could not retrieve any governorate table:
  - the 1986 census is the last with religion (UK CPIN Aug 2026, DFAT Dec 2025);
  - the Durham 1986 paper, the dialogueacrossborders 1986 analysis and the QScience 2013 EDHS paper all returned 403;
  - Wikipedia has no table.

  The rows use judgement targets for each governorate's share of Copts. The ranking comes from the cited sources
  (Minya-Asyut, Asyut-Sohag, Cairo-Giza-Qalyubia, Luxor clusters; Asyut, Minya, Sohag and Cairo highest in 1986). The
  rest of the Copts end up at about 3% across the Delta, Giza and Alexandria.

  | Governorate | Target Copt share |
  |---|---|
  | Minya | 18% |
  | Asyut | 18% |
  | Sohag | 11% |
  | Qena | 8% |
  | Luxor | 8% |
  | Beni Suef | 7% |
  | Cairo | 7% |
- **Zaza (TUR, 10 province rows, low).** The only official source is the 1965 census by province (Buran 2012 via
  Wikipedia): Diyarbakır 57.7k, Elazığ 30.9k, Bingöl 30.9k, Şanlıurfa 14.6k, Adıyaman 6.7k. It recorded most Tunceli
  speakers as Kurdish (33.4k Kurdish vs 2.4k Zaza). The rows therefore use judgement targets for the Zaza share of each
  province's population, ordered by that census:

  | Province | Target Zaza share |
  |---|---|
  | Tunceli | 55% |
  | Bingöl | 50% |
  | Elazığ | 20% |
  | Diyarbakır | 12% |
  | Muş | 8% |
  | Adıyaman | 6% |
  | Şanlıurfa | 5% |
  | Erzincan | 5% |
  | Erzurum | 2% |
  | Sivas | 2% |

  Together these place about 765k of 1.78M; the rest stays in the western cities. Donors are Kurds and Turks. I found
  no KONDA province or district split (the KONDA 2006 file is HTML, not the report), so the rows are provinces, not
  districts.
- **Kurds (TUR).** The 15 circle rows plus 3 anchors are re-expressed as province rows with the same judgement targets
  (KONDA 2019). Bingöl is lowered to 40% and Diyarbakır to 65% because the Zaza now sit there.

## 4. North Macedonia and Serbia (census by municipality, admin2, high)

- **MKD**: Census 2021 table T1008P21 (MakStat API) by municipality. Rows cover every municipality holding at least 1%
  of each group: Albanians 19, Turks 26, Roma 23, Serbs 20, Bosniaks 16.
  - The share is the municipal count / the national count. The 132,260 people counted from administrative records
    have no ethnicity, so they are not in the denominator.
  - Kičevo 2021 = old Kichevo|Zajas|Oslomej|Drugovo|Vraneshtitsa in geoBoundaries.
  - Map before: Aerodrom had 12k Albanians (census: 851).
  - The donor cap binds in Zhelino, Plasnica and Shuto Orizari. The map's Roma total (198k, from the Council of Europe
    estimate) is four times the census count, so Shuto Orizari can't take its full share.
- **SRB**: Census 2022 book "Ethnicity: data by municipalities and cities", Table 2. I aligned the two printed page
  halves by row sums; all 575 rows check.
  - Slovaks (14), Romanians (15), Croats (13), Rusyns (9), as asked.
  - Bulgarians (11; Bosilegrad, Dimitrovgrad), Vlachs (15; Bor, Negotin, Petrovac …) and Bunjevci (4) were added at no
    extra cost.
  - Hungarians (21), Bosniaks (5) and Albanians (4) are redone as municipalities. These replace the 17 relocate_rest
    points.
  - The map's Slovak total (53.7k) is above the census count (41.7k), so Kovačica and Bački Petrovac approach the cap.

## 5. Low-confidence rows: upgrades

| Country | New basis | Confidence | Replaces |
|---|---|---|---|
| PER | **Censos 2025** (Ministerio de Cultura/INEI, "Identificación étnica en el Perú", Nov 2026): share of all Afro-Peruvians by department: Piura 21.6, La Libertad 15.3, Lima 13.3, Cajamarca 12.1, Lambayeque 10.4 (admin1) | high | all 5 PER rows (Lima 0.42 was far too high) |
| VEN | **Censo 2011** Cuadro 2.12 (negra + afrodescendiente % by state) × 2011 state population: 17 state rows for Afro-Venezuelans; Wayuu: Zulia holds 0.92 of the group (Cuadro 2.13), split by judgement into Páez/Guajira 0.22, Mara 0.15, Maracaibo + San Francisco 0.38, rest of Zulia 0.17 (admin2) | high / low | Barlovento + 3 Wayuu points |
| NIC | **Censo 2005** Cuadro 8 by department/region (Miskitu RAAN 85%, Jinotega 6.7%; Creole RAAS 83.5%, RAAN 8.6%; Costa Caribe mestizos RAAN 57%, RAAS 39.7%), placed in the municipalities the literature names (admin2) | medium | all 7 NIC rows |
| HND | Census table (INE Tomo 6) blocked (proxy 502): same judgement shares, now on Garifuna municipalities | low | 5 HND circles |
| ECU | Censo 2022 province table not retrievable (block page): same judgement shares, now cantons | low | 4 ECU circles |
| DZA | No census since 1966: judgement targets as wilaya shares (Tizi Ouzou 85% Kabyle, Béjaïa 75, Bouira 40, Boumerdès 25, Algiers 20; Batna 55% Chaoui, Khenchela 50, Oum El Bouaghi 40; 75% of Mozabites in Ghardaïa) | low | 8 DZA circles |
| SYR, IRQ, TUR | see sections 2-3 (districts/provinces) | low | listed below |

Could not improve, so these rows stay:
- **LBN.**
  - The district-level voter registry is blocked: L'Orient Today returned 403, and the Wikipedia API rate-limited me.
  - The rows can't be re-expressed as districts without losing Dahiyeh: Baabda district mixes Dahiyeh with Christian and
    Druze mountain villages.
- **LBY.** There is no ADM2 file and no data.
- **SDN.** There is no data.
- **SYR.** The Druze, Alawite and Kurd judgement circles are unchanged. They could become district rows later
  (Alawites: Lattakia|Jablah|Al-Haffa|Al-Qardaha, Tartous|Banyas|Safita|Dreikish|Sheikh Badr).
- **IRQ.** The remaining points: Duhok camps, Bashiqa, Ankawa, Duhok villages, Shabak.
- **EGY.** The Nubian point is unchanged.
- **MAR.** The rows are medium confidence (RGPH 2024), not low, so I did not redo them.

## 6. Totals

- **Beja (SDN)**: 0.09 → **0.05**, about 2.4M (was 4.3M).
  - Sources: MRG says the total is "approximately 2-3 million" including Egypt and Eritrea; Wedekind et al. 2007 say
    "as many as 2 or 3 million"; I subtracted about 0.2M for Eritrea and Egypt.
  - The excess 0.04 goes to Sudanese Arab (0.697 → 0.737; CIA "approximately 70%"). Eastern Sudan's non-Beja people
    are Arab (Shukriya, Lahawiyin; Rashaida are separate).
  - The Beja relocate shares in relocate_rest.csv are fractions of the group, so they still work.
- **Nuba**: unchanged. 3.4M is below MRG's 3.7M. CMI estimates about 2.5M in South Kordofan plus about 1M displaced
  near Khartoum. Not high.
- **Libyan Tuareg**: 0.043393 → **0.02**, about 155k (was 337k).
  - Source: Small Arms Survey, *Southern Libya Destabilized: The Case of Ubari* (2017), Box 1: "Estimates … range from
    60,000 to 250,000" (ACHPR/IWGIA 2009; IRIN 2012). I used the midpoint.
  - The excess 0.023393 goes to Libyan Arab (0.732467 → 0.75586).
- Both files still sum to 1.

## Sources (URLs)

- Ifop/R&PS 2025: https://www.ehbai.eus/wp-content/uploads/2025/08/Enquete-RPS-Inkesta.pdf
- CIS Sept 2018 Valencia (Valencia Plaza): https://valenciaplaza.com/el-cis-catalanismo-valencia ; GVA 2017: https://valenciaplaza.com/el-ocaso-del-catalanismo ; GVA/Cotesa 2023: https://valenciaplaza.com/el-57-de-los-valencianos-no-confia-en-mazon-aunque-la-mitad-considera-buena-su-gestion
- Gobierno de Canarias 2025: https://www3.gobiernodecanarias.org/noticias/canarias-presenta-el-mayor-estudio-sociologico-sobre-identidad-y-patrimonio-realizado-en-el-archipielago/
- centrA Identidad de Andalucía 2026: https://www.centrodeestudiosandaluces.es/encuestas/descargando/233/documento
- EUAA Syria Country Focus 2025: https://www.ecoi.net/en/file/local/2127045/2025_07_EUAA_COI_Report_Syria_Country_Focus.pdf ; EUAA Syria Security Situation 2024: https://www.euaa.europa.eu/print/pdf/node/23550
- EUAA Iraq 2022: https://www.ecoi.net/en/file/local/2067451/2022_01_EUAA_COI_Report_Iraq_Targeting_of_individuals.pdf
- MakStat Census 2021 T1008P21: https://makstat.stat.gov.mk/PXWeb/pxweb/en/MakStat/MakStat__Popisi__Popis2021__NaselenieVkupno__NaseleniePopis2021__EtnoKulturniKarakteristiki/T1008P21.px/
- RZS Census 2022 ethnicity by municipality: https://publikacije.stat.gov.rs/G2023/PdfE/G20234001.pdf
- UK CPIN Christians Egypt 2026: https://www.gov.uk/government/publications/egypt-country-policy-and-information-notes/country-policy-and-information-note-christians-egypt-august-2026-accessible
- 1965 Turkish census by province: https://en.wikipedia.org/wiki/1965_Turkish_census ; KONDA 2019: https://hurriyetdailynews.com/134-million-kurds-in-turkey-report-says-45200
- Peru 2025: https://infocultura.cultura.pe/sites/default/files/item/item1_1/file/2026-11/Identificacion%20etnica%20en%20el%20Per%C3%BA.pdf
- Venezuela 2011: https://ine.gob.ve/wp-content/uploads/2024/09/Censo-Nacional-2011.pdf
- Nicaragua 2005: https://www.inide.gob.ni/docu/censos2005/ResumenCensal/RESUMENCENSAL.pdf
- MRG Algeria: https://www.refworld.org/reference/countryrep/mrgi/2008/en/111476 ; MRG Beja: https://minorityrights.org/communities/beja/
- Small Arms Survey Ubari 2017: https://www.smallarmssurvey.org/sites/default/files/resources/SAS-SANA-BP-Ubari.pdf

## Rows the lead must delete

convert_rest.csv (5): ITA `Sardinia (whole island)`; FRA `Catalogne nord (Pyrénées-Orientales)`; IRQ `Erbil city and
plain`, `Mosul city`, `Khanaqin`.

relocate_rest.csv (73): every row for SRB eeu.bosniak, seu.albanian_people and eeu.hungarian_people; TUR iac.kurd; DZA,
PER, VEN, NIC, HND and ECU; plus SYR iac.kurd `al-Hasakah city` and four IRQ rows. Exact list (iso3 | group_id |
place_name):

| iso3 | group_id | place_name |
|---|---|---|
| SRB | eeu.bosniak | Novi Pazar (Sandžak) |
| SRB | eeu.bosniak | Tutin (Sandžak) |
| SRB | eeu.bosniak | Sjenica (Sandžak) |
| SRB | eeu.bosniak | Prijepolje (Sandžak) |
| SRB | eeu.bosniak | Priboj (Sandžak) |
| SRB | seu.albanian_people | Preševo |
| SRB | seu.albanian_people | Bujanovac |
| SRB | seu.albanian_people | Medveđa |
| SRB | eeu.hungarian_people | Subotica |
| SRB | eeu.hungarian_people | Kanjiža |
| SRB | eeu.hungarian_people | Bačka Topola |
| SRB | eeu.hungarian_people | Senta and Čoka |
| SRB | eeu.hungarian_people | Bečej |
| SRB | eeu.hungarian_people | Ada |
| SRB | eeu.hungarian_people | Temerin |
| SRB | eeu.hungarian_people | Mali Iđoš |
| SRB | eeu.hungarian_people | Novi Sad |
| TUR | iac.kurd | Diyarbakır |
| TUR | iac.kurd | Van |
| TUR | iac.kurd | Şanlıurfa (Urfa, Suruç, Viranşehir side) |
| TUR | iac.kurd | Mardin |
| TUR | iac.kurd | Batman |
| TUR | iac.kurd | Ağrı |
| TUR | iac.kurd | Muş |
| TUR | iac.kurd | Bitlis (Bitlis, Tatvan) |
| TUR | iac.kurd | Siirt |
| TUR | iac.kurd | Şırnak (Cizre, Silopi) |
| TUR | iac.kurd | Hakkâri (Hakkâri, Yüksekova) |
| TUR | iac.kurd | Bingöl |
| TUR | iac.kurd | Adıyaman |
| TUR | iac.kurd | Iğdır |
| TUR | iac.kurd | İstanbul |
| TUR | iac.kurd | İzmir |
| TUR | iac.kurd | Adana |
| TUR | iac.kurd | Mersin |
| SYR | iac.kurd | al-Hasakah city |
| IRQ | iac.yazidi | Sinjar district (Sinjar, Sinuni, Khanasor) |
| IRQ | iac.yazidi | Shekhan / Lalish / Ba'adhra |
| IRQ | mena.assyrian | Qaraqosh / Bakhdida (al-Hamdaniya) |
| IRQ | mena.assyrian | Tel Keppe, Tesqopa, Batnaya, Alqosh |
| DZA | mena.kabyle | Tizi Ouzou wilaya |
| DZA | mena.kabyle | Béjaïa wilaya (Soummam valley and coast) |
| DZA | mena.kabyle | Bouira east and Boumerdès east (Kabyle-speaking parts) |
| DZA | mena.kabyle | Algiers |
| DZA | mena.chaoui | Batna and the Aurès massif (Arris, T'kout) |
| DZA | mena.chaoui | Khenchela |
| DZA | mena.chaoui | Oum El Bouaghi and Aïn Beïda |
| DZA | mena.mozabite | M'zab valley (Ghardaïa, Beni Isguen, Melika, Bounoura, El Atteuf) and Guerrara/Berriane |
| ECU | afd.afro_ecuadorian | Esmeraldas, Atacames and Río Verde |
| ECU | afd.afro_ecuadorian | Northern Esmeraldas (San Lorenzo, Eloy Alfaro, Borbón) |
| ECU | afd.afro_ecuadorian | Chota-Mira valley (Imbabura/Carchi) |
| ECU | afd.afro_ecuadorian | Guayaquil |
| PER | afd.afro_peruvian | Lima and Callao |
| PER | afd.afro_peruvian | Chincha, El Carmen, Pisco and Cañete (Ica/Lima south coast) |
| PER | afd.afro_peruvian | Piura and Morropón/Yapatera |
| PER | afd.afro_peruvian | Chiclayo and Zaña (Lambayeque) |
| PER | afd.afro_peruvian | Trujillo (La Libertad) |
| VEN | ind.wayuu | Guajira municipality (Paraguaipoa, Sinamaica) |
| VEN | ind.wayuu | Mara municipality and northern Maracaibo |
| VEN | ind.wayuu | Maracaibo and San Francisco |
| VEN | afd.afro_venezuelan | Barlovento (Miranda) |
| HND | afd.garifuna | Atlántida coast: Tela, La Ceiba and villages |
| HND | afd.garifuna | Colón coast: Trujillo, Santa Fe, Iriona |
| HND | afd.garifuna | Cortés coast: Puerto Cortés, Travesía, Bajamar |
| HND | afd.garifuna | Gracias a Dios: Batalla, Plaplaya (Garifuna villages) |
| HND | afd.garifuna | Roatán: Punta Gorda |
| NIC | afd.nicaraguan_creole | Bluefields and Pearl Lagoon |
| NIC | afd.nicaraguan_creole | Corn Islands |
| NIC | afd.nicaraguan_creole | Bilwi (Puerto Cabezas) |
| NIC | mix.mestizo_costa_caribe | South Caribbean interior: El Rama, Nueva Guinea, Muelle de los Bueyes, Kukra Hill |
| NIC | mix.mestizo_costa_caribe | North Caribbean mining triangle: Siuna, Rosita, Bonanza |
| NIC | ind.miskitu | Río Coco / Waspam |
| NIC | ind.miskitu | Bilwi (Puerto Cabezas) and the north coast |
