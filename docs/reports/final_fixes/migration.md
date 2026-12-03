# Migration: irregular migrants, temporary workers, students and recent arrivals

No code was edited and nothing was built. Files written:

- `taxonomy/overlays/displacement/refugees_by_country_2026_migration.csv`: 24 raise-only host × origin rows. None of the pairs is in another `refugees_by_country_2026*.csv` file (checked).
- `taxonomy/proposed/migration_overrides.csv`: one pair, SAU,ETH (3 rows, shares sum to 1).

"Map" below means `data/stats/<ISO3>.json` "people" as of 2–3 Dec 2026. "Implied" means the origin's characteristic group in the host divided by its share in the origin mix (`pipeline.origin.origin_mix`, with overrides).

## How the raise works, and what it cannot do

`overlay.second_generation` sums `people × origin-mix share` over every origin listed for a host, per leaf. It then raises each leaf to that target. A leaf the host already holds at 3× its target or more counts as native and is skipped. Two consequences shaped what I added:

1. **Origins whose main group is native to the host add almost nothing.** This applies to Nepalis in India (sas.nepali is already 3.17M, mostly Indian Gorkhas), Bangladeshis in India (105M Bengali), Cambodians in Thailand (1.64M Northern Khmer), Mozambicans and Basotho in South Africa (Tsonga and Sotho), Pashtun Afghans in Pakistan, and Burkinabè in Côte d'Ivoire. A row for these pairs only raises the origin's minor groups (Magar, Tharu, Chakma and so on). I added no rows for them; see the table.
2. **Ethnicity censuses (UK, US, Canada).** A birthplace stock is compared with the whole ethnic group, including people born in the host, so a plain foreign-born number is a no-op. For the UK I therefore used the 2021 ethnic-group count plus net migration of that nationality since census day.

## Rows added (estimated effect after the raise, before the 60%-of-donors cap)

| Host | Origin | Map now (implied) | Cited 2026 figure | Source | Conf. | Adds (approx.) |
|---|---|---|---|---|---|---|
| RUS | UZB | 426k Uzbeks (incl. citizens) | 925,200 (>90 days, Nov 2026) | Uzbek MVD/Migration Agency via Vedomosti/RIA, 27 Nov 2026 | medium | +603k Uzbek |
| RUS | TJK | 468k Tajiks | 951,900 | MVD: 16.7% of 6.3M at start of 2025, scaled to 5.7M total (MVD, RG 24 Feb 2026) | medium-low | +377k Tajik, +19k Pamiri |
| RUS | KGZ | 191k Kyrgyz | 592,800 | MVD: 10.4% of 6.3M, scaled the same way | medium-low | +281k Kyrgyz |
| RUS | IND | ~8k | 56,000 work permits issued in 2025 | MVD via RG, 24 Feb 2026 | low-medium | +~50k |
| LBY | NER, TCD, NGA, BGD, SYR, GHA, MLI | Niger/Egypt/Chad already in national_targets (DTM R59); BGD/SYR/GHA/MLI ≈ 0 | 185,008 / 87,862 / 33,133 / 23,374 / 15,995 / 14,337 / 12,554 | IOM DTM Libya Migrant Report R61 (Jan–Feb 2026), Fig. 2 | high | +111k |
| THA | LAO | 161k Lao (implied 294k) | 364,785 work permits | Thai MoL, Department of Employment, Sep 2026 | medium-high | +60k |
| SAU | ETH | 170k (census 2022: 159,300) | 500,000 | IOM: ~750k Ethiopians, 450k irregular (2022); 95k returns in 2025 | low-medium | +380k (with the new mix) |
| SAU | IND, PAK, BGD, EGY, PHL, NPL | non-Saudis 14.3M in the map | census 2022 × 1.1731 (GASTAT 2024: 15.7M non-Saudis vs 13.38M in census 2022) | GASTAT Population Estimates 2024; Census 2022 citizenship tables | medium-low (split assumed proportional) | +~0.8M |
| BRA | BOL | 0 | 80,300 Bolivia-born | IBGE Censo 2022 migration results (Jun 2025) | high (count) | +74k |
| TUR | TKM | 122k Turkmen | 222,136 residence permits | Göç İdaresi, 12 Nov 2026 | medium-high | +72k |
| GBR | IND | Indian leaves imply ~2.0M | 2,635,388 = 1,864,318 (E&W 2021) + 771,070 net | ONS TS021; ONS LTIM YE Dec 2025, tables 3e/3f | medium | +~400k |
| GBR | PAK, BGD | implied 1.84M / 0.70M | 1,863,309 / 743,151 (same method) | same | medium | +~120k |

**Total added: about 3.4M people** (my replay of the raise: RUS 1.35M, SAU 1.19M, GBR 0.53M, LBY 0.11M, BRA 0.07M, TUR 0.07M, THA 0.06M). The build's 60% donor cap may trim this a little.

