# MWI: DHS regional adapter

**Source:** Malawi Demographic and Health Survey 2024 (MW2024DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file MWGE81FL. National totals: 2018 Malawi Population and Housing Census Main Report, Table 3.5. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/mwi/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/mwi/`.

**Why this survey:** Most recent standard DHS with ethnicity (13 codes).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; IPF to the national census totals per survey category (the 2018 PHC national tribe totals (NSO Main Report Table 3.5; national_targets.csv)); codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 118 (108 ADM2 units on their own). Respondents: 29,432, located: 29,432. Dots: 219,385.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares (census targets for the census-fitted categories); "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
MWI dots 219385 unk in survey 0.33 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 50273, 'non_answers': 73147}}
  bnt.chewa                        survey  34.51  gridweighted  33.53  built  34.46
  bnt.lomwe                        survey  18.93  gridweighted  19.44  built  18.92
  bnt.yao                          survey  13.31  gridweighted  12.96  built  13.29
  bnt.ngoni                        survey  10.43  gridweighted  10.69  built  10.42
  bnt.tumbuka                      survey   9.26  gridweighted   9.48  built   9.24
  bnt.sena                         survey   3.84  gridweighted   3.83  built   3.92
  bnt.manganja                     survey   3.21  gridweighted   3.91  built   3.26
  bnt.nyanja                       survey   1.85  gridweighted   1.80  built   1.85
  bnt.tonga_malawi                 survey   1.78  gridweighted   1.57  built   1.78
  bnt.ngonde                       survey   1.00  gridweighted   1.23  built   1.00
  bnt.ndali                        survey   0.72  gridweighted   0.63  built   0.72
  bnt.lambya                       survey   0.61  gridweighted   0.49  built   0.61
max abs diff vs gridweighted 0.93
max abs diff 0.07
```

## Census fit

national_targets.csv (2018 census) is summed to the survey's codes (Chewa + Nyanja -> "chewa"; Sukwa -> "other Malawian"); the unit x
code matrix is fitted to these totals with IPF (unit totals fixed). Codes the census does not list (Ndali, other countries, don't know)
share the census remainder (1.2%) in proportion to their survey shares. Built shares match the census within 0.1 point except Sukwa
(0.33% vs 0.54%). This adapter takes precedence over national_targets.csv.

