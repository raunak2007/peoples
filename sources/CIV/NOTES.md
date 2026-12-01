# CIV: DHS regional adapter

**Source:** Enquête Démographique et de Santé de Côte d'Ivoire 2021 (CI2021DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file CIGE81FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/civ/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/civ/`.

**Why this survey:** Most recent standard DHS with ethnicity (85 codes).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 33 (33 ADM2 units on their own). Respondents: 22,468, located: 22,468. Dots: 323,204.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
CIV dots 323204 unk in survey 0.84 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 7420564, 'non_answers': 285928}}
  unk.foreign_unspecified          survey  22.71  gridweighted  23.16  built  22.96
  waf.akan.baoule                  survey  16.92  gridweighted  16.59  built  16.67
  waf.senufo                       survey  14.13  gridweighted  14.66  built  15.22 <<
  waf.mossi                        survey   0.00  gridweighted   0.00  built   8.01 <<
  waf.malinke                      survey   6.26  gridweighted   6.04  built   6.65
  waf.other_mande                  survey   5.16  gridweighted   5.05  built   5.30
  waf.dan                          survey   4.23  gridweighted   4.53  built   4.53
  waf.akan.anyi                    survey   4.20  gridweighted   4.32  built   4.33
  waf.krahn                        survey   3.08  gridweighted   3.10  built   3.10
  waf.dyula                        survey   2.91  gridweighted   2.94  built   3.06
  waf.bete                         survey   2.84  gridweighted   2.55  built   2.55
  waf.guro                         survey   2.84  gridweighted   2.60  built   2.60
max abs diff vs gridweighted 8.01
max abs diff 8.01
```

## Crosswalk

85 codes. Baoulé, Agni, Abron, N'zima -> Akan leaves; Guéré and Wobé -> waf.krahn (Wè); Yacouba -> waf.dan; Koyaka, Mahouka, Toura,
Gagou, Yaouré, Mona, Ouan, Gban, Gbin, Samogho -> waf.other_mande; Djimini, Tagbana, Nafana, Niarafolo, Fodonon -> waf.senufo;
lagoon peoples without leaves (Abidji, Ahizi, Avikam, Alladian, M'batto, Ega) and Kru groups without leaves (Godié, Niaboua, Kouzié,
Neyo, Bakwé, Kouya, Oubi, Guébié, Niédéboua) -> waf.other_kwa; Abouré, Ando, Krobou, Ehotilé, Essouma -> waf.akan.other;
"not Ivorian" and "naturalised" -> unk.foreign_unspecified; "other Ivorian" and unidentifiable codes -> unk.other_unspecified.
Leaves that would help: Wè (Guéré/Wobé, now under Krahn), Koyaka, Mahou, Gagou, lagoon peoples (Abidji, Alladian, Avikam).

## Verification

Built shares match the grid-weighted survey within 0.6 points for Ivorian groups. The foreign quarter is redistributed to the migrant mix,
which adds Mossi (7.4%), Samo, Kurumba, Malinke etc. from neighbours' builds.



## Audit 5 (1 Dec 2026)

- Survey code 143 (Koyaka/Koyara, 2.4% of respondents; Afrobarometer R10: 1.1% of adult citizens) now maps to the
  proposed leaf `waf.koyaka` instead of `waf.other_mande`.
- Abidji (code 102: 0.41% of respondents) stays in `waf.other_kwa`: the DHS share is under 0.5% (Afrobarometer R10
  gives 1.65% from 14 respondents). Djimini (code 121) stay Senufo (a Senufo sub-group).
- 'Krahn' for the Wè (Guéré, Wobé): rename proposed in taxonomy/proposed/africa_renames.csv.
- Lebanese (45,000-100,000) cannot come from the survey; an overlay is proposed in africa_notes.md.
