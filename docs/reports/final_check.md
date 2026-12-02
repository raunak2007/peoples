# Final regression check (2026-12-02)

Scope: `docs/compositions.csv` (HEAD `ac4baf5`) and `data/stats/<ISO3>.json`, checked against
`docs/known_issues.md`, DECISIONS D-038..D-043, `docs/reports/audit_5/*_resolution.csv` and
`taxonomy/overlays/**`. No files changed except this report, and nothing was rebuilt. Only
problems are listed. Items that `known_issues.md` already lists, or that a decision makes
deliberate, are left out (for example LAPOP white shares, CoE Roma estimates and displacement totals).

**No blockers found.** 2 should-fix, 7 minor.

## Should-fix

### 1. Puerto Rico: White Puerto Rican is 29.2%; the census says 17.1%
- `PRI edn.white_pri` 946,768 (29.22%), and `mix.puerto_rican` 1,982,192 (61.17%).
  `taxonomy/overlays/latam_selfid.csv` PRI white_share 0.1706 (2020 Census P1 White alone).
  `sources/PRI/NOTES.md` expects `edn.white_pri` at **15.81%**.
- History: in the audit-4 build (`4d8820f`) the white share was 16.5% (then `seu.spanish`).
  Since D-040 (`7a997c9`) it has been 30.0%, and it is still 29.2% in this build.
- Likely cause: the white split runs twice. `sources/PRI/adapter.py` already moves the tract
  White-alone share (P1−P2) of Puerto Rican-origin people to `edn.white_pri` (15.8%). The D-040/D-041
  White-Hispanic step (`WHITE|Puerto Rican → edn.white_pri` in `sources/PRI/crosswalk.csv`)
  then applies the same tract share again to the Puerto Rican rows that are left:
  15.8% + about 0.17 × 79.6% ≈ 29.3%, which matches the build.
- Impact: about 400k people shown as White who should be Puerto Rican (mixed). That is 12 points
  off the census figure, which the project's own source file cites.

### 2. Jordan: 1.54M Syrians (13.3%), the 2015 share carried into 2026
- `JOR mena.syrian` 1537679 (13.29%). The source is `sources/JOR/national_targets.csv`
  `mena.syrian,0.132769` (2015 census: 1,265,514 Syrian nationals), applied to the 2025 grid.
- `refugees_by_country_2026.csv` JOR,SYR = 370,179 (UNHCR mid-2026). D-043 says groups are placed
  "where they live in 2026", and Lebanon and Turkey were lowered for returns since Dec 2024.
  Jordan was not lowered. The refugee overlay only raises counts, so it cannot correct this.
