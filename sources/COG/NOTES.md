# COG: DHS regional adapter

**Source:** Enquête Démographique et de Santé du Congo 2011-12 (CG2011DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131, by department (no GPS). Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/cog/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/cog/`.

**Why this survey:** The 2011-12 DHS is the latest DHS of the Republic of the Congo; the project is approved for survey data only (no GPS), so the 12 departments are the units.

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- No GPS file: respondents assigned to the survey region (v024), mapped by name to geoBoundaries ADM1 units.
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 12 (0 ADM2 units on their own). Respondents: 15,959. Dots: 64,118.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
COG dots 64118 unk in survey 0.39 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 601332, 'non_answers': 24729}}
  bnt.kongo                        survey  40.81  gridweighted  36.62  built  37.38 <<
  bnt.teke                         survey  13.45  gridweighted  14.26  built  14.27
  bnt.mbochi                       survey   9.16  gridweighted  10.65  built  10.67 <<
  unk.foreign_unspecified          survey   8.70  gridweighted   9.42  built   9.38
  bnt.vili                         survey   5.44  gridweighted   4.88  built   4.90
  bnt.beembe                       survey   5.44  gridweighted   4.88  built   4.89
  bnt.other_northwest              survey   3.77  gridweighted   4.96  built   4.95 <<
  bnt.punu                         survey   4.10  gridweighted   3.80  built   3.80
  bnt.yombe                        survey   2.72  gridweighted   2.44  built   2.44
  bnt.kuyu                         survey   2.29  gridweighted   2.66  built   2.67
  bnt.obamba                       survey   1.06  gridweighted   1.29  built   1.29
  waf.other_adamawa_ubangi         survey   0.85  gridweighted   1.18  built   1.17
max abs diff vs gridweighted 1.04
max abs diff 3.44
```

## Verification

Built shares match the grid-weighted survey within about 1 point (Kongo +0.8 after unknown answers are resolved inside departments). Against the
survey's own weights Kongo is 37% vs 41% and the north (Mbochi, Sangha) gains, because the grid gives Pool, Bouenza and Pointe-Noire relatively less.

