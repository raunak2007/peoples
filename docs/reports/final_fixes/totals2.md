# Final fixes round 2: national totals, post-census migrants, Kenya Indians, Svalbard, unknowns

No code was edited and nothing was built. Files written:

| File | What |
|---|---|
| `taxonomy/overlays/displacement/region_population_2026_totals.csv` | new, 21 national rows (`admin1_name` `*`) |
| `taxonomy/overlays/displacement/refugees_by_country_2026_migrants.csv` | new, 11 raise-only 2026 migrant stocks |
| `taxonomy/proposed/final2_totals_overrides.csv` | new, 16 rows: KEN,IND (15) and AUS,NPL (1) |
| `sources/SJM/national_targets.csv` | `unk.other_unspecified` (21.1%) replaced by a cited split; 112 rows, sum 1 |
| `sources/PCN/national_targets.csv` | new: Pitcairn was 100% `unk.unspecified` |

Both overlay files are read by the existing code without changes. `cells.adjust_population` reads
`region_population_2026_*.csv`, and `overlay._rows` reads `refugees_by_country_2026_*.csv`.

**Lead notes**
- ISR and PSE skip `adjust_population` (cells.py), so a `*` row for them would do nothing. None was added.
- `sources/SJM/NOTES.md` and a `sources/PCN/NOTES.md` were not written, because the brief limits the files I may write. The sources are in the CSV `source` column.
- Two pairs that I could not add because they are already in `refugees_by_country_2026.csv`. The lead may want to raise them:
  - **THA,MMR:** the file has 80,000 (camps). Thailand's Department of Employment counts about 2.3M Myanmar workers, and the map has about 1.1M Bamar.
  - **ESP,VEN:** the file has UNHCR 311,521. INE ECP gives 424,694 Venezuelan nationals on 1 Jan 2026.

  In `overlay.refugees_2026()` a later file overwrites the same pair, so these need an edit in the original file.

## 1. National totals (`region_population_2026_totals.csv`)

**Method**
- **What I compared.** `info.grid_pop` (data/stats) against UN WPP 2024 medium 2026, downloaded as
  `WPP2024_TotalPopulationBySex.csv.gz` from population.un.org. The grid is close to WPP 2025 almost everywhere, so the real question is where WPP differs from national figures.
- **Which countries I checked.** I checked every country where WPP is known to differ from national figures, about 90 national figures in all: recent censuses, register countries and statistics-office estimates.
- **When I added a row.** Only when the map is more than 5% and more than 5,000 people away from the best 2026 figure.
- **Skipped.** Countries that already have rows in `region_population_2026.csv` (UKR, SDN, SSD, SYR, LBN, HTI, YEM, MMR and the 9 territories).
- **How a row acts.** A `*`-only row scales the country uniformly.