- Likely overstatement: about 0.3–0.6M (Jordan's government figure was about 1.3M before the returns).
  Fix: set the share to a 2026 figure in national_targets.csv.

## Minor

### 3. Serbia: Roma are at 60% of the cited count
- `minorities.csv` SRB `eeu.roma`: cited total 600,000. Rows sum to 451,653 to add, with `donors = eeu.serb`.
  In `data/stats/SRB.json`, `overlay_minorities` added only **213,127**, so Roma total 361,423 (5.4%).
- Likely cause: the donor cap in `minorities()`, `min(want, 0.9 × donors)`, per place. The cited
  districts include areas where Serbs are not the majority (Pčinja/Preševo, parts of Vojvodina).
  Hungarian and Albanian should be added as donors there, as for ROU.

### 4. Italy: Ladins are at 30% of the cited count
- `minorities.csv` ITA `seu.ladin` cites 21,300 (Val Gardena, Val Badia, Bolzano/Bruneck) with
  `donors = seu.italian_people`. The build has **6,390**.
- Likely cause: almost no Italians live in those valleys to take people from. Their German-speaking
  population is `nwe.south_tyrolean`. Add `nwe.south_tyrolean` as a donor.

### 5. Turkey: Syrian Arabs and Alawites are about 0.5M above the 2026 stock
- `TUR mena.syrian` 2,379k + `mena.syrian_alawite` 209k = 2.59M. Refugee stock TUR,SYR is
  2,251,509 (mid-2026, "~0.6M+ returned"). Syria's own mix gives about 85% Arab+Alawite, which is about 1.9M.
- Likely cause: `sources/TUR/national_targets.csv` `mena.syrian 0.025782` already holds 2.48M
  (`overlay_second_generation.before` = 2,481,153), and the overlay can only raise.

### 6. Ethiopia: Eritrean refugees are shown as Afar
- ETH,ERI stock 171,382. Because camps exist for that origin, the overlay uses the camps' mix
  (`second_generation()` camp_mix). That mix is 65,450 in Afar camps and 16,680 Tigrinya/Kunama/Saho,
  so 80% of the target becomes `horn.afar`. Afar is native at ≥3× the target, so that part is dropped.
- Result: `ETH horn.tigrinya` 29.9k against roughly 120k+ expected. Shire-area and urban
  Eritreans are mostly Tigrinya. Fix: use the origin mix for the people outside the listed camps.

### 7. Small territories: totals below census (WorldPop grid totals used)
| ISO3 | Map total | Reference | Off |
|---|---|---|---|
| NIU | 1,191 (915 in compositions.csv) | 1,689 (census 2022; NOTES cite 1,564) | −24% to −46% |
| FSM | 76,363 | 102,843 (census 2010), WPP ~113k | −26% to −33% |
| WLF | 8,097 | 11,558 (census 2018, cited in sources/WLF) | −30% |
| CXR | 1,243 | 1,692 (ABS 2021, cited in the CXR fix) | −27% |
| MAF | 25,486 | ~32,000 (INSEE 2022) | −20% |
| CYM | 75,159 | ~85–89k (ESO 2024–25) | about −13% to −16% |

Cause: `grid_pop` is the WorldPop constrained total, and these islands are under-built in it.
No other country is more than 15% off its expected 2025–26 population. The world total is
8.193B (UN WPP 2025 is about 8.23B). SSD (+14%), UKR, SDN and LBN match
`region_population_2026.csv`.

### 8. `compositions.csv` leaves out rows under 100 people, but shares still use the full total
`scripts/export_compositions.py` skips groups with `v < 100` but divides by the full total. In 25 countries
the shares sum to less than 100%: NIU 76.6%, CCK 81.5%, SXM 93.8%, ABW 97.6%, CXR 95.9%, LIE 95.9% …
Reviewers summing `people` get the wrong total (NIU 915 against 1,194 built). Fix: state this in
the file header or known_issues, or add an "other (<100)" row.

### 9. Christmas and Cocos Islands: shares drift from the audit-5 fix targets
- CXR fix: "Chinese 0.26, Malay 0.25, European 0.40". The build has `eas.han.unspecified` 35.1% and Malay 25.7%.
- CCK fix: "Cocos Malay ~63%, European ~33%". The build has Malay 42.3% + Javanese 13.2% = 55.5%, English 39.2%.
- Tiny populations, so the gaps come from rounding to whole dots and the 100-people cut. Cosmetic.

## Checks that found nothing to report
- **Leaves:** every `group_id` in compositions.csv and every key in `data/stats/*.json` `people`
  is a leaf in `taxonomy/groups.yaml`, and names match. No negative counts, no share above 100%, no `unk.*` above 2%.
- **Jews:** all 105 countries in `jewish_countries.csv` match the core figure within 3% (the
  world total is 15,981,894 against 15,981,893). The Ashkenazi/Sephardi/Mizrahi splits are within 3 points of the
  cited shares. ISR 6.68M and PSE 0.72M follow CBS, as D-043 says.
- **White Latin Americans:** MEX 10.0%, GTM 3.6%, SLV 12.6%, HND 7.7%, COL 28%, PRY 19–21% and the
  others are on target. The only outlier is PRI (item 1).
- **Refugee flows:** all 158 host–origin pairs are real 2026 flows. Rohingya in BGD are 1.22M
  (camps 1.16M, stock 1.20M), with no double count. Ukrainians in POL (1.02M) and Venezuelans in
  COL (2.64M against 2.84M) are plausible.
- **Audit 5 "fixed" rows:** all 726 rows were checked by machine against the current shares. All 73 rows whose
  note states "x → y%" now show y. The 5 apparent mismatches (DEU/NLD `mena.arab_tur`,
  ESP `afd.afro_venezuelan`, ITA Greek/Aromanian) refer to origin-mix shares, not country shares.
  About 45 further rows were checked by hand across all six regions (ABW, ARG, BOL, BMU, DOM, DMA, GUY, KNA,
  LCA, NIC, PER 2025 census, SPM, TCA, VCT, VIR, BRN, COK, HKG, KHM, LAO, MAC, MMR, NIU, NRU, PLW,
  PYF, TLS, TWN, BGD CHT peoples, LKA, MDV, NPL, GHA Akan, KEN Mijikenda, TGO, ZMB, GIB, MCO, XKX,
  AZE, GEO, EGY, MAR). The only mismatches are those in item 9.
- **20 most populous countries:** no top-5 group is more than 5 points off the census or CIA reference (IND, CHN,
  USA, IDN, PAK, NGA, BRA, BGD, RUS, ETH, MEX, JPN, EGY, PHL, COD, VNM, IRN, TUR, DEU, THA).

Working files (in the scratchpad, not part of the repo): fixed_check.csv, claims.csv, sg.csv.
