# CMR: DHS regional adapter

**Source:** Enquête Démographique et de Santé du Cameroun 2018 (CM2018DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file CMGE71FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/cmr/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/cmr/`.

**Why this survey:** Most recent standard DHS with ethnicity (176 codes); the 2022 MIS has no men's file and was not used.

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 53 (48 ADM2 units on their own). Respondents: 21,655, located: 21,655. Dots: 295,031.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
CMR dots 295031 unk in survey 3.74 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 238522, 'non_answers': 1294625}}
  bnt.bamileke                     survey  20.06  gridweighted  18.86  built  18.54 <<
  bnt.beti                         survey  10.85  gridweighted   8.13  built   7.96 <<
  waf.fula                         survey   7.26  gridweighted   7.63  built   7.61
  bnt.other_northwest              survey   6.38  gridweighted   5.79  built   5.77
  waf.other_chadic                 survey   5.04  gridweighted   5.51  built   5.55
  bnt.bamum                        survey   5.05  gridweighted   3.34  built   3.28 <<
  bnt.other_grassfields            survey   2.78  gridweighted   4.02  built   4.17 <<
  bnt.basaa                        survey   3.49  gridweighted   3.91  built   3.86
  waf.tupuri                       survey   2.66  gridweighted   3.75  built   3.69 <<
  bnt.ngemba                       survey   2.50  gridweighted   3.54  built   3.61 <<
  bnt.bulu                         survey   3.45  gridweighted   1.81  built   1.76 <<
  waf.masa                         survey   1.84  gridweighted   2.27  built   2.20
max abs diff vs gridweighted 0.32
max abs diff 2.89
```

## Crosswalk

176 codes (the survey records language-named groups). Bamileke varieties -> bnt.bamileke; Ewondo, Eton, Bulu, Manguissa, Mvele,
Yebekolo, Yezoum, "autre Beti" -> bnt.beti/bnt.bulu; Ntoumou, Mvae -> bnt.fang; Nkwen, Mankon, Bafut, Awing, Pinyin, Bambili -> bnt.ngemba;
other Grassfields languages -> bnt.other_grassfields; Yambassa, Bafia, Banen, Mbo, Kozime, Balom, Kwasio ... -> bnt.other_northwest;
Chadic languages without a leaf (Daba, Guidar, Podoko, Mouyang, Zime, Mada, ...) -> waf.other_chadic; Arabe-choa -> mena.chadian_arab;
Kapsiki -> waf.higi; Dourou -> waf.dii; "pygmée" -> ksf.baka; "Africain" (neighbouring/other) -> unk.foreign_unspecified.
Leaves that would help: Yambassa, Bafia, Banen, Guidar, Daba, Podoko.

## Differences from the survey report

Built shares match the grid-weighted survey within 0.4 points. Against the survey's own weights: Beti 8.0% vs 10.9% and Bamoun 3.3% vs
5.1% (the grid gives Centre and West less weight), Grassfields groups +1 point (North-West has more grid population).



## Audit 5 (1 Dec 2026)

- Survey code 216 (Mbo, 0.95% of respondents; Afrobarometer 0.8-1.0%) now maps to the proposed leaf `bnt.mbo`
  (was `bnt.other_northwest`).
- Other Afrobarometer names checked against the survey's own codes: Bafut (0.35%) and Mankon (0.65%) are Ngemba
  chiefdoms (`bnt.ngemba`); Batibo is Moghamo (`bnt.meta`); Bafia (0.2%), Oku (0.18%) and Kenyang/Bayangi (0.01%)
  are under 0.5% in the DHS, so no leaves.
- Bamum, Beti, Bulu and other Grassfields differences against the survey's national shares come from grid
  re-weighting (code change, taxonomy/proposed/africa_notes.md).
