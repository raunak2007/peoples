# LBR: DHS regional adapter

**Source:** Liberia Demographic and Health Survey 2013 (LB2013DHS): women's (IR) and men's (MR) individual recodes, ethnicity ('dialect') v131/mv131; GPS cluster file LBGE6AFL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/lbr/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/lbr/`.

**Why this survey:** The 2019-20 DHS left v131 empty ('NA - ethnicity'); the 2013 DHS records the 16 Liberian tribes (labelled 'dialect'). The 2019-20 native-language variable (v045c) would be a more recent proxy.

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 61 (47 ADM2 units on their own). Respondents: 13,356, located: 13,356. Dots: 56,711.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
LBR dots 56711 unk in survey 6.46 info: {'still_unlabelled_pop': None, 'resolved': {'non_answers': 334724}}
  waf.kpelle                       survey  26.28  gridweighted  23.34  built  23.09 <<
  waf.bassa                        survey  12.14  gridweighted  12.41  built  12.49
  waf.grebo                        survey   8.36  gridweighted   9.48  built   9.46 <<
  waf.mano                         survey   7.92  gridweighted   7.15  built   7.02
  waf.dan                          survey   7.83  gridweighted   7.79  built   7.61
  waf.kru                          survey   6.82  gridweighted   6.76  built   6.94
  waf.loma                         survey   5.04  gridweighted   5.43  built   5.48
  waf.krahn                        survey   3.42  gridweighted   5.29  built   5.23 <<
  waf.vai                          survey   4.83  gridweighted   4.81  built   4.91
  waf.kissi                        survey   4.37  gridweighted   4.60  built   4.61
  waf.gola                         survey   3.72  gridweighted   3.76  built   3.73
  waf.malinke                      survey   3.32  gridweighted   3.10  built   3.26
max abs diff vs gridweighted 0.26
max abs diff 3.19
```

## Verification

Built shares match the grid-weighted survey within 0.3 points. Against the survey's weights Kpelle is 23.1% vs 26.3% and Krahn 5.2% vs 3.4% (the grid
gives the south-east more weight). 2008 census for comparison: Kpelle 20.3%, Bassa 13.4%, Grebo 10.0%, Gio 8.0%, Mano 7.9%, Kru 6.0%.

