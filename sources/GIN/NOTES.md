# GIN: DHS regional adapter

**Source:** Enquête Démographique et de Santé de Guinée 2024-25 (GN2024DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file GNGE8AFL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/gin/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/gin/`.

**Why this survey:** Most recent standard DHS with ethnicity (8 codes).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 34 (34 ADM2 units on their own). Respondents: 14,566, located: 14,566. Dots: 149,255.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
GIN dots 149255 unk in survey 0 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 76449}}
  waf.fula                         survey  33.42  gridweighted  34.92  built  34.96 <<
  waf.malinke                      survey  27.24  gridweighted  29.95  built  29.99 <<
  waf.susu                         survey  18.91  gridweighted  17.60  built  17.60 <<
  waf.kpelle                       survey   5.67  gridweighted   4.60  built   4.60 <<
  waf.kissi                        survey   5.60  gridweighted   3.88  built   3.88 <<
  waf.loma                         survey   1.81  gridweighted   1.67  built   1.66
  waf.jalonke                      survey   1.36  gridweighted   1.38  built   1.37
  waf.other_atlantic               survey   1.02  gridweighted   1.03  built   1.03
  waf.other_mande                  survey   1.02  gridweighted   1.03  built   1.03
  waf.baga                         survey   1.02  gridweighted   1.03  built   1.03
  waf.mano                         survey   1.02  gridweighted   1.03  built   1.03
  waf.kono                         survey   0.68  gridweighted   0.69  built   0.69
max abs diff vs gridweighted 0.07
max abs diff 2.75
```

## Crosswalk

Toma -> waf.loma; Guerzé -> waf.kpelle; "other ethnicity" -> Yalunka 20%, Baga 15%, other Atlantic 15%, Mano 15%, other Mande 15%, Kono 10%,
Nalu 5%, Tenda 5% (approximate; each restricted to its regions).

## Differences from the survey report

Built shares match the grid-weighted survey within 0.1 point. Against the survey's weights, Malinke (+2.7) and Fula (+1.5) gain and Kissi
(-1.7), Kpelle (-1.1) and Susu (-1.3) lose: the grid gives Haute Guinée and Moyenne Guinée more and Guinée Forestière less weight.

