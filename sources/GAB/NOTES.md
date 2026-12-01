# GAB: DHS regional adapter

**Source:** Enquête Démographique et de Santé du Gabon 2019-21 (GA2019DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131 and nationality s123/sm123; GPS cluster file GAGE71FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/gab/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/gab/`.

**Why this survey:** Most recent standard DHS with ethnicity (9 ethnic families).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 37 (31 ADM2 units on their own). Respondents: 17,937, located: 17,937. Dots: 25,648.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
GAB dots 25648 unk in survey 12.6 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 333973, 'non_answers': 368639}}
  bnt.fang                         survey  27.12  gridweighted  27.51  built  29.56 <<
  unk.foreign_unspecified          survey  18.36  gridweighted  15.20  built  13.02 <<
  bnt.punu                         survey  12.96  gridweighted  12.27  built  12.48
  bnt.nzebi                        survey  10.83  gridweighted  11.75  built  12.39 <<
  bnt.eshira                       survey   8.25  gridweighted   7.81  built   7.91
  bnt.obamba                       survey   4.34  gridweighted   5.92  built   7.00 <<
  bnt.myene                        survey   5.13  gridweighted   4.05  built   4.04 <<
  bnt.other_northwest              survey   3.85  gridweighted   4.40  built   5.12 <<
  bnt.kota                         survey   2.92  gridweighted   3.71  built   3.80
  bnt.teke                         survey   1.86  gridweighted   2.54  built   3.36 <<
  bnt.kele                         survey   1.95  gridweighted   2.47  built   2.57
  bnt.vili                         survey   2.36  gridweighted   2.23  built   2.28
max abs diff vs gridweighted 2.18
max abs diff 5.34
```

## Verification

Leaf-level built shares are within about 2 points of the grid-weighted survey: the 12.6% "other" answers are resolved inside each unit (they are
concentrated in Libreville and Port-Gentil), which raises Fang, Nzebi and Obamba relative to the even spread assumed in the table.



## Audit 5 (1 Dec 2026)

- Survey code 6 (Okande-Tsogho, 1.7%) now maps to the proposed leaf `bnt.tsogho` (was `bnt.other_northwest`).
  Afrobarometer R9/R10 give 4.1-5.1% Tsogho among adult citizens; the survey code total is kept.
- Fang 29.5% vs 23.5% and foreigners 9.4% vs 16.2% (survey report) come from grid re-weighting and from how
  'not asked' (foreign) respondents are resolved; both need code changes (taxonomy/proposed/africa_notes.md).
