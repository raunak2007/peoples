# Final fixes: Asia and Oceania (convert_asia.csv, relocate_asia.csv)

Files written: `taxonomy/overlays/convert_asia.csv` (62 rows) and `taxonomy/overlays/relocate_asia.csv`
(132 rows). `pipeline/overlay.py` `_rows()` already reads `convert_*.csv` and `relocate_*.csv`. No code or
other files changed and nothing was rebuilt.

How the rows were checked: every group id is a leaf in `taxonomy/groups.yaml`, and every admin1 name is an
exact gbOpen ADM1 `shapeName`. Each circle was measured against the current dots
(`data/dots/<ISO3>.parquet`, 1 dot = 100 people): map population, the group's current count and the donors
present. **Modelled (Tier 4) countries use points only.** Their units are GREG "classes" that can span the
whole country, so `label_regions()` would send an admin1 row to one arbitrary province. A point row
refines the actual cells. Admin1 is used only where units are real areas: China (31 provinces), Japan
(municipalities) and Azad Kashmir.

In relocate, a place cannot take more than 0.95 × its donors. Any shortfall is lost from the group's
national total. So I ran the overlay's arithmetic (need = Σwants − already inside; each place gets need ×
its share) and capped the shares where the map population of a place is too small. Those rows say so in
`note` ("share capped from x to y"). After the caps, no place takes more than 85% of its donors.

## 1. China: Han sub-groups (convert, from `eas.han.unspecified`)

Han leaves that exist: Cantonese, Hokkien, Teochew, Hakka, Hainanese, Foochow (Mindong), Henghua (Puxian),
Hokchia, Kwongsai, Shanghainese (alt name Wu), Waishengren, other.

**No leaf, left in `eas.han.unspecified`:** Mandarin (79.9 crore speakers), Jin, Wu outside Shanghai (Zhejiang, southern
Jiangsu; labelling Hangzhou or Wenzhou "Shanghainese" would be wrong), Gan, Xiang, Hui, Pinghua, Min Bei, Leizhou Min and Hailufeng (Haklau).
This is a taxonomy decision for the owner. Leaves for Wu, Gan, Xiang, Jin and Mandarin would be needed.

Sources:
- Language Atlas of China, 2nd ed. (2012), map A2 text in Xiong & Zhang, *Fangyan* 2008(2) (PDF from CASS).
  National totals in units of 10,000 speakers (wan): Mandarin 79,858; Jin 6,305; Wu 7,379; Min 7,500; Hakka 4,220; Yue 5,882; Xiang 3,637;
  Gan 4,800. It also lists the county units of each subgroup.
- Guangdong Provincial Gazetteer, Dialects volume (1986–2005): of 75.9M Han (2000 household register), Yue
  about 34.0M, Hakka 22.9M, Min 19.0M.
- 2020 census: Guangdong has 29.62M residents from other provinces. City shares are discounted for migrants.

The Atlas gives no speaker counts by province or county. Each row therefore covers a dialect-homogeneous
core area, as classified by the Atlas, with a conservative share: about 0.75–0.85 where locals dominate
(Chaoshan, Meizhou, Putian, Maoming), 0.4–0.65 in migrant-heavy cities (Guangzhou-Foshan 0.40, Xiamen
0.45, Quanzhou 0.60, Fuzhou 0.65). Shenzhen and Dongguan are left as they are (migrant majority).

Expected conversions, from the current dots:

| Leaf | People |
|---|---|
| Cantonese | about 23.4M (Guangdong, Guangxi) |
| Hakka | 12.2M (Meizhou, Heyuan, Huizhou, Shaoguan, western Fujian, southern Jiangxi) |
| Teochew | 8.1M |
| Hokkien | 7.2M |
| Foochow | 4.0M |
| Hainanese | 4.5M (Hainan admin1, 0.55) |
| Henghua | 1.9M |
| Hokchia | 0.7M |
| Shanghainese | 9.2M (Shanghai admin1, 0.40) |

