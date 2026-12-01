# GMB: DHS regional adapter

**Source:** The Gambia Demographic and Health Survey 2019-20 (GM2019DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file GMGE81FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/gmb/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/gmb/`.

**Why this survey:** Most recent standard DHS with ethnicity (11 codes).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 42 (36 ADM2 units on their own). Respondents: 16,501, located: 16,501. Dots: 27,916.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
GMB dots 27916 unk in survey 0.92 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 282937, 'non_answers': 30834}}
  waf.mandinka                     survey  33.59  gridweighted  31.92  built  32.47 <<
  waf.fula                         survey  18.38  gridweighted  20.24  built  22.46 <<
  waf.wolof                        survey  13.08  gridweighted  11.71  built  14.35 <<
  waf.jola                         survey  11.09  gridweighted  12.00  built  12.36 <<
  unk.foreign_unspecified          survey  10.04  gridweighted  10.25  built  10.14
  waf.soninke                      survey   7.21  gridweighted   7.49  built   7.57
  waf.serer                        survey   3.53  gridweighted   3.41  built   4.34
  waf.bambara                      survey   1.34  gridweighted   1.45  built   1.60
  waf.manjak                       survey   1.27  gridweighted   1.16  built   1.33
  waf.toucouleur                   survey   0.00  gridweighted   0.00  built   0.83
  waf.malinke                      survey   0.00  gridweighted   0.00  built   0.72
  afd.krio                         survey   0.49  gridweighted   0.36  built   0.38
max abs diff vs gridweighted 2.64
max abs diff 4.09
```

## Verification

The Gambian groups match the grid-weighted survey within about 0.6 points before the foreign tenth is resolved; after it, Fula (+2.2), Wolof (+2.6)
and Serer (+0.9) gain from Senegalese and Guinean migrants.

