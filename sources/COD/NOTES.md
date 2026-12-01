# COD: DHS regional adapter

**Source:** Enquête Démographique et de Santé RDC 2013-2014 (EDS-RDC II, CD2013DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file CDGE61FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/cod/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/cod/`.

**Why this survey:** The 2023-24 DHS dropped the ethnicity question (v131 not asked); the 2013-14 DHS is the latest with it. It records only 9 broad ethnic clusters (e.g. 'Kasai, Katanga, Tanganika').

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 105 (81 ADM2 units on their own). Respondents: 27,468, located: 25,364. Dots: 1,110,295.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
COD dots 1110295 unk in survey 0.03 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 466686, 'non_answers': 17772}}
  bnt.kongo                        survey   8.56  gridweighted   9.37  built   9.38
  bnt.luba_kasai                   survey   8.24  gridweighted   8.79  built   8.79
  bnt.mongo                        survey   7.55  gridweighted   5.78  built   5.78 <<
  bnt.nande                        survey   4.64  gridweighted   4.53  built   4.53
  bnt.luba_katanga                 survey   3.75  gridweighted   4.00  built   4.00
  bnt.yaka                         survey   3.91  gridweighted   3.47  built   3.47
  bnt.lulua                        survey   3.00  gridweighted   3.20  built   3.20
  waf.ngbaka                       survey   2.82  gridweighted   2.63  built   2.64
  bnt.ngombe                       survey   2.82  gridweighted   2.63  built   2.63
  bnt.banyarwanda                  survey   2.71  gridweighted   2.64  built   2.76
  bnt.shi                          survey   2.71  gridweighted   2.64  built   2.64
  bnt.other_kongo_mbundu           survey   2.67  gridweighted   2.36  built   2.36
max abs diff vs gridweighted 0.12
max abs diff 1.77
```

## Crosswalk

The DHS codes are the survey's ethnic clusters. Each is split into leaves: the crosswalk share is an approximate national
proportion within the cluster (from the ethnographic literature; low confidence), and inside each unit the split follows
where each leaf's GREG homeland lies (90%) or, for leaves GREG does not place in DR Congo (Shi, Bembe, Hunde, Fuliiru,
Yaka, Pende, Mbala, Lendu, Hema, Lugbara, ...), the provinces named in the note ("within:"). Leaf-level "survey" values in
the table above therefore use the default split; at cluster level the built totals match the grid-weighted survey.
"Other" (0.03%) -> unk.other_unspecified; "foreign/non-Congolese" (0.5%) -> unk.foreign_unspecified (resolved to UN DESA migrant mix).

## Differences from the survey report

Mongo (cuvette centrale) 7.6% of weighted respondents but 5.9% of dots: the grid gives the Équateur/Tshuapa basin a smaller
share of population than the survey frame. Other differences are under 1 point.