These are deliberately below the Gazetteer totals: for example, Yue in Guangdong is about 34M, against
about 17M here. Hong Kong: Cantonese 0.90 of Han (2021 census: Cantonese is the usual language of 88.2%).
Macao: 0.85 (Intercensos 2016: 80.1%).

## 2. Japan (convert)

- **Okinawa Prefecture** (admin1): `eas.japanese` → `eas.ryukyuan` 0.85, medium confidence. No source
  counts identity or birthplace. The 0.15 left as Japanese stands for mainland-born residents (2000 census:
  4.3% of residents aged 5+ had moved in from other prefectures within five years). **Note:**
  `data/dots/JPN.parquet` and `data/stats/JPN.json` (built 2026-12-02 01:57) already show about 78%
  Ryukyuan in Okinawa (`overlay_convert` 1,131,658). That looks like a trial row that has since been
  removed. Make sure only one Okinawa row is active, or the two will stack.
- **Amami Islands** (Kagoshima; 3 points, 0.75, low confidence). Amami and Kunigami are Northern Ryukyuan
  (UNESCO Atlas; Agency for Cultural Affairs, 2009). Amami people often do not identify as Okinawan. Drop
  these rows if the owner wants Ryukyuan to mean Okinawa only.
- **Ainu** (low confidence; audit 5 notes, item 7). The 2023 Hokkaido Ainu Living Conditions Survey gives
  11,450. The split between Hidaka (0.07 of Japanese, about 4.2k) and Iburi (Shiraoi, Tomakomai; about
  2.4k) is my approximation: I could not open the breakdown by subprefecture.

## 3. Pakistan: Azad Kashmir, Gilgit-Baltistan, Chitral, Quetta (convert)

AJK and GB are one "rest" unit (5.28M) that takes Pakistan's national mix. The rows run in file order:

1. **Gilgit-Baltistan: 19 valley points, `*` share 1.0.** These split the GB cells off the rest unit.
   - Source: GB MICS 2016-17 (UNICEF/GB P&D), Table HH.9, usual household language of members aged 10+:
     Shina 50.9%, Balti 31.6%, Burushaski 12.9%, other 4.7%. Divisions: Baltistan 11,468, Diamer 8,037,
     Gilgit 13,856. The audit note's "Table WS.1" is the water table, not language.
   - Mixes per valley follow the language areas in Backstrom & Radloff (1992) and Decker (1992). The sums
     match MICS: Baltistan Balti 0.92; Diamer and Astore Shina; Gilgit division Shina, Burushaski
     (Hunza-Nagar, Yasin), Wakhi (`iac.pamiri`: Gojal, Ishkoman) and Khowar (Ghizer).
   - The points cover about 0.93M of the 1.11M map population of GB. No point reaches Khyber
     Pakhtunkhwa (checked against the ADM1 polygons).
   - **About 0.18M in scattered GB cells stay in the rest unit and get the AJK mix.**
2. **Chitral:** `sas.unspecified` (census "Others") → `sas.khowar`. Upper Chitral 0.97 (Others are 99.8%
   of residents), Lower Chitral 0.85 (Others 88%). Source: Census 2023 Table 11. This is the
   district-scoped fix from audit 5.
3. **Quetta:** `*` 0.07 → `tms.hazara`, about 0.15M people across the city. Source: Census 2023, where
   Quetta's "Others" are about 186k, used as a conservative count; Human Rights Watch (2018) puts about
   half a million Hazara in Balochistan, in Quetta's two Hazara neighbourhoods. Low confidence. Placing
   them in Hazara Town and Mari Abad would need neighbourhood population counts.
4. **Azad Kashmir** (admin1, `*` share 1.0). Source: AJ&K Statistical Year Book 2021, Table 15.33,
   language percentages by district (from the Kashmir Liberation Cell), weighted by 2017 census district
   populations (Table 15.12). Result: Pahari-Pothwari 68.8, Gojri 18.6, Kashmiri 4.6, Punjabi 3.6, Dogri
   3.1, Shina 0.2. This reproduces the auditor's 2.77M / 0.75M / 0.13M. The district detail cannot be
   kept: AJK is one unit, and points would spill into Punjab and Khyber Pakhtunkhwa.

