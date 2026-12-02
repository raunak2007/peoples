# Final fixes: Russians abroad after 2022

Owner: "Not enough Russians in Dubai, Thailand, Indonesia, China, etc."

No code was edited and nothing was built. Files written:

- `taxonomy/overlays/minorities_russians.csv`: new, 61 rows of `eeu.russian` placements in 13 hosts.
- `taxonomy/overlays/displacement/refugees_by_country_2026_russians.csv`: header only, on purpose. The reason is in section 3.
- This report.

Map values are `people["eeu.russian"]` in `data/stats/<ISO3>.json`, read on 2 Dec 2026. `docs/compositions.csv` is a little behind the stats in some places, for example TUR 120,125 against 111,410 in the stats.

## 1. Method

- **Cited stock.** For each host I took the best figure for **Russian citizens** I could find. Official counts come first (residence permits, interior ministry). Next come Russian embassy or ambassador estimates, then research estimates. Media figures were used only where they cite officials.
- **Ethnic Russians.** The cited `eeu.russian` total is 0.82 × the citizen stock. 0.8217 is the `eeu.russian` share of `data/stats/RUS.json`, the share `origin_mix("RUS")` gives. Where the map already holds a separate pre-2022 or census population (ARM, ARG, MEX), that population is added on top. The note in each row shows the arithmetic.
- **Not added.** The other 18% of Russia's mix (Tatars, Bashkirs, Jews, Chechens and other Caucasus peoples) is left out. Section 3 explains why.
- **Placement.** Each row's `people` is that place's share of the cited total. `overlay.minorities` reads `Cited total N; map before M` and adds N minus the map's current value, scaled over the rows and taken from everyone else in the place, because `donors` is empty.
- **Place types.** All places are points or cities with a radius. This avoids ADM1 name problems; several hosts are modelled (tier 4) countries, where point rows get their own units.

## 2. Hosts changed (minorities_russians.csv)

