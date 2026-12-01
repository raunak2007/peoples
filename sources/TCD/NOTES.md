# TCD: DHS regional adapter

**Source:** Enquête Démographique et de Santé et à Indicateurs Multiples du Tchad 2014-15 (TD2014DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file TDGE71FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/tcd/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/tcd/`.

**Why this survey:** The only recent standard DHS (2014-15); ethnicity recorded as 22 grouped codes.

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 70 (67 ADM2 units on their own). Respondents: 22,509, located: 22,509. Dots: 207,261.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
TCD dots 207261 unk in survey 1.71 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 67299, 'non_answers': 387846}}
  nsa.sara                         survey  31.46  gridweighted  27.43  built  27.31 <<
  mena.chadian_arab                survey  10.07  gridweighted   9.91  built   9.94
  waf.other_chadic                 survey   9.33  gridweighted   9.56  built   9.69
  nsa.toubou                       survey   6.02  gridweighted   6.75  built   6.72
  nsa.maba                         survey   4.74  gridweighted   6.31  built   6.28 <<
  nsa.kanembu                      survey   6.10  gridweighted   5.19  built   5.13
  nsa.bilala                       survey   3.86  gridweighted   3.65  built   3.63
  nsa.other_sudanic_other          survey   2.53  gridweighted   3.32  built   3.44
  waf.masa                         survey   3.06  gridweighted   2.95  built   2.92
  waf.mundang                      survey   2.80  gridweighted   2.62  built   2.65
  waf.hadjerai                     survey   2.58  gridweighted   1.87  built   1.90
  nsa.zaghawa                      survey   1.16  gridweighted   2.59  built   2.56 <<
max abs diff vs gridweighted 0.15
max abs diff 4.15
```

## Crosswalk

Gorane -> nsa.toubou; Arab -> mena.chadian_arab; Ouaddaï/Maba/Massalit/Mimi -> Maba 65%, Masalit 25%, other Nilo-Saharan 10%; Kanembou/Bornou/
Boudouma -> Kanembu 60%, Kanuri 20%, Buduma 20%; Bidio/Migami/Kenga/Dangléat -> waf.hadjerai; East Chadic groups (Gabri, Kabalaye, Nangtchéré,
Soumraye, Marba, Lélé, Mesmé, Karo, Zimé, Pévé) -> waf.other_chadic; "other Chad (Achit, Banda, Kim)" -> other Chadic 40%, Banda 20%,
unknown 40%; "foreign origin (Bambara, Haoussa, ...)" -> Hausa 60%, unknown 40%; other nationalities -> unk.foreign_unspecified.
Leaves that would help: Ngambaye (largest Sara group), Kim, Gabri/Nancere, Mesmedje.

## Differences from the survey report

Built shares match the grid-weighted survey within 0.2 points; Sara is 27.3% against 31.5% of weighted respondents, because the grid gives the
south a smaller share of the population than the 2014-15 frame (and includes eastern refugee camps).



## Audit 5 (1 Dec 2026)

- Four named survey answers that were pooled into 'other Chadic' / 'other Sudanic' now map to proposed leaves:
  code 16 Gabri/Kabalaye/Nangtchéré/Soumraye -> `waf.nancere` (2.0% of respondents), code 17 Marba/Lélé/Mesmé ->
  `waf.marba` (3.5%), code 19 Karo/Zimé/Pévé -> `waf.zime` (1.3%), code 18 Mesmedjé/Massalat/Kadjaksé ->
  `nsa.mesmedje` (0.8%). The census (RGPH2 2009) counts the same groupings (2.4%, 3.0%, 1.4%, 1.0%).
- Sara, Tama and Zaghawa differences and the eastern refugee camps: code changes, see
  taxonomy/proposed/africa_notes.md.
