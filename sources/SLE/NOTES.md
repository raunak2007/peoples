# SLE: DHS regional adapter

**Source:** Sierra Leone Demographic and Health Survey 2019 (SL2019DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file SLGE7AFL. National totals: 2015 PHC Thematic Report on Population Structure, Table 5.2. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/sle/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/sle/`.

**Why this survey:** Most recent standard DHS with ethnicity (12 codes).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; IPF to the national census totals per survey category (the 2015 PHC national ethnic shares (Stats SL thematic report Table 5.2, printed percentages; national_targets.csv)); codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 103 (90 ADM2 units on their own). Respondents: 22,771, located: 21,986. Dots: 87,298.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares (census targets for the census-fitted categories); "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
SLE dots 87298 unk in survey 0 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 78580}}
  waf.mende                        survey  31.90  gridweighted  37.78  built  31.91
  waf.temne                        survey  31.40  gridweighted  29.96  built  31.40
  waf.limba                        survey   8.40  gridweighted   7.24  built   8.40
  waf.kono                         survey   5.10  gridweighted   5.69  built   5.10
  waf.kuranko                      survey   4.40  gridweighted   3.61  built   4.41
  waf.fula                         survey   3.80  gridweighted   3.18  built   4.05
  waf.susu                         survey   2.90  gridweighted   2.41  built   3.01
  waf.kissi                        survey   2.52  gridweighted   2.10  built   2.56
  waf.malinke                      survey   2.30  gridweighted   2.56  built   2.51
  waf.loko                         survey   2.30  gridweighted   1.64  built   2.29
  waf.sherbro                      survey   1.90  gridweighted   2.12  built   1.90
  afd.krio                         survey   1.30  gridweighted   0.66  built   1.30
max abs diff vs gridweighted 5.87
max abs diff 0.25
```

## Census fit

national_targets.csv (2015 census, printed percentages) is summed to the survey's codes (Susu, Kissi, Yalunka, Krim -> "other Sierra Leone"); the
unit x code matrix is fitted with IPF (unit totals fixed). "Other foreign" takes the census remainder (0.9%). Built shares match the census within
0.25 points. The survey's grid-weighted Mende share (37.8%) is well above the census's 31.9%: the fit moves people from Mende to the other
groups within every unit. This adapter takes precedence over national_targets.csv.

