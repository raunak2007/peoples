# Final fixes: internal migrants in big cities of modelled countries

Written: `taxonomy/overlays/relocate_cities.csv` (62 rows, 11 countries; 7 of them are "anchor" rows, explained
below). No code, no `groups.yaml` and no existing overlay file was edited, and nothing was built. Every leaf id was
checked against `taxonomy/groups.yaml`.

"Before" is the current map: the dots in `data/dots/<ISO3>.parquet` inside the same circle. "After" comes from
re-running the relocate step (`pipeline/overlay.py: relocate`) on those dots, with all existing `relocate_*.csv`
rows plus the new ones, in the order the build reads the files. It is an estimate, not a build. Shares are
percentages of everyone in the circle. Each row's note gives the wanted count and what share of the circle it is.

## How the rows work (read this first)

- **Points only.** As `rest.md` explains, tier-4 units are large GREG classes, and most of these countries have no
  cached ADM1 file. Every row is therefore a point with a radius sized to the built-up city. The circle's population
  from the dots is in each note.
- **Sizing.** A city's cited share (census or survey) is multiplied by the people in the circle, then divided by
  the group's national total in `data/stats/<ISO3>.json`. Where a census gives the city's count of a group, the
  share is that count divided by the census national count.
- **Donors.** Most rows leave donors empty, so they swap with everyone else in the city. Where the model
  over-represents certain groups in a city, the row's donors are those groups:
  - Kathmandu: Newar, Magar and the Tarai languages.
  - La Paz: Quechua.
  - Lima: mestizos.
- **Two rows for one city.** Kathmandu (Nepali) and La Paz–El Alto (Aymara) each have two rows for the same place
  with different donors. Shares are split between the rows in proportion to their wants, so the two rows together
  remove the right amount of each over-represented group. Each row's note says so.
- **Anchors (Iran only).** Relocation drains the group in proportion from every place outside the listed places.
  For Iranian Azeris that would have lowered Tabriz from 82% to 61% Azeri.
  - The anchor rows list the homelands: East Azerbaijan, Ardabil, Zanjan/Qazvin, Urmia, Gilan, Mazandaran and
    Lorestan. Each anchor's share is the people it holds now, and its donors are the group itself, so the swap
    there is a no-op.
  - The homeland is then shielded. The city rows draw instead on the thin 6% spread of Azeris (and of Gilaks,
    Mazanis and Lurs) that the model puts in Mashhad, Isfahan, Shiraz and elsewhere.
  - The code divides the group's deficit among all places in proportion to their wants. The city shares are
    therefore scaled up (×1.2 to ×5; the factor is in each note) so the cities still get their full deficit.
    The share column of those rows is a mechanical value, not the cited share. The cited share is in the source
    and note.

## Which listed countries are modelled

- **Modelled (tier 4, national targets only):** IRN, THA, AZE, UZB, KGZ, TJK, MNG, IRQ, EGY, DZA, LBY, TUN, SDN, YEM,
  PHL, KHM, LAO, MMR, NPL, LKA, PER, BOL, ECU, VEN, GTM, HND, NIC, UGA, TZA, AGO and ZWE. DZA and TUN have no
  `sources/` folder (EPR targets).
- **Adapter, so skipped:** SAU (also skipped by the brief), COL (Bogotá), SEN (Dakar), CIV (Abidjan), GHA (Accra),
  MOZ (Maputo) and ZMB (Lusaka).

## Cities changed

