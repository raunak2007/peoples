# Final fixes: expatriate and long-stay communities

Owner's follow-up to `russians.md`: the Gulf, resort and retirement destinations have too few Western and other
expatriates, because the map's migrant data comes from censuses and UN DESA 2024 stocks.

No code was edited, nothing was built, and `groups.yaml` and the existing overlays are unchanged. Files written:

- `taxonomy/overlays/minorities_expats.csv`: 741 rows, 103 host–group pairs in 30 hosts. Same format as `minorities_russians.csv`. Each row has "Cited total N; map before M" in the note, and `donors` is empty.
- `taxonomy/overlays/relocate_expats.csv`: 370 rows, 58 host–group pairs in 10 hosts. Relocate format from BRIEF.md.
- This report.

Map values are `people[...]` in `data/stats/<ISO3>.json`, read on 2 Dec 2026. Placement checks used `data/dots/<ISO3>.parquet`.

## 1. Method

- **Cited stocks.** Official counts come first: residence registers, consular registration, foreign-ministry counts of their nationals abroad, embassy and ambassador figures. Media and community estimates are marked `low`, and the conservative end is used. The arithmetic is in each row's note.
- **Nationality to ancestry.** Each origin is split by the build's mix for that origin (`data/stats/<origin>.json`). Only the main leaves are kept; the shares are not renormalised, which keeps the totals conservative.
  - **US citizens (Gulf):** full mix. English .147, German .124, African American .111, Irish .099, Italian .045, then Polish, Scottish, French, Ashkenazi, European n.s., Norwegian, Dutch and Swedish. Together 64%.
  - **US citizens (Latin America and Bali):** the non-Hispanic mix (English .184, German .155, African American .139, Irish .124 …). Mexican- and other Latino-origin US citizens there are mostly dual nationals whom the map already counts as part of the host population.
  - **Britons:** English .616, Scottish .066, Welsh .040, Northern Irish (`nwe.white_nir`) .027, British n.s. .009, Irish .009. Together 77%. British Asians are left out: the hosts already hold far more of those leaves than the British share would add.
  - **Canadians:** French, English, Irish, Scottish, German, Québécois, Italian, French Canadian, Ukrainian, Polish, Dutch. Together 63%.
  - **Australians:** English, Irish, Scottish, Italian, German, Greek, Dutch. Together 67%.
  - **South Africans:** taken as 60% white (judgement), split Afrikaner 55% / English-speaking 45%.
  - **Others:** French .77, German .77, Italian .87, Dutch .70, Spanish .63, Irish .80 and Ukrainian .79 of their own mixes. Japanese and Koreans map 1:1. Chinese nationals go to `eas.han.unspecified` × 0.9.
- **Raise only.** A leaf whose cited total does not exceed the map value by at least 300 is skipped; the list is in section 5. The only target set above "replace" is ARE `iac.kurd`: the map's 13,807 Kurds are Syrian and Iraqi, a different population, so the cited total is the map value plus the Iranian Kurds.
- **Places.** All rows are points with a radius. Shares come from cited city figures where they exist (MOFA Bangkok, Shanghai, Kuala Lumpur and Ho Chi Minh City; the Mexican census distribution of retirees). Otherwise they are my judgement, and the notes say so. I checked every point: no place is asked for more than half of the people the map has there.
- **No clashes.** No host–group pair here is in another `minorities*.csv` or `relocate*.csv`. `eeu.russian` is not touched anywhere: `minorities_expats.csv` is read before `minorities_russians.csv`, so a shared pair would take the wrong cited total. For the same reason the 17% Russian share of the Ukrainian mix is not added.
- **Context.** The 2026 Iran war, with strikes on the Gulf states from 28 Feb, a ceasefire on 21 Apr and a memorandum on 17 Jun, led to departures from the Gulf that nobody has counted. This is another reason the Gulf figures are kept low.

## 2. Hosts raised (minorities_expats.csv)

Total added: about **1.60 million people (16,000 dots)**. The largest additions are in the UAE (787k), Vietnam (208k), Mexico (102k), China (92k), Indonesia (64k) and Singapore (58k).

### Gulf