Notes on specific rows:

- **Russia.** Russian citizens of these ethnicities are already in the 2021 census. Because the overlay only raises, they are not added twice, which makes these rows conservative. The MVD "controlled persons" register held about 800k people at end-2025, about 160k of them Tajik. Belarusians (9.5% of the MVD total, about 0.54M after scaling) were **not** added: many are short-stay commuters. Ukrainians were not added either (see below).
- **Saudi Arabia.** GASTAT publishes no nationality split after the census. The six labour-origin rows assume each nationality grew like the whole non-Saudi population. They are a floor for 2026, since growth continued in 2025.
- **United Kingdom.** These rows leave out Scotland and Northern Ireland and births since 2021, so they are conservative. Nigeria (+403k net) was not added: the map uses Nigeria's national mix for UK Nigerians (27% Hausa), and a raise would mostly add Hausa. A GBR,NGA override (Yoruba and Igbo) is needed first. It was already deferred because no source gives the split.

## Proposed override

`SAU,ETH`: Tigrayan 0.375, Amhara 0.323, Oromo 0.302. The basis is IOM's Q1 2026 report: returnees from Saudi Arabia went to Tigray 36%, Amhara 31% and Oromia 29% (Addis Standard/AllAfrica, 17 Aug 2026). Ethiopia's national mix (Tigrayan 6%) is far off for this flow. Region is used as a stand-in for ethnicity, and confidence is medium-low.

There were no other clear, citable cases:
- Afghans in Iran already have an IRN,AFG override (Hazara 0.39, Tajik 0.22 and so on).
- I found no citable split for Lao workers in Thailand or Bolivians in Brazil, which are probably more Aymara than Bolivia overall.

## Existing pairs: proposed figures (not written; for the lead)

| Pair | In file | Proposed | Basis |
|---|---|---|---|
| THA,MMR | 2,300,000 | **3,330,000** | Thai MoL valid work permits for Myanmar nationals, Sep 2026 (workers only; dependants and irregulars excluded) |
| PAK,AFG | 1,066,036 | ~1.5M (low) | Pakistan's own Oct 2023 figure was about 4.4M Afghans (1.3M PoR, 0.8M ACC, about 1.7M undocumented). UNHCR–IOM Flash Update (10 Oct 2026) reports 2,094,785 returns since Sep 2023 (1.55M undocumented, 0.74M PoR, 0.17M ACC). That leaves roughly 1.5–2.3M; the conservative end is used. |
| IRN,AFG | 1,554,788 | ~2.3M (low) | The map already shows about 2.25M through IRN's `unk.foreign_unspecified` row. Iran's 2022 headcount registered 2.6M undocumented Afghans, on top of about 0.75M Amayesh holders and passport holders. More than 1.5M returned in 2025. Keep the map near 2.3M. |
| LBY,SDN | 660,319 (UNHCR) | keep | DTM R61 counts 333,207. UNHCR registration is the higher and newer measure for refugees. |
| RUS,UKR | 85,366 | no change proposed | Russian claims (several million "arrivals from Ukraine and Donbas") mix occupied-territory residents, transit and citizenship grants. The map holds 957k Ukrainians from the 2021 census. Not verifiable. |

## Hosts checked with no row needed