| City (circle) | Before | After | Source | Conf. |
|---|---|---|---|---|
| **Tehran** (25 km, 11.2M) | Persian 84.8, Azeri 6.6, Kurd 4.2, Lur 0.8, Gilak 0.7, Mazani 0.5 | Persian 59.7, Azeri 28.5, Kurd 2.9, Gilak 2.6, Mazani 2.6, Lur 2.0 | Public Culture Council survey 1389/2010, Tehran province: Persian 58.9, Azeri 30.3, "northern" 5.5, Lur 2.1, Kurd 1.8 | medium; Gilak/Mazani split low |
| **Karaj** (12 km, 2.1M) | Persian 85.0, Azeri 6.8, Kurd 3.7 | Persian 53.6, Azeri 30.1, Kurd 6.4, Lur 2.8, Gilak 2.7, Mazani 2.7 | same survey, Alborz province: Persian 48.5, Azeri 34.6, Kurd 6.4, northern 6, Lur 3.5 | medium |
| **Qom** (10 km, 1.2M) | Persian 84.4, Azeri 6.8 | Persian 67.9, Azeri 25.2 | same survey, Qom province: Persian 67.2, Azeri 23.5 | medium |
| **Baku** (25 km, 3.2M) | Azeri 98.4, Russian 0.5 | Azeri 96.2, Russian 2.1, Tatar 0.4, Ukrainian 0.4 | 2019 census: Baku 65,418 Russians of 71,046 nationally; MRG: Ukrainians "mainly in Baku"; Presidential Library: Tatars the third group of Baku | Russian high; Ukr./Tatar low |
| **Tashkent** (20 km, 3.0M) | Uzbek 91.5, Russian 6.6, Korean 0.1, Tatar 0.1 | Uzbek 86.7, Russian 9.1, Tatar 1.4, Korean 1.2 | 2023 census (released 26 Nov 2026): Russians 300k of 607k in Tashkent city; Uzbeks 84.4% of the city. Koreans/Tatars: Great Russian Encyclopedia (older city shares) | Russian high; Kor./Tatar low |
| **Bishkek** (15 km, 1.4M) | Kyrgyz 78.0, Uzbek 9.8, Russian 9.4, Uyghur 0.2 | Kyrgyz 86.1, Russian 9.3, Uzbek 0.8, Uyghur 0.6, Kazakh 0.5, Korean 0.4 | 2022 census Book III Bishkek: Kyrgyz 85.1, Russian 10.0, Uzbek 1.3, Uyghur 0.7, Kazakh 0.6, Tatar 0.4, Korean 0.4 | high |
| **Osh** (8 km, 0.45M) | Kyrgyz 76.1, Uzbek 23.4 | Kyrgyz 56.1, Uzbek 43.6 | 2022 census Book III Osh city: Kyrgyz 59.0, Uzbek 38.2 | medium (via oblast rows) |
| **Dushanbe** (15 km, 1.9M) | Tajik 93.4, Uzbek 5.6, Russian 0.6 | Tajik 92.5, Uzbek 5.5, Russian 1.4 | Agency on Statistics (via ru.wikipedia): Tajik 89.5, Uzbek 6.7, Russian 2.6 | medium |
| **Kathmandu valley** (13 km, 2.9M) | Newar 33.7, Nepali (hill castes) 19.8, Magar 10.0, Urdu 4.5, Tamang 4.4, Tharu 4.1, Maithili 4.0, Doteli 3.3 | Nepali 45.0, Newar 23.7, Tamang 12.0, Magar 2.9, Rai 2.4, Gurung 2.0, Urdu 1.3, Tharu 1.2 | 2021 census caste/ethnicity by district (Kathmandu + Lalitpur + Bhaktapur = 3.03M): hill castes 45.0, Newar 23.6, Tamang 12.0, Magar 4.4, Rai 2.4, Gurung 2.0, Tharu 1.1 | high |
| **Colombo + Gampaha** (25 km, 4.0M) | Burgher 0.0, Malay 0.1 | Burgher 0.5, Malay 0.4 | 2012 census by district: Burghers 24,090 of 38,293 and Malays 27,164 of 44,130 in the two districts (Malays 8,164 in Hambantota, also placed) | high |
| **Lima + Callao** (30 km, 10.8M) | Quechua 1.3, Aymara 0.2 | Quechua 12.2, Aymara 1.0 | INEI 2017 self-identification: 1.29M of 5.77M Andean Indigenous (22.3%) in Lima province + Callao | Quechua medium, Aymara low |
| **Arequipa** (12 km, 1.1M) | Quechua 1.3, Aymara 0.2 | Quechua 26.3, Aymara 2.9 | INEI 2017: Arequipa department 387,623 Andean (6.7%); city taken as 80% of the department | medium/low |
| **La Paz + El Alto** (15 km, 1.9M) | mestizo 68.1, Quechua 16.3, Aymara 10.2 | mestizo 61.2, Aymara 31.9, Quechua 1.5 | 2024 census by municipality: Aymara La Paz 141,261, El Alto 390,063, Achocalla 23,925; Quechua 30,583 | high |
| **Cochabamba metro** (15 km, 1.0M) | Quechua 1.2, Aymara 7.1 | Quechua 25.0, Aymara 4.1 | 2024 census: Quechua 268,185 in the six metro municipalities | high |
| **Santa Cruz metro** (15 km, 2.0M) | Aymara 7.6, Quechua 1.3 | Quechua 5.6, Aymara 5.4 | 2024 census: Quechua 66,399 in four metro municipalities (Aymara 24,610, so still too high, see below) | high |
| **Greater Cairo** (30 km, 25.0M) | Sudanese 0.4, Syrian 0.1 | Sudanese 2.3, Syrian 0.5, Beja 0.3, Nuba 0.2 | UNHCR registered refugees by governorate, 30 Apr 2026: Giza 572,625 + Cairo 321,942 + Kalyobia 23,018 of 1,100,593 (83%) | medium (Sudanese Arab); low (others: no split by nationality) |
| **Alexandria** (20 km, 5.9M) | Sudanese 0.3 | Sudanese 1.2 | same, Alexandria 90,301 (8.2%) | medium/low |
| **Aswan** (12 km, 0.5M) | Sudanese 0.6 | Sudanese 2.6 | same, Aswan 18,855 (1.7%) | medium/low |
| **Basra + Zubair** (20 km, 2.4M) | Afro-Iraqi 0.5 | Afro-Iraqi 5.9 | MRG: "the majority live in Basra" (no count; 60% used) | low |

