# BFA: DHS regional adapter

**Source:** Enquête Démographique et de Santé du Burkina Faso 2021 (BF2021DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file BFGE81FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/bfa/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/bfa/`.

**Why this survey:** Most recent standard DHS with ethnicity (15 codes).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 42 (39 ADM2 units on their own). Respondents: 25,378, located: 25,378. Dots: 238,101.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
BFA dots 238101 unk in survey 0 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 142761}}
  waf.mossi                        survey  53.72  gridweighted  50.91  built  50.95 <<
  waf.fula                         survey   6.87  gridweighted   8.23  built   8.24 <<
  waf.gurma                        survey   5.17  gridweighted   7.61  built   7.62 <<
  waf.gurunsi                      survey   5.88  gridweighted   4.61  built   4.62 <<
  waf.bissa                        survey   5.39  gridweighted   4.31  built   4.32 <<
  waf.samo                         survey   3.22  gridweighted   3.38  built   3.40
  waf.bwa                          survey   3.01  gridweighted   3.09  built   3.09
  waf.marka                        survey   2.57  gridweighted   2.71  built   2.70
  waf.senufo                       survey   2.17  gridweighted   2.20  built   2.29
  waf.dagaba                       survey   1.50  gridweighted   2.06  built   2.06
  waf.kurumba                      survey   1.93  gridweighted   2.03  built   2.04
  waf.bobo                         survey   1.72  gridweighted   1.74  built   1.74
max abs diff vs gridweighted 0.09
max abs diff 2.77
```

## Crosswalk

Bobo -> Bobo / Bwa 50/50 by homeland. "Other Burkinabè" -> Samo 25%, Marka 20%, Kurumba 15%, Bwa 10%, Dogon 5%, Songhai 5%, other Gur 10%,
other Mande 10% (approximate; homelands place them). ECOWAS/other nationalities -> unk.foreign_unspecified.

## Differences from the survey report

Built shares match the grid-weighted survey within 0.1 points. Against the survey's weights Mossi is 51% vs 54%, Gurma +2.4 and Fulani +1.4:
the grid has more people in the Est and Sahel than the 2021 weighted sample (where insecurity cut fieldwork).

