# NER: DHS regional adapter

**Source:** Enquête Démographique et de Santé et à Indicateurs Multiples du Niger 2006 (NI2006DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131, by survey region (no GPS file). Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/ner/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/ner/`.

**Why this survey:** The 2012 DHS and the 2021 MIS have no ethnicity (v131 'NA'); the 2006 DHS is the latest with it. It has no GPS file, so its 8 regions are the units.

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- No GPS file: respondents assigned to the survey region (v024), mapped by name to geoBoundaries ADM1 units.
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 8 (0 ADM2 units on their own). Respondents: 12,770. Dots: 274,708.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
NER dots 274708 unk in survey 0.82 info: {'still_unlabelled_pop': None, 'resolved': {'non_answers': 150111}}
  waf.hausa                        survey  54.03  gridweighted  54.40  built  54.28
  waf.zarma                        survey  17.96  gridweighted  16.31  built  16.44 <<
  mena.tuareg                      survey  10.40  gridweighted  10.63  built  10.63
  waf.fula                         survey   6.80  gridweighted   7.00  built   7.00
  nsa.kanuri                       survey   5.99  gridweighted   6.95  built   6.93
  waf.songhai_people               survey   3.17  gridweighted   2.88  built   2.90
  waf.gurma                        survey   0.79  gridweighted   0.84  built   0.85
  nsa.toubou                       survey   0.42  gridweighted   0.50  built   0.50
  mena.chadian_arab                survey   0.44  gridweighted   0.48  built   0.48
max abs diff vs gridweighted 0.13
max abs diff 1.52
```

## Crosswalk

Djerma/Songhai is split 85/15 between waf.zarma and waf.songhai_people (approximate; Songhai restricted to Tillabéri and Niamey).
Arab -> mena.chadian_arab; Touareg -> mena.tuareg; Kanouri (incl. Manga) -> nsa.kanuri; code 99 (missing) dropped.

## Verification

Built shares match the grid-weighted survey within 0.2 points. Zarma is 16.4% against 18.0% of weighted respondents because the grid
gives Dosso, Tillabéri and Niamey a smaller share than the 2006 frame.