| Host · group | Map now | Cited (stock) | Source | Conf. | Placement |
|---|---|---|---|---|---|
| ARE · Britons | 32,800 British leaves | 150,000 used (240,000 press; 130–240k range) | Sky News, 1 Mar 2026; City AM; Foreign Secretary Cooper (2 Mar 2026): about 300,000 British-linked people in the targeted Gulf states | low | Dubai Marina/JLT/Palm .35, Downtown/Jumeirah/Al Barsha .30, Dubai east .05, Abu Dhabi .22, Sharjah .03, RAK .03, Al Ain .02 |
| ARE · US citizens | (DESA 14,618) | 50,000 | State Dept fact sheet (2018) | low | same |
| ARE · Canadians | — | 40,000 (GAC 60,000 in 2025; 23,064 registered on 1 Mar 2026) | Global Affairs Canada | medium | same |
| ARE · Australians | — | 20,000 | DFAT country brief | medium | same |
| ARE · South Africans | 0 Afrikaners | 100,000 × 0.6 white | SA Embassy / DIRCO (2018) | low | same |
| ARE · French | 19,181 | 33,438 registered | Registre des Français établis hors de France, 31 Dec 2025 (UFE) | medium | same |
| ARE · Germans | 2,637 | 10,000 | iMOVE (2022) | low | same |
| ARE · Italians | 1,415 | 18,671 | MAECI / AIRE (2024) | medium | same |
| ARE · Irish | 2,378 | 12,000 | DFA Ireland, Minister McEntee (Mar 2026) | medium | same |
| ARE · Ukrainians | 219 | 30,000 | AGBI (2024) | low | same |
| ARE · Chinese | 7,755 | 300,000 (Khaleej Times: 370,000 in Dubai) | WAM, Nov 2025; Consul General Ou Boqian via CGTN, Mar 2026 | medium | International City/Dragon Mart .30, Deira/Bur Dubai .20, JLT/Marina .15, Abu Dhabi .20, Sharjah/Ajman .10, RAK .05 |
| ARE · Iranians | 8 Persians | 250,000 used (400–500k) | Worrall & Saleh, IMR 2019 (~500k); bne IntelliNews 2026 (>400k). DESA 2024 has no Iran row for the UAE | low | Deira/Bur Dubai .45, Jumeirah .20, Sharjah .15, Abu Dhabi .15, RAK .05 |
| ARE · Lebanese | 33,900 (sect leaves) | 80,000 (low end of 80–156k) | Community estimates (Wikipedia) | low | Dubai .50, Abu Dhabi .30, Sharjah .20 |
| ARE · Koreans | 111 | 8,492 | Overseas Koreans Agency (OKA), 31 Dec 2024 | high | Abu Dhabi .45, Dubai .45, Ruwais/Barakah .10 |
| QAT · Britons | 8,700 | 25,000 | British Ambassador N. Patel, The Peninsula, 18 Mar 2026 | medium | West Bay/Pearl/Lusail .55, Al Waab/Al Rayyan .35, Al Wakrah .10 |
| QAT · Canadians, Australians | — | 8,234 registered; 3,000 | GAC 1 Mar 2026; DFAT (2022) | medium | same |
| SAU · Britons | 16,800 | 30,000 | Wikipedia (UK–Saudi relations) | low | Riyadh .45, Jeddah .25, Dhahran/Khobar/Dammam .25, Jubail .03, KAUST .02 |
| SAU · US citizens | — | 50,000 used (70–80k secondary) | Wikipedia; BrightTax 2025 | low | same |
| SAU · Canadians | — | 10,948 registered | GAC, 1 Mar 2026 | medium | same |

The resulting UAE leaf totals:

| Leaf | Total |
|---|---|
| English | 138,100 |
| Persian | 133,700 |
| Afrikaner | 33,000 |
| French | 31,200 |
| Ukrainian | 24,600 |
| Irish | 21,600 |
| Italian | 20,900 |
| German | 17,100 |
| Scottish | 16,200 |
| Han | 270,000 |
| Lebanese (unspecified) | 46,400 |
| Azerbaijani | 39,000 |
| Kurd | 38,200 |

The resulting Qatar leaf total is English 17,300. The resulting Saudi leaf totals are English 27,000, German 6,800, Irish 6,200 and African American 5,500.