| ISO3 | Map (grid) | 2026 figure | Map vs figure | Basis | Confidence |
|---|---|---|---|---|---|
| ALB | 2,781,868 | 2,335,930 | +19.1% | INSTAT 1 Jan 2026 (2023-census basis) | high |
| CUW | 185,503 | 158,006 | +17.4% | CBS Curaçao 1 Jan 2026 (Census 2023 basis) | high |
| CUB | 10,958,973 | 9,434,593 | +16.2% | ONEI, 31 Dec 2025 | medium-high |
| NCL | 294,010 | 264,596 | +11.1% | Census 2025 (ISEE/INSEE) | high |
| TGO | 9,618,079 | 8,685,000 | +10.7% | UN Population Division interim update (Jan 2026), re-based on RGPH-5 | medium-high |
| MDA | 3,016,505 | 2,730,530 | +10.5% | NBS 1 Jan 2026 2,365,645 + Transnistria/Bender register 364,885 | medium |
| TTO | 1,509,808 | 1,367,764 | +10.4% | CSO mid-2025 (via secondary reports; the CSO page returned 403) | medium-low |
| BDI | 14,220,671 | 12,938,000 | +9.9% | RGPHAE 2024 preliminary 12,332,788, projected at 2.7%/yr | medium |
| GMB | 2,791,070 | 2,549,000 | +9.5% | Census 2024 preliminary 2,422,712, projected at 2.45%/yr | medium |
| GUM | 168,399 | 153,836 | +9.5% | 2020 Census (no later official figure) | medium-low |
| PRY | 6,971,540 | 6,460,159 | +7.9% | INE revision 2025 (Censo 2022 basis), 2026 | high |
| BOL | 12,497,806 | 11,646,000 | +7.3% | Census 2024 final 11,365,333, projected at 1.08%/yr | medium |
| DJI | 1,176,572 | 1,101,000 | +6.9% | RGPH-3 2024 1,066,809, projected at 1.8%/yr | medium |
| LKA | 23,162,794 | 21,984,000 | +5.4% | Census 2024 final 21,781,800, projected at 0.55%/yr | medium-high |
| SGP | 5,852,313 | 6,210,000 | −5.8% | Population in Brief 2026 (June 2026) | high |
| ARE | 11,215,127 | 12,063,953 | −7.0% | FCSC 2025 | medium-high |
| AND | 82,457 | 89,058 | −7.4% | Dept. d'Estadística, 31 Dec 2025 | high |
| MLT | 542,820 | 588,254 | −7.7% | NSO, end 2025 | high |
| PRT | 10,419,934 | 11,424,031 | −8.8% | INE end-2025 (AIMA-based revision) | high |
| GEO | 3,807,501 | 4,235,337 | −10.1% | Geostat 1 Jan 2026 3,941,100 + Abkhazia 240,705 + South Ossetia 53,532 | medium-high / low |
| ESH | 595,829 | 670,993 | −11.2% | HCP RGPH 2024, two southern regions | medium |

Projections ("projected at x%/yr") are my own: the census count is carried forward at the last intercensal rate to mid-2026.
Every row's `note` gives the grid value, the difference and the confidence.

**Territory coverage**
- **Moldova.** The grid covers all of Moldova, including Transnistria and Bender, which hold about 16% of the grid (about 480k). The NBS figure (2,365,645) excludes them.
  - I added the left bank and Bender from Moldova's State Population Register: 364,885 people domiciled there on 31 Dec 2025 (Public Services Agency).
  - The de facto authorities' own figure, which is higher, could not be found and is not used.
  - Uniform scaling leaves about 435k there.
- **Georgia.** The map's Georgia includes Abkhazia and South Ossetia (sources/GEO/NOTES.md), so their last de facto censuses (2011, 2015) are added to Geostat's figure. Geostat's own series was revised from 3.70M to 3.93M after the 2024 census.
- **Western Sahara.** The ESH grid is the whole territory: the Moroccan-administered west and the Polisario-held east.
  - The figure is Morocco's 2024 census of Laâyoune-Sakia El Hamra plus Dakhla-Oued Ed-Dahab (36,828,330 − 36,157,337). That includes Tarfaya province (about 20k, north of 27°40′, so not ESH).
  - It excludes the sparsely peopled Polisario-held east and the Tindouf camps, which are in Algeria and already in camps.csv. No growth to 2026 was applied.
  - MAR (grid 38.26M) is within about 4% of the census without these two regions carried to 2026 (about 36.7M), so MAR is unchanged.
- **Cyprus (not changed).** The CYP grid (1.365M) covers the whole island. The Republic's government-controlled area is about 0.97M. The north is disputed: 2011 census 286k, and TRNC projections of 390–476k. The sum is 1.36–1.45M, within 5% of the grid.
- **Kosovo (not changed).** The 2024 census gives 1,602,515, including estimates for the four northern municipalities where Serbs boycotted. The grid is 1,678,659, 4.8% above, so under the threshold.
- **Serbia** (grid 6.71M) excludes Kosovo. SORS 2025 is about 6.59M, within 2%.

