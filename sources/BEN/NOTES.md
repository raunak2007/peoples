# BEN: DHS regional adapter

**Source:** Enquête Démographique et de Santé au Bénin 2017-18 (BJ2017DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file BJGE71FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/ben/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/ben/`.

**Why this survey:** Most recent standard DHS with ethnicity; it records the census's 8 ethnic families ('X et apparentés').

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 75 (70 ADM2 units on their own). Respondents: 23,523, located: 22,894. Dots: 146,353.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
BEN dots 146353 unk in survey 3.11 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 205823, 'non_answers': 367340}}
  waf.fon                          survey  22.86  gridweighted  26.49  built  25.98 <<
  waf.yoruba                       survey  11.31  gridweighted  10.66  built  10.65
  waf.bariba                       survey  10.66  gridweighted   9.99  built  10.02
  waf.adja                         survey  10.36  gridweighted   9.02  built   8.86 <<
  waf.fula                         survey   7.85  gridweighted   6.78  built   7.06
  waf.gun                          survey   5.71  gridweighted   6.62  built   6.52
  waf.dendi                        survey   5.38  gridweighted   4.17  built   4.49
  waf.betammaribe                  survey   4.59  gridweighted   4.35  built   4.49
  waf.aizo                         survey   3.81  gridweighted   4.42  built   4.34
  waf.mahi                         survey   3.81  gridweighted   4.42  built   4.33
  waf.other_kwa                    survey   3.98  gridweighted   4.01  built   3.92
  waf.yom_lokpa                    survey   3.66  gridweighted   3.22  built   3.52
max abs diff vs gridweighted 0.51
max abs diff 3.12
```

## Verification

Built shares match the grid-weighted survey within 0.5 points at leaf level (the leaf-level reference uses the crosswalk's national split, the build
localises it). Against the survey's own weights, the Fon family gains about 3 points (the grid gives Atlantique, Littoral and Zou more weight).
2013 census families for comparison: Fon et apparentés 38.4%, Adja 15.1%, Yoruba 12.0%, Bariba 9.6%, Peulh 8.6%, Otamari 6.1%, Yoa-Lokpa 4.3%, Dendi 2.9%.

