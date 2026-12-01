# MLI: DHS regional adapter

**Source:** Enquête Démographique et de Santé du Mali 2023-24 (ML2023DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file MLGE8AFL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/mli/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/mli/`.

**Why this survey:** Most recent standard DHS with ethnicity (16 codes).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 44 (38 ADM2 units on their own). Respondents: 28,183, located: 28,183. Dots: 248,383.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
MLI dots 248383 unk in survey 1.81 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 246700, 'non_answers': 455407}}
  waf.bambara                      survey  31.65  gridweighted  28.90  built  28.90 <<
  waf.fula                         survey  13.16  gridweighted  14.17  built  14.29 <<
  waf.malinke                      survey  10.77  gridweighted   8.93  built   9.00 <<
  waf.soninke                      survey   8.11  gridweighted   7.90  built   7.89
  waf.dogon                        survey   7.36  gridweighted   4.78  built   4.79 <<
  waf.songhai_people               survey   4.21  gridweighted   6.94  built   6.88 <<
  waf.senufo                       survey   5.58  gridweighted   5.57  built   5.69
  mena.tuareg                      survey   2.52  gridweighted   5.67  built   5.60 <<
  waf.minyanka                     survey   5.58  gridweighted   5.57  built   5.60
  waf.bozo                         survey   3.16  gridweighted   4.18  built   4.21 <<
  waf.marka                        survey   2.70  gridweighted   2.63  built   2.66
  waf.bwa                          survey   1.74  gridweighted   1.14  built   1.16
max abs diff vs gridweighted 0.13
max abs diff 3.09
```

## Crosswalk

Sarakolé/Soninké/Marka -> Soninke 75% / Marka-Dafing 25%; Sénoufo/Minianka -> 50/50; Bobo -> Bwa 70% / Bobo 30% (approximate,
placed by homeland). Touareg/Bella -> mena.tuareg; Arabe/Maure -> mena.bidhan. ECOWAS, other African and other nationalities ->
unk.foreign_unspecified (UN DESA migrant mix).

## Differences from the survey report

Built shares match the grid-weighted survey within 0.2 points. Against the survey's own weights the north gains (Tuareg 5.6% vs 2.5%,
Songhai 6.9% vs 4.2%, Bozo 4.2% vs 3.2%) and Bambara, Dogon and Malinke lose 2-3 points: the grid has more people in Tombouctou, Gao
and Mopti than the survey's weighted sample (which reflects where fieldwork was possible).