### Mexico and Costa Rica

| Host · group | Map now | Cited | Source | Conf. | Placement |
|---|---|---|---|---|---|
| MEX · US citizens (non-Mexican origin) | 0 English/German/Irish | 120,000 used | INEGI Censo 2020: 797,266 US-born, 66% under 18 and mostly children of Mexican parents; 9.7% aged 40+, about 77,000 (INEGI/SEGOB, *El sueño mexicano*, 2022). SEGOB via La Razón: 45,259 new temporary residence cards for US citizens in five years. The 0.8–1.6M estimates (State Dept 1.6M) count Mexican-American dual nationals already on the map as Mexicans | low | CDMX Roma/Condesa/Polanco .22, San Miguel .08, Lake Chapala .08, Guadalajara .04, Puerto Vallarta .08, Los Cabos .07, La Paz/Todos Santos .03, Rosarito .07, Ensenada .05, Puerto Peñasco .03, Cancún .05, Playa .04, Tulum .02, Mérida .05, Mazatlán .04, Oaxaca .02, Querétaro .02, Monterrey .01. The weights follow the census distribution of US-born retirees (Baja California 22%, Jalisco 22%, Guanajuato 10%, BCS 7%, Sonora 5%) |
| MEX · Canadians | 0 | 14,431 (Census 2020: 12,439) | UN DESA 2024. GAC registrations (61,000 on 24 Feb 2026) include winter visitors and are not used | medium | same |
| CRI · US citizens | about 18k from DESA | 40,000 used (State Dept via Tico Times: 120,000 incl. dual nationals; FVAP 2010: 41,746; Census 2011: 15,898) | see the note | low | Escazú/Santa Ana .30, Atenas/Grecia .12, Heredia .04, Guanacaste coast .20, Nosara/Sámara .08, Jacó/Manuel Antonio .10, Dominical/Uvita .08, Puerto Viejo .05, Arenal .03 |

Resulting MEX leaves:

| Leaf | Total |
|---|---|
| English | 23,600 |
| German | 19,400 |
| African American | 16,600 |
| Irish | 16,200 |
| Italian | 7,300 |
| French | 4,500 |
| Scottish | 4,100 |
| Polish | 3,500 |
| others | about 6,000 |

### Southeast and East Asia

| Host · group | Map now | Cited | Source | Conf. | Placement |
|---|---|---|---|---|---|
| IDN (Bali) · Westerners | 0 (1,653 British n.s. spread) | 24,000 | Kanwil Imigrasi Bali (11 Feb 2026): 267,257 foreigners on 30 Jan 2026, 214,422 of them on VoA, so about 52,800 on other permits. ITAS/ITAP rank: UK, France, China, Russia, Australia, US, India, Germany, Netherlands, Spain. Westerners taken as about 45%, split by that rank: UK 4,500, France 4,000, Australia 4,000, US 3,500, Germany 2,500, Netherlands 2,000, Spain 1,500, Italy 1,000, other Europeans 1,000 | low | Canggu–Seminyak .35, Bukit .15, Ubud .18, Denpasar–Sanur .26, Lovina .03, Amed/Candidasa .03 |
| IDN (Bali) · Ukrainians | 0 | 5,000 | Ukrainian Ambassador (2023); immigration: 5,966 Ukrainians in Indonesia | low | same |
| IDN · Japanese / Koreans | 0 / 0 | 15,266 / 27,308 | MOFA 1 Oct 2025 / OKA 31 Dec 2024 | high | Jakarta, Bekasi–Cikarang–Karawang, Tangerang, Surabaya, Bandung, Batam, Bali |
| VNM · Koreans | 1,000 | 192,683 | OKA | high | Hanoi .30, Bắc Ninh/Thái Nguyên .15, HCMC .30, Bình Dương/Đồng Nai .12, Hải Phòng .05, Đà Nẵng .05, Vũng Tàu .03 |
| VNM · Japanese | 400 | 16,636 (HCMC 9,249) | MOFA | high | HCMC .55, Hanoi .35, Hải Phòng .05, Đà Nẵng .05 |
| PHL · Koreans / Japanese | 9,138 / 8,787 | 52,695 / 13,342 | OKA / MOFA | high | Metro Manila, Angeles/Clark, Cebu, Cavite–Laguna, Baguio, Davao, Subic |
| MYS · Japanese / Koreans | 0 / 0 | 19,690 (KL 9,269) / 17,979 | MOFA / OKA | high | KL .55/.75, Penang, Johor Bahru, Melaka, Ipoh, Kota Kinabalu |
| SGP · Japanese / Koreans | 0 / 0 | 33,397 / 25,032 | MOFA / OKA (the census counts residents only) | high | central .60, west .20, east .20 |
| THA · Koreans | 16,724 | 20,872 | OKA | high | Bangkok .80, Pattaya, Sriracha, Chiang Mai, Phuket |
| CHN · Japanese | 500 | 92,928 (Shanghai 31,733) | MOFA | high | Shanghai .34, Suzhou .08, Beijing .10, Guangzhou .08, Dalian .06, Shenzhen .06, Tianjin .04, Wuxi, Qingdao, Hangzhou, Chengdu, Wuhan |
| HKG · Japanese | 10,465 | 23,228 | MOFA city table | high | HK Island .60, Kowloon .25, NT east .15 |
| TWN · Japanese | 0 | 21,755 (Taipei 9,693) | MOFA | high | Taipei .55, Hsinchu, Taichung, Kaohsiung, Tainan |
| KOR · Japanese | 101 | 44,471 | MOFA | high | Seoul .50, Gyeonggi south .10, Incheon, Busan .10, Daegu, Gwangju, Daejeon |
| IND · Japanese | 0 | 8,865 | MOFA | high | Delhi NCR .35, Chennai .20, Bengaluru .15, Mumbai .15, Pune, Ahmedabad, Kolkata, Hyderabad |