Side effects, estimated:
- **Iran:**
  - The homeland cities are unchanged: Tabriz 82.5 → 82.6, Ardabil 80.8 → 80.9, Rasht 63.5 → 63.5,
    Khorramabad 59.4 → 59.5.
  - Mashhad and Isfahan lose most of their flat Azeri spread (6.4 → 3.6). Sari's Azeri share falls 12.7 → 7.1.
- **Kyrgyzstan:** the Bishkek and Chuy surplus Uzbeks go back south through three rows for the Uzbek belts of
  Osh, Jalal-Abad and Batken oblasts (census oblast counts 417,040, 321,105 and 77,226). Jalal-Abad city comes out
  at about 50% Uzbek, with no city census figure to check against.
- **Peru:** the national Quechua/Aymara totals are fixed, so putting 22% of them in Lima drains the highlands by
  about 26%. Cusco city goes 43.9 → 33.0% Quechua and Puno 45.3 → 37.2% Aymara. That follows from the census (a
  fifth of Andean self-identifiers live in Lima). It also suggests the national Quechua share (17.1% of all ages,
  against 24.9% Andean among people aged 12+ in 2017) is on the low side. I did not touch `national_targets.csv`.
- **Bolivia:** the Quechua the model had in La Paz is swapped to where the Aymara came from, mostly the Altiplano.
  The later Quechua rows then pull most of it on to Cochabamba. Rural Altiplano (60 km) goes Aymara 23 → 35,
  Quechua 14 → 5.
- **Iraq:** Baghdad's Afro-Iraqi share falls 0.5 → 0.2.

## Checked and left as they are