**Checked and not changed (within 5%, or no better figure)**
- **Within 5%:**
  - Europe: BGR +4.9% (NSI 6,423,207 at end 2025), ESP −3.4% (INE 49,596,499), IRL −4.4% (CSO 5,525,600).
  - Americas: CAN −4.4% (StatCan 41,798,407), CHL −1.7% (INE 20,150,948), PAN (INEC census-based revision), SLV +4.4% (census 2024, 6,029,976, carried to 2026), BRB −4.8% (2021 census, 269,090).
  - Asia and Pacific: AUS −4.2% (about 28.0M), MYS +4.0% (DOSM 34.4M), SYC +4.9% (NBS end-2025 projection 125,439), GUF about +5.1% (INSEE: 292,400 on 1 Jan 2025; average for 2025 about 294k, so borderline), NAM about −4% (NSA 2030 projection, interpolated).
  - Africa and the Middle East: KEN about +5% (KNBS 2025 provisional 53.3M; no 2026 figure), UGA (UBOS end-2026 projection 50,256,600), ZWE about +3% (ZIMSTAT), AGO (census 2024 36,604,681, about 38.9M in 2026), CPV, OMN (NCSI June 2026 5,398,645), KWT (PACI mid-2025 5,098,000; a press report of 5.31M for June 2026 was not verified), SAU (GASTAT 2024 35.3M, −3%).
  - Also checked and within 5%: ARM, UZB, TUR, POL, CZE, GRC, LTU, MNE, MKD, SRB, TZA, RWA, LBR, MRT, COG, TLS, KIR, FSM, ASM/MNP (under 5k), CCK (under 5k).
- **Not changed, decision needed (sources disagree or are contested):**
  - **GAB:** RGPL census, validated 27 Aug 2026, gives 3,518,621, of whom about 1.2M are foreigners. That is +37% on the grid and +94% since 2013. The Constitutional Court noted coverage problems and no methodology is public. Adding it would also need a migrant mix.
  - **EGY:** CAPMAS counts about 108M; WPP and the grid have 117.5M.
  - **IRN:** SCI counted 85.96M in Feb 2025; the grid has 92.0M. The coverage of Afghans is unclear.
  - **ETH:** the ESS projection comes from the 2007 census.
  - **AFG:** NSIA's figure is not census-based.
  - **THA:** the register (about 66M) excludes the 3–4M migrant workers.
  - **BIH:** entity estimates (about 3.35M) do not account for emigration.

  In all of these the map follows WPP.
- **No figure found:** HND (INE has no published 2026 figure; a 2026 census is under way), GNB (2025 census results not published), SLE (only WPP-based figures).

## 2. Post-census migrants (`refugees_by_country_2026_migrants.csv`)

**Method**
- **Thresholds.** A 2026 stock of 20k or more, and either 0.5% or more of the host or 100k or more. The flow must post-date the host's ethnicity source (`source.yaml` year or national_targets years).
- **Expected effect.** Before adding a row, I estimated what it would do: the stock times the origin's mix (with overrides) against the host's current leaves (data/stats), using the same 3× "native" rule as `second_generation`.
- **No repeats.** No pair repeats one in `refugees_by_country_2026.csv`; the script checks this.