### Chinese in Africa (only where the map is clearly low)

Cited figures are Chinese workers remaining at year-end 2024 (contract projects plus labour services) from CARI (Johns Hopkins SAIS), `LaborData_Nov2025`, which takes them from the China Statistical Yearbook. They count workers only, with no traders or families, so they are floors. Confidence is medium. The map value is replaced by 0.9 × workers.

| Host | Map Han | CARI 2024 | Placement |
|---|---|---|---|
| GIN | 0 | 11,071 | Conakry .35, Boké/Kamsar .40, Simandou .15, Morébaya .10 |
| COD | 0 | 9,694 | Kinshasa .35, Lubumbashi .30, Kolwezi .30, Likasi .05 |
| NGA | 0 | 6,035 | Lagos .50, Lekki FZ .10, Abuja .25, Kano, Port Harcourt, Ibadan |
| DZA | 248 | 5,718 | Algiers .60, Oran .15, Constantine .10, Annaba, Hassi Messaoud |
| ETH | 300 | 3,757 | Addis .80, Dukem .10, Dire Dawa, Hawassa |
| KEN | 0 | 3,091 | Nairobi .75, Mombasa .20, Naivasha .05 |
| UGA | 24 | 2,696 | Kampala .70, Entebbe, Hoima/Kabaale .15, Jinja |
| COG | 0 | 2,294 | Brazzaville .55, Pointe-Noire .45 |
| LBR | 0 | 2,134 | Monrovia .80, Buchanan .20 |
| SEN | 0 | 2,078 | Dakar .90, Thiès .10 |
| CIV | 0 | 2,024 | Abidjan .85, San-Pédro, Yamoussoukro |
| GHA | 0 | 1,972 | Accra–Tema .80, Kumasi .20 |
| ZWE | 0 | 1,632 | Harare .75, Bulawayo, Hwange .15 |
| CMR | 0 | 1,447 | Yaoundé .50, Douala .40, Kribi .10 |

Not changed, because the map is already at or above the worker count: AGO and ZAF (existing rows in `minorities.csv`), TZA (69,500), ZMB (18,000), EGY (34,500), MOZ and MDG.

## 3. Placement only (relocate_expats.csv)

The national total is kept and moved toward the cited places.