| City | Current map | Why no row |
|---|---|---|
| Ulaanbaatar | Khalkh 92.8, Kazakh 2.1, Dariganga 1.1, Bayad 0.9, Buryat 0.3 | plausible mix of Mongol subgroups; no city table found to show a clear error |
| Baghdad | Arab 92.7, Kurd 5.9 (Faili Kurds) | plausible; no census ethnicity (2024 census has none) |
| Basra Kurds | Kurd 5.8 | too high, but relocate cannot push a group out of a city without spreading it nationwide; flagged |
| Algiers / Oran | Kabyle 16.3 / 6.9, other Amazigh 9-10 | Algiers already has a Kabyle row (relocate_rest2); no census since 1966 |
| Tripoli (LBY) / Tunis | already mixed / 99.5 Tunisian Arab | Tripoli rows exist; Tunisia is homogeneous |
| Khartoum / Port Sudan | Arab 84 / Arab 49, Nuba 13, Beja 12 | totals are already displacement-adjusted (region_population_2026); no source gives the ethnic make-up of IDPs or of the remaining population |
| Sana'a / Aden | Yemeni 98.5, Muhamasheen 1.2 | internal migrants are all `mena.yemeni`; no count of Muhamasheen or Somali refugees by city found |
| Manila (25 km) | Tagalog 69.5, Bisaya 7.2, Cebuano 5.2, Hiligaynon 3.7, Bikol 2.4, Waray 2.3, Ilocano 2.2 | already a national mix (existing PHL rows place the homelands); plausible |
| Phnom Penh | Khmer 98.5, Viet 1.1 | a Vietnamese row exists (relocate_asia); no Cham/Chinese city figure |
| Vientiane | Lao 86.9, Hmong 4.2, Khmu 3.0 | plausible |
| Yangon | Bamar 88, Karen 3, Rakhine 2.2, Han 1.9, Shan 1.7 | 2014 census ethnicity never published |
| Guatemala City | 8 km core: Ladino 83.6, white 6.0, Maya about 9 | 2018 census Guatemala municipality: Maya 7.1% (via NIMD municipal profile citing INE). Core is about right. The 20 km circle has 14% Kaqchikel, but that includes the Kaqchikel towns of San Juan and San Pedro Sacatepéquez. |
| Quito / Guayaquil | Quito: Kichwa about 5, Montubio 6.1 / Guayaquil: Afro 4.5, Montubio 5.4 | Montubio in Quito looks high, but I had no time to pull the 2022 canton tables |
| Caracas, Tegucigalpa, Managua | — | plausible for the census categories used |
| Harare, Bulawayo | Shona 94.6 / Ndebele 74.5 | plausible |
| Kampala | Baganda 32, Banyankole 21.5, Bakiga 12.6, Lango 11.1 | looks wrong (Lango 11%), but the UBOS 2014 and 2024 Kampala profiles have no ethnicity table; nothing to cite |
| Dar es Salaam | very mixed, no Zaramo in the top 10 | Tanzania has no ethnic census |
| Luanda | Mbundu 51.6, Ovimbundu 15.2, Chokwe 11, Kongo 6.9 | the 2014 census asks home language only (85% Portuguese); no ethnic source |

## Not done (and why)

- **Bangkok (Isan, Northern Thai).** The map has Isan at 9.5% in a 20 km circle. The only sources are
  qualitative: "at least a quarter" (Wikipedia, uncited) and Britannica. A city row would also join the existing
  Isan homeland rows in `relocate_asia.csv`. The code divides the deficit among all of a group's places in
  proportion to their wants, so in the estimate Bangkok gained only 1.9 points while Khon Kaen rose from 90 to 96%
  Isan. A clean fix needs either the homeland rows rewritten with anchor-style donors or a code change.
  Northern Thai (7.6% in Bangkok) looks too high next to Isan, but I found no source.
- **Tehran Kurds.** The survey gives 1.8% for Tehran province and the map has 4.2%. Relocate can only add, so this
  is left as it is.
- **Tashkent region Kazakhs** (census: 336k of 707k): this is not a city, so not done.
- **Karakalpaks** in Tashkent (13,500) and **Dungans** in Bishkek (2,779): too small to matter.
- **Baku Lezgins and Talysh:** I found no city count.
- **Bishkek Russians:** no row. The 15 km circle already holds 135k Russians (9.4%), matching the census 10.0%.
- **Santa Cruz Aymara:** 5.4% after, against about 1.5% in the 2024 census. The Aymara rows only drain the rest of
  the country in proportion.
