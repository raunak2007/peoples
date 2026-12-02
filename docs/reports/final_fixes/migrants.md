# Final fixes: territory totals, migrant mixes, Canada, Serbian Roma

No code was edited and nothing was built. Files written:

- `taxonomy/overlays/displacement/region_population_2026.csv`: 9 rows appended
- `taxonomy/diaspora_overrides.csv`: 191 rows appended (13 destination–origin pairs)
- `taxonomy/overlays/minorities_canada.csv`: new file, 407 rows
- `taxonomy/overlays/minorities_srb.csv`: new file, 25 rows

**Lead action needed (two deletions):**
1. Remove the SRB `eeu.roma` rows from `taxonomy/overlays/minorities.csv` (lines 331–355).
   `minorities_srb.csv` replaces them.
2. Remove the two old `KOR,CHN` rows from `taxonomy/diaspora_overrides.csv` (lines 81–82: 0.65 and 0.35).
   The new pair at lines 1034–1035 replaces them. Until then that pair sums to 2. The mix is
   normalised, so the result would be the average of the old and new pairs.

## 1. Territory totals (region_population_2026.csv, admin1_name `*`)

I compared the built totals (`data/stats/*.json`) with World Bank / WPP 2024 for every country.
Where WPP is not the official figure, I looked up the latest census or statistics-office number.

| ISO3 | Built | Official | Date | Source |
|---|---|---|---|---|
| NIU | 1,191 | 1,681 (census night; usual residents 1,689) | 2022-11 | Niue Statistics Office census 2022 |
| WLF | 8,097 | 11,151 (population municipale) | 2023 | INSEE / décret Dec 2023 |
| CXR | 1,243 | 1,692 | 2021 | ABS QuickStats LGA51710 |
| MAF | 25,486 | 31,160 | 1 Jan 2023 | INSEE populations des COM 2023 |
| CYM | 75,159 | 90,577 | Dec 2025 | ESO Labour Force Survey Fall 2025 |
| MHL | 36,914 | 42,418 | 2021 | RMI 2021 census basic tables (SPC) |
| COK | 12,787 | 14,987 (resident) | Dec 2021 | Cook Islands Statistics Office |
| TUV | 9,534 | 10,632 | Dec 2022 | 2022 census, via geo-ref.net (the CSD report was not reached); only 10% below the census |
| PCN | 21 | 35 | 2023 | Government of the Pitcairn Islands |

Not added:
- **FSM.** The 2023 FSM census counted 75,817 (devpolicy.org; FSM Division of Statistics state factsheets).
  The map has 76,348, so it matches. The `final_check` reference (102,843 in 2010; WPP 113k) is out of date.
- **SJM (Svalbard).** The map has 6 people; SSB gives about 2,556 plus 297 in Barentsburg (1 Jan 2025).
  But every WorldPop cell is on Bjørnøya (74.5N 19.0E), so scaling would put about 2,850 people on Bear Island.
  This needs cells added at Longyearbyen (a code or grid fix).
- **Within 10%:** AIA (2024 census preliminary 12,025; the map is above it), ASM (−7%), MNP (−8%), VIR (−3%), MSR (−6%) and KIR.
- **Above the official figure** (outside this task, listed for the lead): ALB +17% (census 2023 2.40M),
  MDA +26% (census 2024 about 2.4M), CUW +19%, TGO +14%, TTO +10%, SYC +8.5%, CCK +18% (ABS 2021: 593).
  A national `*` row would scale them down if wanted.
- SSD/UKR/PSE are war or displacement cases, already handled.

The NIU row uses 1,681, the people present on census night (usual residents present plus visitors). The 1,689
usual-resident figure includes 125 people who were away.

## 2. Diaspora overrides (shares sum to 1 per pair; leaves only)

| Pair | Mix | Basis | Confidence |
|---|---|---|---|
| ETH,ERI | Tigrinya .525, Afar .382, Saho .026, Kunama .025, Bilen .021, Tigre .021 | UNHCR ODP Ethiopia 31 Oct 2026: Afar region 65,455 (Asaita and Berahle, Afar). Alemwach 16,681 (camps.csv split). The other 89,246 of the mid-2026 stock of 171,382 are out of camp (Addis 41,415, Tigray, towns): Tigrinya .85, Saho/Bilen/Tigre .04, Kunama .03 (judgement). | medium-low |
| JPN,VNM; KOR,VNM; TWN,VNM | Kinh (msea.viet) .95; the other .05 is northern minorities by their 2019 census sizes | DOLAB: 158,588 workers sent abroad in 2024, more than 159,000 in 2023. Programme 1719 supported only 5,385 minority workers going abroad in 2021–25, about 1% of the total. No ethnic table of emigrants exists. | low (flagged) |
| KOR,CHN | Korean .706, Han .294 | MOIS 2023 Local Government Foreign Residents survey (1 Nov 2023): 중국(한국계) 532,100 non-citizens plus 101,995 naturalised; 중국 221,405 plus 42,513 naturalised. | high |
| KOR,RUS | Korean .537, rest Russia's own mix | MOIS 2023: 러시아(한국계) 30,104 against 러시아 26,012 | medium-high |
| KOR,UZB / KAZ / KGZ | Korean .307 / .270 / .249, rest the origin country's own mix | MOIS 2023: F-4 overseas Koreans by nationality (23,633 / 11,166 / 2,137) over all nationals (76,920 / 41,361 / 8,579). Lower bound. | medium |
| KOR,USA / CAN | Korean .455 / .558, rest the origin country's own mix | MOIS 2023: F-4 holders 21,829 of 47,985 US nationals; 7,834 of 14,024 Canadian nationals. Lower bound. | medium |
| JPN,CHN | Korean .08, Han .92 | Community estimate of 70–80k Chaoxianzu in Japan (EKW 동포세계신문 2022, cited by Wikipedia), against ISA's 930,428 Chinese nationals at end-2025. Japan does not record ethnicity. | low |

