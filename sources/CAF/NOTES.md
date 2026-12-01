# CAF: DHS regional adapter

**Source:** Enquête Démographique et de Santé, République Centrafricaine 1994-95 (CF1994DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file CFGE33FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/caf/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/caf/`.

**Why this survey:** The 1994-95 DHS is the only DHS of the Central African Republic; it records 9 ethnic families.

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 46 (30 ADM2 units on their own). Respondents: 7,612, located: 7,612. Dots: 54,216.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
CAF dots 54216 unk in survey 2.35 info: {'still_unlabelled_pop': None, 'resolved': {'non_answers': 130832}}
  waf.gbaya                        survey  30.02  gridweighted  28.91  built  28.91 <<
  waf.banda                        survey  25.07  gridweighted  23.02  built  22.86 <<
  waf.manza                        survey  10.24  gridweighted  10.34  built  10.43
  waf.mbum                         survey   7.23  gridweighted   8.44  built   8.33 <<
  nsa.sara                         survey   5.93  gridweighted   8.00  built   7.97 <<
  waf.hausa                        survey   4.97  gridweighted   4.65  built   4.63
  waf.ngbaka                       survey   4.03  gridweighted   4.34  built   4.54
  bnt.other_congo_basin            survey   4.03  gridweighted   4.34  built   4.33
  waf.yakoma                       survey   3.35  gridweighted   2.98  built   2.99
  waf.zande                        survey   2.33  gridweighted   2.39  built   2.39
  waf.ngbandi                      survey   2.23  gridweighted   1.99  built   2.02
  waf.other_adamawa_ubangi         survey   0.58  gridweighted   0.60  built   0.60
max abs diff vs gridweighted 0.2
max abs diff 2.21
```

## Verification

Built shares match the grid-weighted survey within 0.2 points; against the survey's own weights Banda is 22.9% vs 25.1% and Sara 8.0% vs 5.9%.
Given its age, this adapter mainly provides a regional pattern; the coordinator may prefer the Tier 4 model (EPR 2021 shares) for CAR.



## Audit 5 (1 Dec 2026)

- The DHS 1994-95 code 'Haoussa' (4.9%) is the Muslim northern bloc the 2003 census calls 'Arab-Fulani (Peuhl)'
  (6%); it was mapped wholly to ethnic Hausa. It is now split Fula 50%, Shuwa/Chadian Arab 35%, Hausa 15%
  (judgement; the census does not split Arabs from Fulani; it counted 38,589 Mbororo = 1%, CRC/C/CAF/2 para. 269),
  each restricted to its home prefectures. Many fled in 2013-14, so today's share is lower.
- Forest peoples (Aka): 12,393 = 0.3% in the 2003 census (CRC/C/CAF/2 para. 269, read) -> `ksf.aka` from the
  Ngbaka-Bantu code (Lobaye, Sangha-Mbaéré).