| Host | Map now | Cited citizens | Cited `eeu.russian` | Adds about | Source (date) | Conf. | Places (share) |
|---|---|---|---|---|---|---|---|
| ARE | 130 | 100,000 | 82,200 | 82,100 | No official data. GLMM (Karolak, May 2023): 69,000 Russians at end-2021, and Russian speakers "doubled as of 2023". UI Brief 3/2024: estimates 100k–500k; low end used | low | Dubai Marina/JLT/JVC/Palm .45, Downtown/Business Bay/Al Barsha .40, Abu Dhabi .08, Sharjah .04, Ras Al Khaimah .03 |
| THA | 0 | 40,000 | 32,900 | 32,900 | Ambassador Tomikhin, AiF 7 Feb 2026: "up to 40,000" long-term, in Phuket, Samui, Bangkok, Pattaya and Chiang Mai. NYT via The Star, 27 Jun 2026: about 30,000 on Phuket (consulate: 15,000 without long-term visas) | low | Phuket .55, Pattaya/Jomtien .20, Bangkok .10, Koh Samui .08, Koh Phangan .04, Chiang Mai .03 |
| IDN (Bali) | 0 | 35,000 | 28,800 | 28,800 | Ambassador Tolchenov, RIA 14 Feb 2026: about 35,000 on Bali "at any one time". Kemenkumham Bali, Mar 2023: 14,617 Ngurah Rai, 7,682 Denpasar, 444 Singaraja | low | Canggu–Seminyak .44, Bukit (Uluwatu/Jimbaran/Nusa Dua) .20, Ubud .18, Denpasar–Sanur .16, Lovina .02. The split follows the 2023 shares by immigration office (64/34/2) |
| VNM | 0 | 4,000 | 3,300 | 3,300 | No official count. Expat guide (2026): 4,000–10,000 Russian speakers; low end used | low (weak source) | Nha Trang .70, Vung Tau .10, Da Nang .10, HCMC .05, Phu Quoc .05 |
| LKA | 0 | 2,000 | 1,600 | 1,600 | Ambassador Dzhagaryan, RTVI 25 Dec 2025: no count; "several thousand" came to vote; Unawatuna is "little Russia" | low | Unawatuna/Galle .35, Weligama/Mirissa .25, Colombo .20, Hikkaduwa .15, Arugam Bay .05 |
| CHN | 26,956 | 40,000–50,000 "Russians" | 40,000 | 13,000 | FNISC RAN via Nezavisimaya Gazeta / Moscow Times, 31 Jan 2025: Beijing about 10k, Shanghai 5–6k, Harbin, Guangzhou and Urumqi 2–3k each. 2020 census: 7,590 RF nationals plus 16,136 俄罗斯族 | low | Beijing 10,000, Shanghai 5,500, Harbin, Guangzhou and Urumqi 2,500 each (rows sum 23,000; the build scales them to the 13,000 needed) |
| HKG | 0 | 2,000 | 1,600 | 1,600 | Same FNISC source (2–3k); low end used | low | Hong Kong |
| CYP | 14,049 | 40,735 | 33,500 | 19,500 | Deputy Ministry of Migration, 30 Sep 2025 (CNA/Politis, 11 Nov 2025): 40,735 of 175,677 third-country nationals | medium (split low) | Limassol .65, Paphos .15, Larnaca .10, Nicosia .10 |
| ARM | 14,230 | 47,700 (2023) | 50,000 | 35,800 | IOM Armenia, Jul 2023: 53–58k RF/UA/BY citizens, more than 90% Russian. Census 2022: 14,074 ethnic Russians. 14,074 + 0.82×47,700 = 53,200, rounded down to 50,000 for departures since 2023 and for ethnic Armenians among the RF citizens | low | Split by the IOM survey's place of residence: Yerevan .764, Gyumri .115, Vanadzor .080, Hrazdan (Kotayk) .029, Dilijan .012 |
| SRB | 12,194 | 48,000 | 39,400 | 27,200 | Serbian MUP via RFE/RL FOI: just over 48,000 with temporary residence, Jan 2025 | medium (split low) | Belgrade .72, Novi Sad .20, Niš .03, Subotica .03, Kragujevac .02 |
| MNE | 13,709 | 20,000 | 16,400 | 2,700 | MUP via RFE/RL, Aug 2026: about 18,000 temporary plus more than 2,000 permanent residents (Oct 2025 answer to MPs: 20,793) | medium | Split by MONSTAT census 2023 Russians per municipality: Budva .30, Bar .22, Podgorica .21, Herceg Novi .16, Tivat+Kotor .11 |
| ARG | 3,254 | 5,856 (floor) | 8,100 | 4,800 | DNM: residence applications 2,106 (2022) and 8,488 (2023); 3,750 residence visas in 2023. Floor = 2022 applications + 2023 grants | low | Buenos Aires CABA+GBA .85, Córdoba .06, Bariloche .05, Mendoza .04 |
| MEX | 500 | 3,231 (floor) | 3,200 | 2,700 | Residence granted to 3,231 Russians in 2023 (official figures via Reuters/Vanguardia, Mar 2024). 2022, 2024 and 2025 not found | low | Mexico City .45, Cancún .20, Playa del Carmen .15, Tulum .10, Puerto Vallarta .05, Mérida .05 |

**Total added: about 256,000 `eeu.russian`, or 2,560 dots.** Most of it is in Dubai (82k), Armenia (36k), Thailand (33k), Bali (29k), Serbia (27k) and Cyprus (19k).

