# NGA: DHS regional adapter

**Source:** Nigeria Demographic and Health Survey 2023-24 (NG2024DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file NGGE8AFL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/nga/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/nga/`.

**Why this survey:** NDHS 2023-24 is the most recent standard DHS with ethnicity (v131 has 318 codes); the 2025 interim DHS was not checked because its sample and questionnaire are reduced.

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 205 (168 ADM2 units on their own). Respondents: 51,254, located: 51,254. Dots: 2,350,895.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
NGA dots 2350895 unk in survey 2.56 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 251880, 'non_answers': 5593894}}
  waf.hausa                        survey  34.05  gridweighted  26.04  built  25.86 <<
  waf.yoruba                       survey  13.78  gridweighted  18.35  built  18.13 <<
  waf.igbo                         survey  11.70  gridweighted  15.49  built  15.23 <<
  waf.fula                         survey   7.14  gridweighted   5.83  built   5.99 <<
  waf.ibibio                       survey   1.81  gridweighted   2.84  built   2.80
  waf.tiv                          survey   2.31  gridweighted   2.54  built   2.54
  waf.nupe                         survey   2.46  gridweighted   1.54  built   1.52
  nsa.kanuri                       survey   1.97  gridweighted   2.28  built   2.31
  waf.igala                        survey   1.35  gridweighted   1.61  built   1.62
  waf.ijaw                         survey   1.36  gridweighted   1.48  built   1.52
  waf.urhobo                       survey   1.14  gridweighted   1.42  built   1.39
  waf.gbagyi                       survey   1.24  gridweighted   0.82  built   0.82
max abs diff vs gridweighted 0.25
max abs diff 8.19
```

## Differences from the survey report

Built shares match the grid-weighted survey shares within 0.3 points. They differ from the survey's own national
shares by up to 8 points (Hausa 26% vs 33%; Yoruba 18% vs 13%; Igbo 15% vs 12%) because the 2025 grid and the
survey weights distribute people differently between zones (weighted respondents vs grid population: North West
31.8% vs 24.5%, North East 15.8% vs 13.6%, North Central 18.4% vs 15.4%, South East 8.3% vs 11.2%, South South
11.3% vs 14.7%, South West 14.5% vs 20.6%). The grid's split is close to the 2006 census's; the survey weights reflect
the respondent population (adults of reproductive age, larger in the high-fertility north) and the projected sampling
frame. Which zone split is right for 2025 is contested; the map follows the project rule that the grid gives the
population and the source gives the composition.

## Crosswalk

318 codes. Large and mid-sized groups map to their own leaves. Codes only identifiable by cluster (e.g. Sayawa,
Kwalla, Boghom, Warji -> Other Chadic; Numana, Kantana, Rindre -> Other Middle Belt; Waja, Dadiya, Tula -> Other
Adamawa-Ubangi) use the cluster's "other" leaf. About 110 tiny codes that could not be identified (each < 0.06%)
go to unk.other_unspecified with "others" and "don't know" and are resolved to the unit's composition.
Shuwa, Arab, Baggara, Arabo -> mena.chadian_arab (Shuwa Arabs). Buzu -> mena.tuareg. "French" -> unk.foreign_unspecified.
New leaves that would help: Zaar (Sayawa), Boghom, Warji, Waja, Yungur, Bachama is present; none essential.

