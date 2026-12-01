# NAM: DHS regional adapter

**Source:** Namibia Demographic and Health Survey 2013 (NM2013DHS): women's (IR) and men's (MR) individual recodes, main language spoken at home (s114/sm114); GPS cluster file NMGE61FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/nam/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/nam/`.

**Why this survey:** No Namibian DHS asks ethnicity (v131 is empty in 2006-07 and 2013); Namibia's census also uses home language, so the 2013 home-language question (9 codes) is the proxy (basis: language).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 92 (83 ADM2 units on their own). Respondents: 13,651, located: 13,651. Dots: 30,594.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
NAM dots 30594 unk in survey 6.38 info: {'still_unlabelled_pop': None, 'resolved': {'non_answers': 188118}}
  bnt.ovambo                       survey  56.38  gridweighted  55.70  built  54.18 <<
  bnt.kavango                      survey   9.12  gridweighted   9.92  built  11.07 <<
  bnt.herero                       survey   7.25  gridweighted   7.95  built   7.98
  ksf.damara                       survey   6.24  gridweighted   6.29  built   6.15
  ksf.nama                         survey   5.10  gridweighted   5.14  built   5.02
  mix.coloured                     survey   4.14  gridweighted   4.06  built   4.15
  edn.afrikaner                    survey   3.22  gridweighted   3.16  built   3.20
  bnt.lozi                         survey   2.03  gridweighted   1.66  built   1.79
  mix.baster                       survey   1.84  gridweighted   1.80  built   1.94
  bnt.mafwe                        survey   1.52  gridweighted   1.25  built   1.32
  bnt.subiya                       survey   1.02  gridweighted   0.83  built   0.90
  ksf.san                          survey   0.82  gridweighted   0.95  built   0.92
max abs diff vs gridweighted 1.52
max abs diff 2.2
```

## Verification

Built shares are within 1.5 points of the grid-weighted survey; Kavango gains 1.1 because the "other" languages (mostly Rumanyo and Thimbukushu)
are resolved inside Kavango units. 2011 census home languages for comparison: Oshiwambo 48.9%, Nama/Damara 11.3%, Afrikaans 10.4%,
Otjiherero 8.6%, Rukavango 10.1%, Silozi 4.8%, English 3.4%.