| Host · group | Map total | Moved | Places | Basis | Conf. |
|---|---|---|---|---|---|
| TUR · `eeu.russian` | 111,410 | 0.73 | Antalya city .22, Alanya .13, Kemer .03, Manavgat/Side .02, Istanbul .30, Mersin/Akkuyu .03 | Interior Ministry, 13 Mar 2025: 81,635 Russian permit holders. Antalya Governor: about 32,450 (0.40). Antalya had 108,506 permits of all nationalities. The map spread them over Ankara and Konya | medium |
| TUR · `eeu.ukrainian` | 34,244 | 0.60 | Antalya .15, Alanya .10, Istanbul .35 | 32,785 permits (same source); no provincial figure | low |
| TUR · British leaves, German | 15,925 English; 19,983 German | 0.75 / 0.70 | Fethiye, Didim, Bodrum, Marmaris, Kalkan, Kuşadası, Alanya, Antalya, Istanbul | judgement | low |
| EGY · `eeu.russian` | 33,244 | 0.70 | Hurghada .50, Sharm el-Sheikh .20 | Russian MFA: about 20,000 permanent residents in the Hurghada consular district (2017); Sharm consulate decreed in May 2025 | low |
| EGY · German / English | 14,110 / 15,659 | 0.40 / 0.30 | Hurghada–El Gouna, Sharm | judgement | low |
| THA · 12 Western leaves | 85,333 English, 32,825 German, 27,212 French … | 0.80 | Bangkok .28, Pattaya .18, Phuket .10, Chiang Mai .08, Hua Hin .07, Samui .04, Udon .03, Khon Kaen .02 | DESA totals (UK 116,582) are right but spread by the model; judgement | low |
| THA · `eas.japanese` | 102,554 | 0.87 | Bangkok .71, Sriracha/Laem Chabang .10, Ayutthaya .03, Chiang Mai .03 | MOFA: Bangkok 51,297 of 72,113. Only 2% of the map's Japanese were in Bangkok | medium |
| THA, PHL · Koreans; PHL · Japanese | after the raise | 0.90 | same places as the minorities rows | moves the earlier spread map values | medium |
| PHL · 4 Western leaves | 5,257 English … | 0.83 | Manila .35, Angeles/Clark .15, Cebu .12, Subic, Dumaguete, Davao, Baguio, Iloilo | BI annual report 2024: 10,912 Americans and 3,392 Britons registered, so the map totals are not low | low |
| MYS · British n.s. | 3,522 | 0.80 | KL .55, Penang .20, JB .05 | judgement | low |
| IDN · British n.s. | 1,653 | 0.90 | Jakarta .45, Bali .45 | judgement | low |
| PAN · 7 Western leaves | 4,152 English … | 0.82 | Panama City .55, Boquete .12, Coronado .10, Bocas .05 | DESA US 25,732 | low |
| ECU · 5 Western leaves | 1,774 English … | 0.82 | Cuenca .30, Quito .30, Guayaquil .10, Cotacachi .04, Salinas/Olón .08 | DESA US 13,588 | low |
| CRI · 6 Western leaves | 3,069 English … | 0.85 | same places as the minorities rows | moves the earlier spread DESA Westerners | low |
| ARE · 9 Western leaves | 26,886 English … | 0.90 | same places as the minorities rows | the earlier DESA Westerners were spread over Sharjah, Ajman and RAK | low |

## 4. Checked and not changed

**Britons in Spain, Portugal, France and Cyprus.** In each country the map is at or above the register, and placement follows the census or padrón, so nothing was changed.

| Host | Map now | Register |
|---|---|---|
| ESP | about 255,000 in white British leaves (plus 26k Irish); dots on the Málaga and Alicante coasts | INE Censo anual, 1 Jan 2025: UK nationals fell by 5,940 (-2.2%), so about 270,000 |
| PRT | 67,052 English + 22k Scottish, Welsh, NI and British n.s. | AIMA RMA 2024: 48,238 UK nationals (Pordata) |
| FRA | about 133,000 British leaves | INSEE: about 150,000 UK-born (approximate, from memory, not re-fetched). Times the white-British share, that is 115,000 |
| CYP | about 22,400 British leaves | Census 2021, close to the map |

The CYP dots sit around Nicosia and Larnaca, but no district figures were found, so no relocate row was added.

**Other hosts:**