These resolve the deferred audit-5 rows for JPN/KOR/TWN Vietnamese minorities (Hmong, Tai Dam, Tày), JPN Zhuang, and KOR Chinese,
US and CIS nationals. They also partly resolve ETH Tigrinya. The national-target part of the KOR rows is not done.

MOIS source: https://clik.nanet.go.kr/clikr-collection/policyinfo/19/41/2024/CLIKC7877502752015211_attach_4.pdf
(pp. 53–55, 64–65, 75). The MoJ statistics sites (moj.go.kr, immigration.go.kr, data.go.kr) reset connections from here.

Still deferred, because I found no citable split: GUM/MNP/PLW Filipinos by region, MYS–IDN and MYS–PHL, SWE–BIH Bosniak share,
DNK–LKA Tamil share, FRA Kabyle and Soninke, GBR/IRL Nigerians, ITA Chinese (Wenzhou/Fujian), ARE stocks,
ISR foreign workers (CBS 2.41 unreachable), BEL second generation, and Indians in MMR/KEN.

## 3. Canada (minorities_canada.csv)

Comparison of the map with the 2021 census, using census share × map total (39.90M). The census counts the
population in private households, 36,328,480.

| Category | Map | Target | Map / target |
|---|---|---|---|
| South Asian | 2.13M | 2.82M | 76% |
| Chinese | 1.70M | 1.88M | 90% |
| Black | 0.95M | 1.70M | 56% |
| Filipino | 0.75M | 1.05M | 71% |
| Arab | 0.66M | 0.76M | 87% |
| Latin American | 0.24M | 0.64M | 38% |
| Southeast Asian | 0.22M | 0.43M | 52% |
| West Asian | 0.28M | 0.40M | 71% |
| Korean | 0.14M | 0.24M | 58% |
| Japanese | 0.06M | 0.11M | 53% |
| First Nations | 0.91M | 1.15M | 79% |
| Métis | 0.34M | 0.69M | 49% |
| Inuit | 0.05M | 0.08M | 69% |

Method:
- **Census data.** Visible minority (characteristics 1683–1697) and Indigenous identity (1402–1409) were taken
  from the local DA-profile zips (`data/raw/can/*_da.zip`, `unzip -p | grep`), at census-subdivision (CSD) level.
- **Deficit by place.** For each CSD: census count minus the adapter's estimate. The estimate is the ethnic-origin
  responses scaled to DA population, mapped through `sources/CAN/crosswalk.csv`, with "Indian", "Filipino",
  "Pakistani" and similar answers split by `origin_mix`.
- **Places.** CSD deficits are summed to 18 CMAs, each a point at its population-weighted centre with a radius
  that holds about 85% of its population (Ottawa–Gatineau merged), and to the rest of each province (admin1).
- **Leaves.** Each place's deficit is split by that place's own 2021 ethnic-origin mix within the category.
  For example, Black in Montréal is mostly Haitian, and South Asian in Toronto is mixed Punjabi/Gujarati/Tamil.
- **Cited totals.** For each leaf, "Cited total" = map value + its deficit share. Rows under 1,500 people are dropped
  and their people go to the same leaf's other places; leaves with no row left are lost. The rows add 3.29M of the
  3.51M deficit (94%).
- **Donors.** English, Scottish, Irish, French, German, Québécois, French Canadian, Acadian, British n.o.s., Dutch,
  Ukrainian and Polish, plus `*`. The code ignores `*` when other donors are listed.

Caveats:
- **Punjabi total.** Punjabi reaches about 1.29M. 2021 Punjabi origin responses (942k) × 1.098 give about 1.03M.
  This follows the existing `CAN,IND` override, which makes Indians 0.43 Punjabi. Consider lowering that share or
  capping Punjabi.
- **Placement inside a CMA** is in proportion to European donors per unit, not to where the minority lives.
- **Build time.** There are 319 point rows, and each one calls `refine()`, which appends the rows of every unit in
  the circle. Toronto alone has 49 rows. Caching `refine` per (lon, lat, radius) inside `minorities()` would avoid
  growing `c` and the repeated admin1 `sjoin`. The CAN ADM1 file will be downloaded by `_adm1()` on the first run
  (province names checked against gbOpen).

## 4. Serbia Roma (minorities_srb.csv)

The donors were not the main cause. SRB is a tier-4 model whose units are about 68 country-wide homeland ×
urban classes. Admin1 rows assign each class to the one district where its centre falls. So most districts get no
unit, and the rest place Roma across all of Serbia's classes.

The new rows use 25 points, one per district: the district seat, radius 20–35 km. People = Roma counted in the
2022 census by district (RZS 2025, "Roma in the population censuses of Serbia", Table 7.3; sums to 131,936).
"Cited total 600,000" is unchanged (CoE 2012). Donors: the district's majority and main minorities (Hungarian,
Slovak, Romanian, Croat, Bunjevac, Rusyn in Vojvodina; Albanian and Bulgarian in Pčinja; Bulgarian in Pirot;
Vlach in Bor, Zaječar and Braničevo; Bosniak in Raška and Mačva) plus `*`. In each district the wanted number is
about 3.4 × the census count, which is well under 0.9 × donors.
