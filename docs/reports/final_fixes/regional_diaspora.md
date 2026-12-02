# Regional identities outside their home region

**Owner's complaint:** "every single Catalan dot is in Catalonia". The convert rows in convert_rest.csv,
convert_rest2.csv, convert_asia.csv and convert_asia_han.csv act only inside each identity's home region, so
people of that identity living elsewhere in the country never appear.

**Fix:** new convert rows, one per destination region, that move a cited share of the region's national-majority
leaf to the identities of the people born in (or registered in) other regions.

| File | Rows | Countries |
|---|---|---|
| `taxonomy/overlays/convert_rest_diaspora.csv` | 176 | ESP 19 (admin1), FRA 90 (admin2) + 1 (admin1), ITA 20 (admin2), JPN 46 (admin1) |
| `taxonomy/overlays/convert_asia_han_migrants.csv` | 31 | CHN, one admin1 row per province |

Validation: all 207 rows use leaf ids from groups.yaml for both `from_group` and `to_mix`, and every place name
matches a cached geoBoundaries shapeName exactly, after the same `strip()` the loader applies. Shares are all in
(0, 1]. No place appears twice. No code, groups.yaml or existing overlay was edited, and no build was run.

## Method

- **One row per destination region, not one per identity.** convert applies its rows one after another, and each
  share applies to what is left of `from_group`. A single row with a `to_mix` weighted by the people of each
  identity is therefore exact, whereas several rows in the same place would compound.
- **Share.** For each destination:
  - identifiers = Σ over home regions of (people born there and living in the destination) × (identity rate)
  - those census counts are scaled by (map population of the destination) / (census population of the
    destination), so the share fits the map's 2026 base
  - `share_of_from` = identifiers / (map count of the majority leaf in the destination)

  The denominator is the majority leaf (seu.spanish, nwe.french_people, seu.italian_people, eas.japanese), not
  total population. That way the converted headcount equals the cited headcount. Dividing by total population
  would undercount in immigrant-heavy regions such as Madrid and Paris.
- **Identity rate.** For each identity I used the share its home row already uses (the owner's "only + more X"
  rule, or the closest measure):

  | Identity | Rate |
  |---|---|
  | Catalan | 0.434 |
  | Basque (Basque Country-born) | 0.43 |
  | Basque (Navarre-born) | 0.22 |
  | Galician | 0.265 |
  | Andalusian | 0.267 |
  | Canarian | 0.524 |
  | Valencian | 0.072 |
  | Breton ("d'abord breton") | 0.34 |
  | Alsatian | 0.31 |
  | Corsican | 0.54 |
  | Sardinian | 0.398 |
  | Friulian (exclusive Friulian) | 0.20 |
  | Ryukyuan | 0.85 (same as the Okinawa row) |

  No survey measures identity among people who left. The home rates are all-resident rates, which include
  in-migrants who mostly answer "Spanish/French". People born in the region score higher: the Sociómetro gives
  53% "only/more Basque" among people born in the Basque Country or Navarre against 43% overall. Using the
  all-resident rate is therefore already a discount for emigrants. I found no source saying emigrants identify
  less than that.
- **First generation only.** No source covers the descendants of emigrants. The one exception is the Tokyo Ainu
  figure, which counts people who identify as Ainu.
- **Overlap with home rows.**
  - Basque Country-born residents of Navarre are not added, and Navarre-born residents of the Basque Country are
    not added as Basque. Both regions' own Basque rows already measure Basque identity among all their residents.
  - Rows in another identity's home region apply to the majority leaf left after that region's own conversion.
    For example, Andalusians in Catalonia come out of the 56.6% of seu.spanish still Spanish there. All the
    diaspora files sort after the home files, so this order holds.

## Matrices and sources

### Spain

INE, Censo anual de población, 1 January 2026, table 67219 "Población por sexo, edad (grandes grupos) y lugar de
nacimiento". It gives residence (CCAA and province) × birth province. I aggregated birth provinces to CCAA.

- url: https://www.ine.es/jaxiT3/Tabla.htm?t=67219
- API: servicios.ine.es/wstempus/js/ES/DATOS_TABLA/67219

People born in each home region and living elsewhere:

| Born in | Living elsewhere | Largest destinations |
|---|---|---|
| Catalonia | 0.46M | Valencia 64k, Madrid 58k |
| Basque Country | 0.33M | Madrid 54k, Castilla y León 45k |
| Galicia | 0.30M | Madrid 73k, Catalonia 57k |
| Andalusia | 1.25M | Catalonia 454k, Madrid 241k, Valencia 168k |
| Canaries | 0.08M | |
| Valencia | 0.21M | |

