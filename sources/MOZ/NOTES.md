# MOZ: DHS regional adapter

**Source:** Inquérito Demográfico e de Saúde de Moçambique 2022-23 (MZ2022DHS): women's (IR) and men's (MR) individual recodes, first language learned (s130a/sm130a); GPS cluster file MZGE81FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/moz/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/moz/`.

**Why this survey:** The 2022-23 IDS left the ethnicity variable empty (v131 'NA'), as did the 2015 AIS; the 2011 DHS's v131 is in fact the mother tongue. Mozambique's census also uses mother tongue, so the 2022-23 'language learned to speak' (s130a/sm130a, 13 codes) is used as the ethnicity proxy (basis: language).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 102 (92 ADM2 units on their own). Respondents: 18,563, located: 18,563. Dots: 351,328.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
MOZ dots 351328 unk in survey 15.37 info: {'still_unlabelled_pop': None, 'resolved': {'non_answers': 4684035}}
  bnt.makhuwa                      survey  35.74  gridweighted  34.70  built  31.98 <<
  bnt.tsonga                       survey  11.76  gridweighted  10.35  built  12.97 <<
  bnt.sena                         survey   7.18  gridweighted   8.28  built   8.24 <<
  bnt.lomwe                        survey   8.22  gridweighted   8.11  built   7.96
  bnt.tswa                         survey   5.74  gridweighted   6.79  built   6.94 <<
  bnt.chuwabo                      survey   4.77  gridweighted   5.61  built   6.25 <<
  bnt.nyungwe                      survey   4.49  gridweighted   4.17  built   4.16
  bnt.chewa                        survey   4.25  gridweighted   4.33  built   4.19
  bnt.nyanja                       survey   4.10  gridweighted   3.79  built   3.40
  bnt.ndau                         survey   4.09  gridweighted   4.17  built   4.04
  bnt.yao                          survey   3.14  gridweighted   2.85  built   2.70
  bnt.shona                        survey   2.51  gridweighted   2.76  built   2.60
max abs diff vs gridweighted 2.73
max abs diff 3.76
```

## Verification

The renormalised "survey" column spreads the Portuguese and other answers evenly; the build resolves them inside each unit, and
Portuguese first-language speakers are concentrated in Maputo, Matola and Beira, so Tsonga (+2.6) and Chuwabo (+0.6) gain and Makhuwa
(-2.7) loses relative to the even spread. Before resolution, unit totals match the grid-weighted survey exactly (IPF).
2017 census mother-tongue shares for comparison: Emakhuwa 26.1%, Portuguese 16.6%, Xichangana 8.6%, Cisena 7.1%, Elomwe 7.0%.



## Audit 5 (1 Dec 2026)

- **Portuguese first language** (code 2, 14.9% of respondents) was wholly resolved to the unit's mix. The 2017
  census race table (INE via UN Demographic Yearbook table 26: Mixed 212,540, White 22,258, Indian 15,492,
  Pakistani 4,423, Chinese 1,746 of 26,899,105; read on data.un.org) is now carved out of it: Mestiço
  (`mix.mestico_moz`, 0.79%), Portuguese (0.08%), Gujarati (Indians, mostly Gujarati-origin; judgement), Pakistani,
  Chinese, in the cities; the rest of the code is still resolved to the unit's mix.
- **'Other' languages** (code 96, 7.5%) are now split by Afrobarometer R9/R10 self-identification for the groups
  whose languages the 2022 DHS does not list (Chichewa, Chope, Bitonga, Xironga, Makonde, Matewe, Ekoti, Kimwani)
  instead of 2011 DHS language shares. Chopi and Ronga rise (Ronga ~0.2 -> ~0.7%), but stay below Afrobarometer
  (Chopi 2.0-2.9, Ronga 1.6) because the DHS 'other' code is only 7.5% of respondents (Ronga and Chopi speakers
  may answer Changana).
- Koti (Ekoti, 0.3-1.4% from 5-16 respondents) and Matewe (1.0-1.6%) get no leaves: Koti -> Makhuwa (Makhuwa-group
  language), Matewe (Tewe) -> other Shona-Tsonga.