- **Kampala, Luanda, Dar es Salaam, Yangon, Sana'a/Aden, Khartoum:** no citable city composition.

## Sources

- Public Culture Council survey 1389 (Ketab Nashr 2012), provincial tables as given in Persian Wikipedia:
  [Tehran](https://fa.wikipedia.org/wiki/%D8%A7%D8%B3%D8%AA%D8%A7%D9%86_%D8%AA%D9%87%D8%B1%D8%A7%D9%86),
  [Alborz](https://fa.wikipedia.org/wiki/%D8%A7%D8%B3%D8%AA%D8%A7%D9%86_%D8%A7%D9%84%D8%A8%D8%B1%D8%B2),
  [Qom](https://fa.wikipedia.org/wiki/%D8%A7%D8%B3%D8%AA%D8%A7%D9%86_%D9%82%D9%85)
- Azerbaijan 2019 census, Baku table: https://en.wikipedia.org/wiki/Baku#Demographics ;
  MRG Azerbaijan: https://minorityrights.org/country/azerbaijan/ ; https://bakucity.preslib.az/en/page/qPf6G5CZ1H
- Uzbekistan 2023 census (Kun.uz, 26 Nov 2026):
  https://kun.uz/en/news/2026/11/26/census-reveals-ethnic-and-linguistic-composition-of-uzbekistans-population-62373 ;
  Great Russian Encyclopedia, Tashkent: https://znanierussia.ru/articles/%D0%A2%D0%B0%D1%88%D0%BA%D0%B5%D0%BD%D1%82
- Kyrgyzstan 2022 census Book III:
  [Bishkek](https://stat.gov.kg/media/publicationarchive/2a645aed-5154-4518-b114-dc97239a3a83.pdf),
  [Osh city](https://stat.gov.kg/media/publicationarchive/3b7b91ed-eb67-47e7-a422-c618c3bdd0d4.pdf),
  [Osh oblast](https://stat.gov.kg/media/publicationarchive/f76c9a54-0edf-4cfd-91df-8d01379a128b.pdf),
  [Jalal-Abad](https://stat.gov.kg/media/publicationarchive/ad52f290-cb14-4ff1-9179-d0ad0f38b09d.pdf),
  [Batken](https://stat.gov.kg/media/publicationarchive/3317159b-12f8-4ccf-811c-64eb8ec25ece.pdf); national counts
  from the [national volume](https://stat.gov.kg/media/publicationarchive/0f717d2d-5078-4e18-8b56-fb2a530462a2.pdf)
- Dushanbe: https://ru.wikipedia.org/wiki/%D0%94%D1%83%D1%88%D0%B0%D0%BD%D0%B1%D0%B5 (Agency on Statistics)
- Nepal 2021 census caste/ethnicity report, Annex 1:
  https://www.lahurnip.org/uploads/resource/file/caste-ethnicity-report-nphc-2021.pdf
- Sri Lanka 2012 census, Statistical Abstract 2024 Table 2.11: https://www.statistics.gov.lk/abstract2024/CHAP2/2.11.pdf
- INEI 2017, La autoidentificación étnica, cap. 3.1:
  https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1642/cap03_01.pdf
- INE Bolivia Censo 2024, cuadro 3.09.09.06 (by municipality): https://nimbus.ine.gob.bo/index.php/s/ADWHk8B7ZFWKxqP
- UNHCR Egypt registered population, 30 April 2026: https://data.unhcr.org/en/documents/details/122324
- MRG Black Iraqis: https://minorityrights.org/communities/black-iraqis/
- Guatemala municipality 2018 (not used for a row):
  https://centralamerica.nimd.org/wp-content/uploads/2024/03/CARACTERIZACION-MUNICIPAL-DE-CIUDAD-DE-GUATEMALA.pdf
