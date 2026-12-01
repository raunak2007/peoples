# TGO: DHS regional adapter

**Source:** Enquête Démographique et de Santé au Togo 2013-14 (TG2013DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file TGGE62FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/tgo/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/tgo/`.

**Why this survey:** The 2017 MIS has no men's file; the 2013-14 DHS is the latest standard DHS with ethnicity (6 ethnic families).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 36 (35 ADM2 units on their own). Respondents: 13,912, located: 13,912. Dots: 96,243.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
TGO dots 96243 unk in survey 1.7 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 430509, 'non_answers': 181068}}
  waf.ewe                          survey  25.97  gridweighted  24.48  built  24.24 <<
  waf.kabye                        survey  19.82  gridweighted  19.75  built  19.86
  waf.ouatchi                      survey   8.66  gridweighted   8.16  built   8.04
  waf.moba                         survey   6.11  gridweighted   7.34  built   7.44 <<
  unk.foreign_unspecified          survey   5.26  gridweighted   4.56  built   4.48
  waf.adja                         survey   4.33  gridweighted   4.08  built   4.15
  waf.mina                         survey   4.33  gridweighted   4.08  built   4.03
  waf.gurma                        survey   3.49  gridweighted   4.19  built   4.29
  waf.ghana_togo_mountain          survey   4.27  gridweighted   3.83  built   3.79
  waf.tem                          survey   3.96  gridweighted   3.95  built   3.97
  waf.yoruba                       survey   3.30  gridweighted   3.51  built   3.78
  waf.konkomba                     survey   2.62  gridweighted   3.15  built   3.22
max abs diff vs gridweighted 0.89
max abs diff 1.74
```

## Crosswalk

Adja-Ewe/Mina -> Ewe 60%, Ouatchi 20%, Mina 10%, Adja 10%; Kabyè/Tem -> Kabye 75%, Tem 15%, Lamba 5%, Nawdm 5%; Para-Gourma/Akan -> Moba 35%,
Gurma 20%, Konkomba 15%, Bassar 12%, Akan 8%, Betammaribe 5%, other Gur 5%; Akposso/Akébou -> Ghana-Togo Mountain; Ana-Ifè -> Yoruba.
"Stranger" (5.2%) -> unk.foreign_unspecified.

## Verification

Built shares match the grid-weighted survey within 0.9 points (leaf level) and the survey's own weights within 1.7 points (Ewe -1.7, Moba +1.3).



## Audit 5 (1 Dec 2026): survey groupings split by the 2010 census

The fixed (approximate) splits of the DHS groupings are replaced by the 2010 census ethnic table (RGPH 2010,
5,949,943 Togolese; reproduced in Togo's report CERD/C/TGO/18-19, pp. 43-44, downloaded and read):
- Adja-Ewe/Mina: Ewe (+Anlo, Peda, Kpessi) 54%, Ouatchi 23%, Mina 11%, Adja 9%, Fon 2%.
- Kabye/Tem: Kabye 51.5%, Tem (Kotokoli) 21.2%, Losso (Lamba, Nawdum, Taoula) 27.3% split 50/50 Lamba/Nawdm
  (judgement). Kabye was 75% of this code (map 19.9% vs census 14.3%); Tem was 15% (map 4.0% vs census 5.9%).
- Ana-Ife: proposed leaf `waf.ana_ife` (165,079) + Nago/Yoruba 21,379.
- Para-Gourma/Akan: Moba, Gourma, Konkomba, Bassar, Tchokossi + Anyanga (-> `waf.akan.other`, not Akan
  unspecified), Tchamba and Ngam-gam (proposed leaves `waf.tchamba`, `waf.ngamgam`), Tamberma, Mossi, Yanga.
- Akposso/Akebou stays `waf.ghana_togo_mountain` (Akposso 122,369 and Akebu 63,135 qualify for leaves, but
  their parent `waf.kwa` holds the branch `waf.akan`; see taxonomy/proposed/africa_notes.md).
National totals per survey code are unchanged (no census fit); the census also shows Peul 1.84% and Hausa
0.25% among Togolese, which the survey codes fold into 'other'.