- **Dominican Republic.** The map has about 815–860k Haitian-origin people (national_targets 7.1%, ENI-2017). ENI-2017 counts about 0.50M born in Haiti plus about 0.28M DR-born descendants. Mass deportations since late 2024 make a raise wrong.
- **Malaysia.** Indonesians imply about 1.7M, roughly 0.54M documented (KBRI) plus 0.9–1.0M irregular (Antara, citing KBRI and the Indonesian side). BGD, NPL and MMR are already in the migrants and refugees files.
- **Libya.** Egyptians (180k in the DTM) and Nigeriens are already in national_targets.
- **South Korea.** MoJ, end of June 2025: 341,153 Vietnamese, 173,710 Thai and 98,457 Uzbek, with 22.7% of all sojourners short-term. Long-term counts land close to UN DESA 2024 (261k Vietnamese, 200k Thai), which the map already uses.
- **Japan** uses the 2025 census and ISA end-2025 data. **Taiwan** uses MOI Oct 2026 and MoL migrant workers at end-2025. Both are current.
- **USA.** ACS 2020–24 includes most unauthorized migrants. Arrivals in 2023–24 (a shortfall) and departures and removals in 2025–26 (a surplus) roughly cancel. Venezuelans and Haitians are already raised by the refugees file and the post-census rule. No clear shortfall by origin.
- **Spain.** The padrón registers irregular migrants (Funcas' estimate of about 0.84M is derived from it), and the second_generation rows are recent.
- **Italy** uses the 1.1.2025 register. ISMU puts irregular migrants at about 0.3M, but gives no reliable split by origin.
- **Germany** uses Mikrozensus 2025.
- **Côte d'Ivoire.** The map's Burkinabè (Mossi 2.6M) and Malians imply stocks above RGPH 2021 (2.76M or 4.05M Burkinabè, depending on the table).
- **Ghana and Nigeria.** UN DESA stocks are small (Ghana 453k, Nigeria 1.26M) and I found no 2025–26 figures. Not added.
- **Chile, Argentina, Peru, Ecuador and Colombia.** Bolivians, Paraguayans, Peruvians and Haitians in the map match censuses (Argentina 2022, Chile INE/SERMIG 2023). Venezuelan rows already exist.
- **South Africa.** ZWE and MWI rows exist (Census 2022). Mozambicans and Basotho map to native Tsonga and Sotho, so a raise does nothing.
- **Turkey, other origins.** Residence permits for Azerbaijan (97k), Iran (77k), Uzbekistan (72k) and Iraq (54k) are below UN DESA 2024, so not added.

## North Korea (owner's question)

UN DESA 2024 gives 48,195 foreign-born people in North Korea:
- China 29,771
- South Korea 5,574
- Philippines 3,044
- Brazil 2,892
- Indonesia 1,470
- USA 1,068
- others small

These are **foreign-born, not foreigners**, and they are model imputations. The South Korea-born are North Korean citizens born before or around 1950. Most China-born are almost certainly ethnic Koreans (Korean-Chinese returnees and spouses). The Philippines and Brazil entries have no plausible basis.

Foreigners proper are few:
- ethnic-Chinese *hwagyo* with Chinese citizenship: "about 5,000" (a weak, undated estimate; nationalityforall.org). NK News reported in April 2025 that they were returning after COVID.
- diplomats and NGO staff: a few hundred.
- Russians: I found no count of Russian workers or residents in 2025–26. The documented flow runs the other way: 15,000–30,000 North Korean workers in Russia at end-2025 (MSMT report, Sep 2026).

Recommendation: do not give North Korea 30k Han from China's national mix. Either add no PRK row, or a PRK,CHN override that is mostly `eas.korean_people` (no citable split exists), with at most about 5,000 Han. North Korean workers abroad do not show on the map either: Russia already has 111k Koreans, more than 3× any cited figure, and China has 1.7M Chaoxianzu.

## Warnings for the planned UN DESA raise-only floor (modelled countries)

UN DESA 2024 has artefacts and pre-2025 stocks that would override better 2026 data:

- **LBY.** UN DESA's top origins in Libya are Palestine 323k, Somalia 118k, Iraq 77k, Saudi Arabia 40k and Jordan 23k. DTM 2026 counts 7k Palestinians and 1.5k Somalis. Skip Libya, or cap the floor with the DTM rows.
- **IRN.** UN DESA has AFG 3.75M (mid-2024), before the 2025 deportations. The floor would undo the existing 2.3M.
- **TUR.** UN DESA has SYR 3.56M, against 2.25M Syrians under protection in 2026 after returns. The same applies wherever a 2026 refugees row is lower than UN DESA because of returns. **The 2026 row should replace UN DESA, not be maxed with it.**
- **PRK.** See above.

## Other finding

Pakistan: `overlay_second_generation` reports +613k Afghans, yet the map holds only 19,952 Afghan Tajiks (Afghanistan's mix is 36.5% Tajik, so the target is about 390k). A later overlay seems to remove them: `overlay_convert` moves 6.5M people in Pakistan. Worth checking that convert rows with `from_group *` do not overwrite refugee groups.

## Biggest remaining unknowns

1. **Canada's non-permanent residents.** StatCan counted 2.85M on 1 Oct 2025, against about 1.3M at the 2021 census. India was 28.5% of census-day NPRs. This is likely 0.5–0.9M Indians missing, but no citizenship split for NPR stocks was reachable.
2. **India.** Nepalis (open border; estimates of 1–3M, unmeasurable against the Nepali-speaking Gorkha population) and Bangladeshis (no credible official figure; native Bengali swamps any row).
3. **Gulf states other than Saudi Arabia** (UAE, Qatar, Kuwait, Oman, Bahrain). Their 2025–26 labour statistics by nationality were not checked.
4. **Russia.** Ukrainians and residents of occupied territories; North Korean workers.
5. **Irregular migrants by origin** in the EU (Italy and France), the US (2026 Pew/CMS by origin) and South Africa (undocumented Zimbabweans beyond the census), plus Myanmar, Vietnamese and Lao workers in Yunnan and Guangxi.
6. **The Saudi split.** The 1.17 scaling is proportional by assumption.