### France

INSEE publishes no department-of-birth × department-of-residence table in open data. I used three INSEE regional
studies:

- **Bretons.** INSEE Flash Bretagne n°61 (2020), RP2016, figure 2: people born in Bretagne by department of
  residence, for every department (https://www.insee.fr/fr/statistiques/4469646, data br_inf_61.xlsx).
  - 688,600 live outside the region.
  - The largest groups are Loire-Atlantique 100,562, Paris 48,875, Hauts-de-Seine 31,814 and Yvelines 30,258.
- **Alsatians.** INSEE, Chiffres pour l'Alsace n°27 (2012), RP2008
  (https://www.insee.fr/fr/statistiques/1290473): about 1.6M people born in Alsace live in France, 83% of them in
  Alsace. Of those who left, 18% are in Lorraine and 17% in Île-de-France.
  - So about 272,000 live elsewhere.
  - The other 65% are split by region in proportion to Alsace-born graduates by region of residence: INSEE Alsace
    (2015), RP2012, figure 1 (https://www.insee.fr/fr/statistiques/1288154).
  - Old regions are mapped to their departments.
- **Corsicans.** INSEE Flash Corse n°105 (Nov 2026), RP2023 encadré
  (https://www.insee.fr/fr/statistiques/9111757): 52,100 people born in Corsica live in other regions, PACA
  18,400 and Île-de-France 9,600.
  - The other 24,100 have no published breakdown. I spread them over the other mainland regions in proportion to
    the map's French population (low confidence).
- **Spreading region counts over departments.** Alsatian and Corsican counts are known only by region, so they are
  spread over each region's departments in proportion to the map's nwe.french_people. Breton counts are by
  department.

### Italy

ISTAT, 2011 census, "Resident population: place of birth and previous place of usual residence"
(DICA_POP_RS_DMP1 bulk file: NUTS-2 residence × region of birth;
https://esploradati.istat.it/databrowser/DWL/censtatv5db/Popolazione/DICA_POP_RS_DMP1-data.zip).

- No newer matrix exists. The permanent census (2021 onward) and the Dati_RCS_nascita file already in data/raw/ita
  give country of birth only.
- People born in Sardinia and living outside it: about 250,000. The largest groups are in Lombardy (57,689),
  Piedmont (42,383) and Lazio (41,317).
- People born in Friuli-Venezia Giulia and living outside it: 127,000. They are discounted by 0.809, the
  non-Trieste share of FVG residents, because Trieste is outside the Friulian row.

### Japan

- **No census birthplace table.** The census (2020, 2025) has no birthplace item, so the requested "Census 2020
  birthplace by prefecture" table does not exist.
- **Total.** The total comes from the IPSS 9th National Survey on Migration (2023):
  - Source: 人口問題研究 80-4, 2024, pp. 523–534; https://ipss.repo.nii.ac.jp/record/2000454/files/24800409.pdf.
  - Table 5: 83.0% of Okinawa residents were born in Okinawa.
  - Figure 2: of people born in Okinawa, 38.1% never left, 34.4% left and came back, and 15.4% still live in
    another prefecture.
  - Calculation: 1,466,548 (2025 census) × 0.830 × 15.4 / (38.1 + 34.4) = **258,557 Okinawa-born living
    elsewhere in Japan**.
- **Split by prefecture.** This is a proxy: the 2024 Japanese movers out of Okinawa by destination prefecture
  (Statistics Bureau, Report on Internal Migration 2024, table 2, 26,932 movers; e-Stat lid 000001450868).
  - Shares: Tokyo 18.5%, Fukuoka 10.8%, Kanagawa 9.3%, Osaka 7.6%, Aichi, Chiba, Saitama.
  - A flow proxy overweights student and young-worker destinations (Fukuoka) and underweights the old Okinawan
    communities of Osaka (Taishō-ku) and Kanagawa (Tsurumi).
- **Ainu.** Tokyo only: about 2,700 people, from the Tokyo Metropolitan Government survey 東京在住ウタリ実態調査
  (1989), as cited in the Hokkaido Ainu guide. Added to the Tokyo row.

### China

NBS, 中国人口普查年鉴-2020:

- table 7-3 全国按现住地、性别分的户口登记地在外省的人口: the full 31 × 31 matrix of current residence × province of
  hukou registration, 124.8M people; https://www.stats.gov.cn/sj/pcsj/rkpc/7rp/zk/html/A0703.xls
- table 1-4 (Han by province, already in data/raw/chn/A0104.xls), used for each origin province's Han share.

Computation for each destination province:

1. Han migrants = Σ over origin provinces of (migrants × the origin's Han share).
2. Each origin's Han get that province's sub-group mix as it stands on the current map. That mix comes from
   convert_asia_han.csv and the Language Atlas.
   - Examples: Hunan is 56% Xiang, 25% SW Mandarin and 15% Gan; Sichuan is all SW Mandarin; Henan is 84% Central
     Plains and 14% Jin; Guangdong is 58% Cantonese, 24% Hakka and 18% Teochew.
3. Scale to the map's population.
4. Divide by the `eas.han.unspecified` left in the province after convert_asia_han.csv. That count comes from the
   current CHN dots, which were built with those rows. This file sorts after convert_asia_han.csv, so the share
   applies to exactly that remainder.

The share is province-wide. It therefore lands where convert_asia_han left the most "not reported" Han: Shenzhen
75%, Dongguan 70%, Guangzhou 50%, Shanghai 55%, Beijing city 45%, against 10% in rural counties.

Main destinations (share of the remaining unspecified Han → largest sub-groups added):

| Province | Migrants (2020) | Share | Largest added (M) |
|---|---|---|---|
| Guangdong | 29.6M | 0.560 | SW Mandarin 8.6, Central Plains 3.0, Xiang 2.5, Gan 2.4, Cantonese (from Guangxi) 2.1 |
| Zhejiang | 16.2M | 0.843 | SW Mandarin 4.6, Central Plains 3.8, Jianghuai 1.8, Gan 1.4 |
| Shanghai | 10.5M | 0.800 | Central Plains 2.8, Jianghuai 1.9, SW Mandarin 1.2, Wu 1.1 |
| Jiangsu | 10.3M | 0.573 | Central Plains 3.6, SW Mandarin 1.5, Jianghuai 1.4 |
| Beijing | 8.4M | 0.95 (capped from 1.08) | Jilu 2.3, Central Plains 1.8, NE Mandarin 1.0, Jin 1.0 |
| Fujian | 4.9M | 0.359 | SW Mandarin 1.8, Central Plains 0.7, Gan 0.5 |
| Tianjin | 3.5M | 0.844 | Jilu 0.9, Central Plains 0.8, NE Mandarin 0.4 |

- **Caps.** Beijing (1.08), Xinjiang (1.15) and Ningxia (1.35) would need more than the remaining unspecified Han,
  so I capped them at 0.95. Their home rows (0.55–0.9) already turned many same-dialect migrants into the local
  sub-group.
- **Total moved:** about 108M of the 218M unspecified Han.
- **Definition limits.** The counts follow hukou registration. People who have moved their registration (many
  long-term residents of Shenzhen, Beijing and Shanghai) are not counted, so the figures are conservative.

## Per-identity totals (people; home = the current map; elsewhere = these rows)

| Identity | Home (map now) | Elsewhere (added) | Total | Main destinations |
|---|---|---|---|---|
| Catalan (ESP) | 2,377,843 | 189,925 | 2,567,768 | Andalusia 49k, Valencia 26k, Madrid 24k, Aragón 17k, Balearics 16k |
| Basque (ESP) | 930,763 | 124,608 | 1,055,371 | Madrid 25k, Castilla y León 19k, Andalusia 12k, Cantabria 11k, Catalonia 11k |
| Galician | 644,798 | 77,665 | 722,463 | Madrid 19k, Catalonia 15k, Asturias, Canaries |
| Andalusian | 1,848,119 | 315,528 | 2,163,647 | Catalonia 117k, Madrid 62k, Valencia 41k, Balearics 21k |
| Canarian | 915,225 | 37,123 | 952,348 | Madrid 8k, Andalusia 8k |
| Valencian | 264,554 | 18,938 | 283,492 | Catalonia 4k, Madrid 4k |
| Breton | 1,083,414 | 230,495 | 1,313,909 | Loire-Atlantique 34k, Paris 17k, Hauts-de-Seine 11k, Yvelines 10k |
| Alsatian | 468,226 | 84,322 | 552,548 | Lorraine 15k, Île-de-France 14k, Rhône-Alpes 11k, PACA 8k |
| Corsican (FRA) | 143,421 | 28,130 | 171,551 | PACA 10k, Île-de-France 5k |
| Sardinian | 601,124 | 100,094 | 701,218 | Lombardy 24k, Piedmont 17k, Lazio 17k, Tuscany 10k, Liguria 7k |
| Friulian | 137,133 | 23,222 | 160,355 | Veneto 9k, Lombardy 5k, Piedmont 2k |
| Ryukyuan | 1,264,852 | 219,775 | 1,484,626 | Tokyo 41k, Fukuoka 24k, Kanagawa 20k, Osaka 17k |
| Ainu | 6,831 | 2,700 | 9,531 | Tokyo |
| Han sub-groups (CHN) | 1.06bn assigned | ≈108M | | SW Mandarin +27M, Central Plains +25M, Jianghuai +8.6M, NE Mandarin +7.3M, Jilu +7.0M, Gan +6.2M, Jin +5.6M, Wu +4.4M, Xiang +4.0M, Cantonese +3.4M, Hakka +2.4M |

The "added" figures are the `to_mix` weights. For the three capped Chinese rows, the people actually moved are about
1.7M fewer than the weights.

## Rows I could not source or chose not to write

- **Japan:** no census birthplace table (see Japan above).
  - The prefecture split is a 2024 flow proxy, so all Japan rows are low confidence.
  - **Amami-born** people living outside Amami (Kagoshima city, Osaka, Kanagawa) have no data: Kagoshima-born
    figures cannot be split, so I wrote no rows.
  - **Ainu outside Tokyo** (Kanagawa, Saitama, Chiba) have no official count, so I wrote no rows.
- **France:** INSEE has no open data cross-tabulating department of birth with department of residence.
  - The Alsatian split uses 2008 totals and 2012 graduate destinations, so it is low confidence.
  - The 24,100 Corsica-born outside PACA and Île-de-France have no breakdown.
  - French Basques (Pyrénées-Atlantiques-born) and North Catalans (Pyrénées-Orientales-born) elsewhere in France
    have no figure, so I wrote no rows.
- **Italy:** the newest region-of-birth matrix is from 2011.
  - Friulians in Trieste and Gorizia's Isontino outside the Friulian circle are within FVG, and no
    province-of-birth matrix was used, so I wrote no rows for them.
- **Spain:**
  - **Balearic/Valencian Catalan speakers:** no Catalan conversion exists in their home regions, so there is
    nothing to export.
  - **Spaniards abroad** are out of scope.
- **China:**
  - **No city-level matrix.** Guangdong publishes no city-level table of inter-provincial migrants by origin, so
    the placement within each province follows convert_asia_han's residuals rather than city migrant counts.
  - **Tibet, Qinghai and Ningxia** rows are small and low confidence.
  - **Hong Kong, Macao and Taiwan** are not covered (other countries).
- **Other identities checked:**
  - **Pakistan.** The Gilgit-Baltistan groups (Shina, Burusho, Balti, Wakhi, Khowar) have large communities in
    Karachi, Rawalpindi and Islamabad. The Pakistan census has no published birthplace-by-district table, so I
    wrote no rows.
  - **PNG.** Enga and Huli live in large numbers in Port Moresby and Lae. The 2011 PNG census has province of
    birth, but I did not find a published table, so I wrote no rows.
  - **Syria.** The Syrian Christian and Ismaili leaves already have Damascus rows (convert_rest2.csv).
  - **Qemant** have no significant diaspora within Ethiopia that has data.
  - **Hong Kong and Macao Cantonese** rows are whole-territory rows, so nothing is missing.

## Notes for the lead

- **Indre-et-Loire cannot be matched by name.** The geoBoundaries FRA ADM2 name is `"Indre-et-Loire\xa0"`, with a
  trailing no-break space. `_place_labels` strips names, so no admin2 row can ever match Indre-et-Loire. I used one
  admin1 row for Centre-Val de Loire instead. The same trap applies to any future FRA admin2 row.
- **Andalusian rows depend on a policy flag.** The Andalusian home row is flagged as a policy question in
  convert_rest2.csv. If it is dropped, drop the `seu.andalusian` weights here too, or the rows will still create
  Andalusian dots outside Andalusia.
- **Expected map change.** About 1.45M people (≈ 14,500 dots) change label in Spain, France, Italy and Japan. About
  108M people (≈ 1.08M dots) change label in China.