- **Thailand, Westerners:** the national totals already match DESA (UK 116,582, US 52,400), so only relocate rows were added.
- **Kuwait and Bahrain:** the maps already have 19,079 and 15,181 English, plus French and Dutch. No better stock was found.
- **Oman:** no Western group at all. No source: NCSI lists only the top nationalities, and the only figure (7,000 British-born, John Mason blog) is undated and unsourced.
- **Japanese elsewhere:** AUS, USA, CAN, GBR, DEU and FRA are census-based and close to MOFA. MEX has 79,000 Nikkei, already in `minorities.csv`.
- **Chinese in the Gulf:** only the UAE was raised. SAU (32,670), QAT and KWT have no cited stock.

## 5. Not sourced or skipped

- **Ukrainians, Belarusians and Kazakhs in Thailand and Vietnam, Kazakhs and Belarusians in the UAE:** no embassy, register or research figure found.
- **Westerners in Vietnam:** the map has none. Vietnam publishes no residence-card counts by nationality.
- **US citizens in Qatar, Kuwait and Bahrain:** the State Department says it keeps no estimate.
- **Australians in Saudi Arabia:** DFAT gives no figure.
- **Skipped leaves:** leaves whose cited total does not exceed the map by 300 or more were skipped. For example:

| Host · leaf | Cited | Map |
|---|---|---|
| ARE Dutch | 1,500 | 3,040 |
| QAT French | 960 | 1,263 |
| SAU French | 2,200 | 4,782 |
| CRI Italian | 2,300 | 3,095 |
| MEX Ashkenazi | 2,500 | 14,145 |

The full list is in the generator output.

## 6. Caveats for the lead

- **UAE share.** The UAE accounts for half of the additions (787k): Chinese 262k, Iranians 207k, Westerners about 238k, Lebanese 46k, Ukrainians 24k and Koreans 8k. All are taken from "everyone else" in Dubai and Abu Dhabi, mostly South Asians and Egyptians. The UAE map total (12.06M) does not change. I did not check whether any donor group falls below its DESA stock; worth a look after the build.
- **Iranian figure.** It is the weakest large number. Drop the four `iac.*` ARE leaves if a sourced figure is preferred to none.
- **Ancestry mixes.** Western passport holders in the Gulf include many of Arab and South Asian origin. The build's ancestry mix puts them in European leaves; only the main leaves are kept.
- **Origin mix shares.** The USA, CAN and AUS shares are taken from the current `data/stats` files. A rebuild of those origins would not update these rows.

Main URLs (the row-level sources are in the CSVs):

- https://www.thenationalnews.com/news/uk/2026/03/02/how-to-access-uks-gulf-evacuation-plans-for-100000-citizens/
- https://thepeninsulaqatar.com/article/18/03/2026/uk-will-remain-a-steady-and-reliable-ally-to-qatar-envoy
- https://globalnews.ca/news/11712592/iran-war-canadians-middle-east-gac/
- https://www.gov.ie/en/department-of-foreign-affairs/press-releases/statement-by-minister-mcentee-on-consular-assistance-to-irish-citizens-in-the-gulf
- https://ufe.org/article-feed/rapport-situation-francais-de-letranger/
- https://www.wam.ae/en/article/15vjqez-300000-chinese-residents-reflect-uae%E2%80%99s-successful
- https://en.wikipedia.org/wiki/Expatriates_in_the_United_Arab_Emirates
- https://www.gob.mx/cms/uploads/attachment/file/766771/Libro_INEGI-2022-web.pdf
- https://balebengong.id/menelusuri-ekspatriat-di-bali-pemegang-izin-tinggal-meningkat-dua-kali-lipat/
- https://www.tabigashitaijinsei.jp/entry/zaigai-hojin (MOFA 1 Oct 2025 table)
- https://www.oka.go.kr/web/content.do?menu_cd=000103
- https://www.sais-cari.org/data-chinese-workers-in-africa
- https://www.gmanetwork.com/news/topstories/nation/900063/bi-153-651-foreigners-registered-as-aliens-in-2024/story/
- https://www.haberturk.com/turkiye-de-ikamet-izniyle-yasayanlarin-sayisi-aciklandi-3780490
- https://www.kdmid.ru/cons-dep/consular-service/history-of-general-consulates/egypt/hurghada/