Notes:
- **Bali.** The ambassador's 35,000 is people present, including winter long-stayers. The 2023 official count (22,743, all permit types including VoA) is the conservative alternative. To use it, change the IDN `Cited total` to 18,600.
- **China.** The source equates the census's 16k "Russians" (the Chinese-citizen 俄罗斯族 minority) with its own estimate. So I treated the low end, 40,000, as including that minority, which the map already has. Only the citizens' cities get rows. The alternative reading, 16,136 + 0.82×40,000 = 48,900, would add 22,000 instead of 13,000.
- **UAE.** The UAE publishes no nationality data. 100,000 is the lowest published range. FMC (a consultancy, 2025) says about 150,000, and AGBI cites 500k–700k with no source.

## 3. Why the refugee file has no rows

`overlay.apply` runs `second_generation`, which applies the `refugees_by_country_2026*.csv` stocks, **before** `minorities`. A RUS stock row for a host would raise `eeu.russian` to 0.82×N first. It would put the new Russians where Russians already live, or in urban cells when there are none: Bangkok and Jakarta, not Phuket and Bali. `minorities` would then see "cited total minus map value" ≈ 0 and place nothing. So the placement rows and stock rows for the same host cannot both work. I chose the placement rows, as the brief asks.

Cost: the non-Russian 18% of Russia's mix is not added. That is about 55,000 people over all hosts, for example about 3,600 Tatars per 100,000 citizens. If the lead wants them, either:

- run `minorities` before `second_generation`, so that the stock row then tops up only the other groups; or
- add a `minorities` row per group (e.g. `tms.tatar.unspecified`) at the same points.

**Pairs checked and found already in other files:** none. No `*,RUS` pair exists. The only BLR pair is `POL,BLR` (134,000, in `refugees_by_country_2026_migrants.csv`), which is fine.

**BLR elsewhere:** no stock was found that would raise the map:
- LTU: the map already has 63k Belarusians.
- GEO: the 2024 census counts them.
- CYP, ARE, THA: no figure published.

## 4. Hosts checked and not changed

| Host | Map now | Cited | Why no change |
|---|---|---|---|
| TUR | 111,410 | 81,635 Russians with residence permits (Interior Ministry, 13 Mar 2025; Haberturk/DHA 8 Apr 2025); Antalya alone about 32,450 (Governor H. Şahin, date unclear) | The map is already above the stock. The raise-only overlay cannot move people. **Recommend** a `relocate` row: TUR `eeu.russian` with Antalya province (Alanya, Konyaaltı, Muratpaşa) about 0.40 and Istanbul about 0.30 of the national total. TUR is a modelled country, so its Russians are probably spread by the national model. |
| GEO | 65,853 | 2024 census (Geostat, Jun 2026) used by the map; Russian citizens 37,715 in the census; 32,129 residence permits (PM Kobakhidze) | The census already counts the post-2022 residents, plus Abkhazia. **Recommend** checking placement: if the model spreads them, add a `relocate` to Tbilisi and Batumi. |
| KAZ | 3,203,865 | 97,500 Russian citizens with permanent residence (Interior Ministry, 1 Mar 2026); 9,761 (2024) and 8,148 (2025) new permits | Census 2021 ethnic Russians are already on the map. Most permit holders are ethnic Russians or Kazakhs who were already resident, and the net post-census influx is small against the 2021–26 decline. Not added, to avoid double counting. |
| KGZ | 299,175 | No stock found; census Mar 2022 | Post-mobilisation arrivals (192k entries in 2022) were mostly transit. |
| ISR | 252,477 | — | Built from CBS 2025 localities, which include the post-2022 olim. |
| DEU | 692,110 | — | Zensus 2022 citizenship plus the DEU,RUS override. A post-census stock (about 300k Russian citizens) gives a target of 0.42×N, far below the map. |
| ESP | 138,865 | — | Padrón municipal, so Russians are already in Torrevieja/Costa Blanca and Marbella. INE's 2026 Russian nationals (under 100k) × 0.82 is below the map. |
| PRT | 11,870 | AIMA RMA 2024 by nationality not reachable (503) | Likely about 10–15k Russians. Not changed. |
| EGY | 33,244 | Hurghada about 20,000 permanent residents (local administration, early 2010s, via Russian MFA consular history page); no current figure | The map is already above any cited figure. **Recommend** a `relocate` row: EGY `eeu.russian` with Hurghada (27.81E 27.23N, r 12) about 0.5 and Sharm el-Sheikh (34.33E 27.92N, r 10) about 0.15. |
| BLR origin | — | — | See section 3. |

