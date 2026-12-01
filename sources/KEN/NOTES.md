# KEN: DHS regional adapter

**Source:** Kenya Demographic and Health Survey 2022 (KE2022DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file KEGE8AFL. National totals: 2019 Kenya Population and Housing Census, Vol. IV Table 2.31. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/ken/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/ken/`.

**Why this survey:** Most recent standard DHS with ethnicity (12 named groups + other); the 2025 interim DHS was not used (reduced sample).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; IPF to the national census totals per survey category (the 2019 KPHC national ethnic totals (KNBS Vol. IV Table 2.31; see census_detail.csv and national_targets.csv)); codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 275 (262 ADM2 units on their own). Respondents: 46,609, located: 46,609. Dots: 569,867.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares (census targets for the census-fitted categories); "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
KEN dots 569867 unk in survey 0 info: {'still_unlabelled_pop': None, 'resolved': {'origin:sas.indian_unspecified': 57351, 'origin:bnt.tanzanian_unspecified': 54025, 'origin:bnt.ugandan_unspecified': 115678, 'origin:nsa.south_sudanese_unspecified': 75816}}
  bnt.kikuyu                       survey  17.24  gridweighted  16.37  built  17.24
  bnt.luhya.unspecified            survey  14.44  gridweighted  14.93  built  14.44
  nsa.luo                          survey  10.72  gridweighted  11.07  built  10.72
  bnt.kamba                        survey   9.87  gridweighted  10.32  built   9.87
  horn.somali                      survey   5.88  gridweighted   5.97  built   5.89
  bnt.gusii                        survey   5.72  gridweighted   5.60  built   5.72
  bnt.mijikenda.unspecified        survey   5.27  gridweighted   5.16  built   5.27
  nsa.kalenjin.unspecified         survey   4.54  gridweighted   4.32  built   4.54
  bnt.meru                         survey   4.18  gridweighted   4.23  built   4.18
  nsa.kalenjin.kipsigis            survey   4.03  gridweighted   3.85  built   4.03
  nsa.maasai                       survey   2.52  gridweighted   2.71  built   2.52
  nsa.turkana                      survey   2.15  gridweighted   2.21  built   2.16
max abs diff vs gridweighted 0.87
max abs diff 0.2
```

## Census fit

national_targets.csv (2019 census, kept from the Tier 4 setup) gives national shares by leaf. They are summed to the survey's
categories (e.g. all Kalenjin sub-groups and Ogiek -> "kalenjin"; Turkana, Samburu, Teso, ... -> "other"), the unit x category
matrix is fitted to them with IPF (unit totals fixed), and each category is then split into its census leaves with census
proportions (IPF again, so national leaf totals match the census) placed by home counties. The census remainder (0.6%: Kenyan
Americans, Wayyu, not stated) is spread proportionally. Census leaves left out (tiny): Banyarwanda, Barundi, Makonde, Somali Bantu,
El Molo, Konso, other Cushitic, white Africans.

This adapter takes precedence over national_targets.csv (which the Tier 4 model used before).
Built shares match the census within 0.2 points for every leaf.