| Host,origin | 2026 stock | Date | Source | Host source | Expected raise | Confidence |
|---|---|---|---|---|---|---|
| MYS,BGD | 803,332 | Jun 2025 | Home Ministry parliamentary reply: active PLKS holders | Census 2020 (non-citizens without nationality, resolved by UN DESA 2024) | about +495k Bengali | medium |
| MYS,NPL | 332,712 | Jun 2025 | Human Resources Ministry: foreign workers by country | same | about +52k (existing MYS,NPL override) | medium |
| PRT,BRA | 574,195 | 31 Dec 2025 | INE annual estimates (AIMA data) | Census 2021 by birthplace | about +379k | high |
| PRT,IND | 93,683 | 31 Dec 2025 | INE annual estimates | Census 2021 | about +39k (India's own mix) | medium; mix low |
| POL,BLR | 134,000 | 1 Jul 2026 | UdSC report "Obywatele Białorusi" | NSP 2021 | about +64k Belarusian | medium-high |
| URY,CUB | 27,517 | mid-2026 | UNHCR (asylum-seekers 27,454) | Census 2011 + UN DESA 2024 | about +27k | high |
| ZAF,ZWE | 1,012,060 | Census 2022 | Stats SA Census 2022 migration report | Census 2011 | about +598k | medium-high; mix medium |
| ZAF,MWI | 198,807 | Census 2022 | Stats SA Census 2022 (press summary) | Census 2011 | about +87k | medium |
| AUS,IND | 971,020 | 30 Jun 2025 | ABS country of birth (2021: 673,352) | Census 2021 ancestry | about +162k (existing AUS,IND override) | high |
| AUS,PHL | 412,530 | 30 Jun 2025 | ABS (2021: 310,620) | Census 2021 | about +115k | high |
| AUS,NPL | 213,580 | 30 Jun 2025 | ABS (2021: 122,506) | Census 2021 | about +98k Nepali (needs the AUS,NPL override) | high |

**Looked at and not added**
- **Map already at or above the 2026 stock.** ESP: INE ECP on 1 Jan 2026 gives Colombians 746,700, Peruvians 293,790 and Moroccans 1,003,312, against 311,520, 118,728 and 866,711 in 2022. But the map's Spanish leaves for these origins already exceed the stocks; it has, for example, mestizo Colombian 582k. Also LTU (2025 ethnicity data), KWT (PACI 2025 already used), GEO (2024 census), TUR (2024 register), CHL (Censo 2024), DZA–ESH (Tindouf camps already in camps.csv) and MYS–IDN (any raise only goes to tiny leaves).
- **No official stock statistics found.** Russians in Serbia (only "tens of thousands"; no MUP figure), Armenia (the 2022 census was taken after the first wave) and Cyprus. Nepalis and Indians in Croatia, Romania and Malta. Nigerians and Indians in GBR and IRL since 2021 (the UK no longer publishes stocks by birthplace from survey data).
- **Ancestry censuses where raise-only to a birthplace stock has no effect.** USA (ACS is still about a 2020 base; the Cuban and Nicaraguan origin counts already exceed the foreign-born stocks) and CAN (IRCC permits are not a stock by origin). The Gulf states (QAT, BHR, ARE, SAU, OMN) are already resolved with UN DESA 2024 origins or PACI/NCSI data.
- **Origin mix would be wrong.** ZAF,MOZ (416,564 Mozambique-born): Mozambique's national mix is Makhuwa-heavy, while migrants come mostly from the Tsonga/Changana south. It needs an override from the southern provinces' languages, which I could not source. ARM,AZE (106,633 Karabakh Armenians, UNHCR) would add Azerbaijanis, and the Armenian leaf cannot be raised.
- **Just under 0.5% of the host.** PRT,NPL 56,866 and PRT,BGD 56,724. ZAF,LSO adds nothing.

## 3. Indians in Kenya (`final2_totals_overrides.csv`, KEN,IND)

**What exists.** No census of communities exists. The anchors:
- KNBS 2019 counted 47,555 Kenyan Asians and 42,972 Asians without Kenyan citizenship (via Wikipedia, citing Vol. IV).
- Among Kenya-born people in England and Wales, the settled East African Asian diaspora, the main language is Gujarati 16% and Panjabi 5% (ONS Census 2021, Birmingham City Council profile).
- Morovich, *Indian Africa* (2015): Kenya's Asians are 63% Hindu (including Sikh and Jain) and 36% Muslim. The Muslims are mostly Gujarati or Kutchi (Ismaili, Bohra, Ithnasheri). The chapter also gives Nakuru's community associations.

**Mix**
- **Settled share.** 0.76 of the total: Kenyan-citizen Asians plus half of the non-citizens, many of whom are long-settled holders of British passports. Within it:
  - Gujarati-speaking 72.2%, of whom a quarter are Kutchi (judgement from Nakuru association sizes)
  - Punjabi 22.8%
  - Goan 5% (`sas.konkani`; judgement)
- **Recent expatriates.** The other 0.24 take India's own mix (leaves of 2% or more).

| Leaf | Share |
|---|---|
| Gujarati | .426 |
| Punjabi | .182 |
| Kutchi | .138 |
| Hindi | .080 |
| Konkani (Goan) | .038 |
| Small Indian leaves | .136 in all |

Confidence low. The current map gives these people India's national mix (17k Hindi, 2k Gujarati).

## 4. Svalbard (`sources/SJM/national_targets.csv`)

**Sources**
- SSB article "Høy befolkningsutskiftning og økende mangfold på Svalbard ved inngangen av 2026" (1 Jan 2026) names the largest citizenships: Russia 305, Philippines 136, Thailand 115, Tajikistan 83, Ukraine 78, Germany 78, Sweden 59. The old targets lacked Germany and Tajikistan.
- StatBank 12622 gives Longyearbyen and Ny-Ålesund by citizenship group: Norway 1,598; other Nordic 114; EU/EFTA before 2004 261; other Europe 172; Africa and Asia 283; America and Oceania 84.
- Table 11366, which has country detail, returns zeros for Svalbard.

**Residual "other" (613 people)**
- Germany 78 → `nwe.german_people`, Tajikistan 83 → `iac.tajik` (named by SSB).
- The other 452 are the group residuals after the named countries:
  - other Nordic: 55
  - old EU/EFTA: 183
  - other Europe: 98, after about 74 Russian and Ukrainian citizens who live in Longyearbyen (the Tajiks are assumed to be in Barentsburg)
  - Africa and Asia: 32
  - America and Oceania: 84
- Each group residual is split by the same citizenships' stock in mainland Norway (SSB 11366, 2026; refugee origins left out). Each country is then mapped to its own main groups (5% or more, data/stats). This is a proxy, low confidence.

Shares sum to 1 (112 rows). The largest new rows are Polish (about 47 people), Spanish (40), Danish (34), Dutch (31), Italian (27), French (26) and English (21).

## 5. Remaining `unk.*` and uncited mixes

**Unknowns.** In data/stats only **PCN** (35 people, 100% `unk.unspecified`) has more than 1% in `unk.*` leaves; JEY has 0.7%.
- PCN now has targets: `mix.pitcairn_norfolk` 0.90, `nwe.english` 0.05, `edn.nz_european` 0.05.
- The source is the Government of the Pitcairn Islands, "Life on Pitcairn": about 35 permanent residents, mostly descended from the Bounty mutineers and the Polynesians with them. The shares are estimates, low confidence.
- SJM's 21% "other" was not visible in data/stats, because unknowns are redistributed, but it is now replaced as described in section 4.

**Large "unspecified" leaves.** These are real identities, not unknowns, and are listed for information only:
- Han unspecified: CHN 86%, MYS 21.5%, MAC 13%, THA 12.7%, BRN 9.6%, HKG 9%
- Egyptian unspecified: EGY 92%, KWT 14%, ARE 8.6%
- Afro-Panamanian unspecified: PAN 29%
- Luhya and Kalenjin unspecified: KEN 12%

**Migrant mixes still using the origin's national mix without a cited split**
- MMR,IND (no source found)
- PRT,IND (Punjabi-heavy in reality)
- ZAF,ZWE (Ndebele probably under-represented)
- ZAF,MOZ (not added)
- GBR/IRL Nigerians and the other pairs still deferred in migrants.md