Still unsourced: an official 2025–26 count for the UAE, Thailand, Vietnam, Sri Lanka, China, Argentina and Mexico. None of these countries publishes residents by nationality. The rows above use embassy or research estimates, marked low.

## 5. Other gaps the owner's remark points to (recommendations only)

The same places also lack other post-2020 expatriate communities:

- **UAE: Western expats.** The map has about 36,000 British (English 26,886, Scottish, Welsh, NI) and 19,000 French. Commonly quoted estimates are about 240,000 Britons (FCDO/press). The ARE mix comes from UN DESA, which has no UK or Russia rows for the UAE. Ukrainians (219 on the map), Kazakhs and other CIS citizens (GLMM: 147k Russian speakers already in 2021) are also missing.
- **Thailand, Bali, Vietnam: Ukrainians, Belarusians and Kazakhs.** These Russian speakers arrived with the Russians: THA, IDN and VNM have 0 Ukrainians and 0 Belarusians. No counts found.
- **Bali: Western residents.** IDN has no Australian or other Western group at all (only 1,653 `nwe.british_unspecified`). Bali's Kemenkumham office reported 109,801 foreigners living in Bali, 29,070 of them with KITAS (via Bali Discovery, undated). The top origins are Russia, the USA, Australia, the UK, Germany, Japan, France, Italy and the Netherlands.
- **Mexico: US citizens.** MEX has essentially no US-origin group. Census 2020 counted 797k US-born, and many are children of Mexican parents. Mexico City (Roma/Condesa) and the Riviera Maya have large post-2020 remote-worker communities. This needs a MEX,USA mix and a stock.
- **Portugal: Americans and other recent Western arrivals.** These are not covered by the 2021 census grid. AIMA 2024 counts 1.54M foreigners.
- **Serbia and Montenegro: Turks and Chinese.** In Montenegro about 13,000 Turkish citizens are officially resident (N1). Both countries are modelled and have no Turkish or Chinese group.
- **Georgia, Armenia, Turkey: Iranians and Indians.** Indians are second on Georgia's permit list (bm.ge). Not checked against the map.

Main URLs:
- https://aif.ru/travel/ne-tolko-zhertvy-posol-tomihin-rasskazal-kak-ne-popast-v-rabstvo-v-azii
- https://www.fontanka.ru/2026/02/14/76265409/
- https://bali.antaranews.com/berita/310263/imigrasi-kedatangan-warga-rusia-ke-bali-meningkat-sejak-2022
- https://gulfmigration.grc.net/wp-content/uploads/2023/05/Magdalena-Karolak-Migratory-flows-of-Russian-speaking-population-to-the-UAE-Final-2023-05-08.pdf
- https://en.politis.com.cy/social-lens/968050/third-country-nationals-legally-in-cyprus-at-175677
- https://armenia.un.org/en/download/140359/241551
- https://www.rferl.org/a/serbia-passports-citizenship-sanctioned-russians/33778410.html
- https://www.slobodnaevropa.org/a/crna-gora-vize-rusija-turska-kina/33819104.html
- https://ru.themoscowtimes.com/2025/01/31/v-kitai-nachali-tisyachami-pereselyatsya-rossiiskie-predprinimateli-vrachi-i-inzheneri-a153837
- https://www.haberturk.com/turkiye-de-ikamet-izniyle-yasayanlarin-sayisi-aciklandi-3780490
- https://www.thestar.com.my/news/focus/2026/06/27/cold-borscht-hot-resentment

All row-level sources are in the CSV.