## 4. Placement in modelled countries (relocate unless noted)

### Indonesia

The current dots show the Tier-4 failure is general, not limited to the groups in the notes. All but 10 of
the groups over 20k have less than 40% of their members in any one province: Papua and West Papua are
6% Papuan, Jakarta is 71% Javanese and 4% Betawi, and Dani are 3% in Papua.

**Fixed here:**

| Group | Places and shares | Source |
|---|---|---|
| Betawi | Jakarta 0.397, Bekasi 0.20, Depok/Bogor 0.19, Tangerang 0.15 | BPS 2010 via ANTARA: 2,700,722 in DKI and 2,664,143 in West Java, of 6,807,968 |
| Bantenese | Western Banten 0.85 | 92.8% in Banten (2010) |
| Cirebonese | Cirebon 0.45, Indramayu 0.30 | 2010 census total 1,877,514 |
| Sundanese | Into West Java circles (Bandung, Bogor-Sukabumi, Priangan Timur, Karawang-Subang, Cianjur), capped to 0.56 overall, donors Javanese, Malay, Betawi and others | — |
| 19 Papuan leaves | Each to its home regency, with the remainder in Papua-wide circles | — |
| Ternate, Tidore, Tobelo, Galela, Alor | Home islands | — |

Papuan and Maluku home areas come from Badan Bahasa's Peta Bahasa. The shares are often limited by the
map population: the WorldPop highlands are thin (Yali 0.35 in the home valleys, Asmat 0.35).

**Not fixed (needs a BPS 2010 province-by-ethnicity regional adapter):** Javanese surplus, Malay (8% of
Jakarta), Minangkabau, Bugis, Batak sub-groups, Banjar, Palembang and about 60 smaller Sumatran,
Sulawesi, Kalimantan and Nusa Tenggara groups, which have home provinces but no figures I could cite. BPS
(sensus.bps.go.id, bps.go.id) is behind a Cloudflare check, and the ISEAS chapters with Tables 4.x/5.x are
not free. Only the front matter and the appendices could be opened.

### Philippines

The dots show Hiligaynon, Cebuano, Waray and Boholano each at only 12–13% in their home regions; for all
four, the top region is Calabarzon.

Rows use PSA 2020 CPH region shares, taken from the PSA release as quoted in search results (psa.gov.ph
returns 403). Group shares:

| Group | Regions | Group share placed |
|---|---|---|
| Ilocano | I 58.3%, II 61.8% | 0.56 |
| Bikol | V 78.8% | 0.62 |
| Hiligaynon | VI 67.6%, XII 32.0% | 0.69 |
| Cebuano | VII 61.4% | 0.56 |
| Waray | VIII 64.2% | 0.53 |
| Tausug | BARMM 23.3%, placed in Sulu | 0.44 |
| Maguindanao | BARMM 26.4% | 0.55 |
| Maranao | BARMM 22.7% | 0.55 |

Shares are split across provinces by population. The low-confidence rows put Boholano, Masbateño,
Capiznon, Karay-a, Surigaonon and Zamboangueño in their home provinces (provincial PSA tables were not
reachable).

**Not done:** "Bisaya/Binisaya" (16.8M; no regional figure); Filipino origins abroad (Guam and others).

### Myanmar

Rakhine (only 3–6% of Rakhine State circles on the map) are placed in three Rakhine State circles, 0.61
of the national total. Donors are Bamar and the other misplaced groups, not Rohingya. Source: 2014
Census Rakhine State report (2.10M enumerated, about 1.09M not enumerated); ethnicity was never published.

**Not done:** Kayah, Chin and Pa-O are also dispersed. gbOpen MMR ADM1 has no Chin or Kayah polygons;
points would work, but I had no cited shares.

### Thailand

The dots show the North as 65% Isan and 9% Northern Thai, the Deep South as 27% Malay and 20% Northern
Thai, and the South as 45% Central Thai and 10% Southern Thai. Rows:

