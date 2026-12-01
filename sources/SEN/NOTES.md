# SEN: DHS regional adapter

**Source:** Enquête Démographique et de Santé Continue du Sénégal 2023 (SN2023DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file SNGE8RFL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/sen/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/sen/`.

**Why this survey:** Most recent DHS with ethnicity (continuous DHS 2023; 8 codes).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 45 (45 ADM2 units on their own). Respondents: 22,904, located: 22,904. Dots: 187,196.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
SEN dots 187196 unk in survey 2.28 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 19565, 'non_answers': 408888}}
  waf.wolof                        survey  40.89  gridweighted  41.41  built  41.36
  waf.fula                         survey  18.56  gridweighted  19.15  built  19.03
  waf.serer                        survey  15.09  gridweighted  13.88  built  13.90 <<
  waf.toucouleur                   survey  12.37  gridweighted  12.76  built  12.83
  waf.mandinka                     survey   4.72  gridweighted   5.06  built   5.11
  waf.jola                         survey   4.16  gridweighted   3.77  built   3.77
  waf.soninke                      survey   1.25  gridweighted   1.13  built   1.15
  waf.manjak                       survey   1.04  gridweighted   0.99  built   1.00
  mena.bidhan                      survey   0.52  gridweighted   0.50  built   0.51
  waf.balanta                      survey   0.52  gridweighted   0.50  built   0.51
  waf.mancanha                     survey   0.42  gridweighted   0.40  built   0.40
  waf.tenda                        survey   0.36  gridweighted   0.35  built   0.37
max abs diff vs gridweighted 0.11
max abs diff 1.18
```

## Verification

Every department (45) has enough respondents to stand alone. Built shares match the grid-weighted survey within 0.2 points; Serer is 13.9%
against 15.1% of weighted respondents (the grid gives Fatick and Kaolack a smaller share).