| Group | Destination | Group share placed | Donors |
|---|---|---|---|
| Northern Thai | Upper-North circles | 0.46 | Isan, Thai, Southern Thai, Han, Bamar |
| Isan | North-east circles | 0.46 in place, up from about 0.40 | — |
| Southern Thai | Upper South | 0.59 | — |
| Malay | Pattani, Yala, Narathiwat and southern Songkhla | 0.74 | Thai groups |

The shares are capped by each region's map population. Sources: Smalley (1994) and Premsrirat et al.
(2004) for the home regions; NSO 2010 census religion by province for the Deep South.

### Afghanistan

Hazara: 0.13 of the national total (about 0.6M) is moved into Dasht-e Barchi (west Kabul), taking from
Pashtun and Tajik. Source: AAN 2022, which gives 1.6M for the area (government security plan citing
UN-Habitat). Low confidence.

**Not done:** Kabul's Tajik/Pashtun balance (the map shows 63% Pashtun). I found no citable province or
city ethnic table: the Asia Foundation reports publish no province composition, and the microdata could
not be used here. Panjshir's Pashai (23%) is also not done.

### Bangladesh

All minorities on the map are spread nationally (about 30% in Chittagong division, its population share).

- **Chittagong Hill Tracts groups:** Chakma, Marma, Tripura, Mru, Tanchangya and Bawm are placed in tight
  Rangamati, Khagrachhari and Bandarban circles (kept out of the Chittagong plains), donors Bengali.
  Source: BBS 2022 counts; Chattogram Division ethnic population 990,860.
- **Plains groups** (low confidence; home districts from Minority Rights Group, as no district table was
  opened):
  - Santal and Oraon in Dinajpur and Rajshahi
  - Garo, Hajong and Koch in the Mymensingh and Sherpur hills and Madhupur
  - Khasi, Meitei and Bishnupriya in Sylhet and Moulvibazar
- **Rohingya were left alone** as the brief asks. Note that 1.21M are on the map but only about 0.56M are
  in camp units: 41% are spread outside Chittagong division, and 5–6% of CHT cells are Rohingya. This is a
  `camps.csv` count question, not a placement row.

### Cambodia (low confidence)

The dots show Ratanakiri 52% Khmer and 12% Cham, with Tampuan and Kreung mostly outside it. Rows:

- Tampuan, Kreung, Jarai and Brao to Ratanakiri and Stung Treng
- Bunong (`msea.mnong`) to Mondulkiri
- Viet to Phnom Penh, Kandal and the Tonle Sap floating villages (0.75 in total)

The NIS 2019 "Ethnic Minorities" report is cited but could not be opened: the server returned 503, so
the shares are judgement.

**Not done:** Cham dispersal (36.7k in Kratie, 29.6k in Ratanakiri).

### Papua New Guinea (convert)

`pma.papua_new_guinean` → `pma.enga` 0.85 in Enga Province (Wabag and Kandep points), and → `pma.huli`
0.85 in the Tari basin. Both leaves existed with nobody assigned. Source: 2011 census provincial totals
(Enga 432,045).

## 5. Not done, and why

- **Malaysia, Thailand and UAE Han sub-groups; South Korea migrant origins; Vietnamese and Chinese
  migrants' ethnicity in Japan, Korea and Taiwan:** no cited source (as in audit 5).
- **Malaysia items:** the notes ask for adapter changes (Sabah and Sarawak district tables, the Orang Asli
  cap), not overlay rows.
- **Taiwan Hakka by township:** an adapter task.
- **Sri Lanka Vedda:** no divisional count found.
- **Sri Lankan Tamil refugees in India (about 93k):** this is a group-to-group swap by camp district, not
  a placement row, and I did not attempt it.
- **Some sources were blocked or unavailable:** BPS (Cloudflare), PSA (403), NIS Cambodia (503) and the
  ISEAS paywall. The rows that depend on them are marked low or medium confidence, and their notes say
  which figure is judgement.
- **Expect remaining dispersal in Indonesia, the Philippines, Myanmar, Bangladesh and Cambodia** for every
  group not listed above, until region-level targets exist (audit 5 notes, section 2.1).
