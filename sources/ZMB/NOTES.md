# ZMB: DHS regional adapter

**Source:** Zambia Demographic and Health Survey 2013-14 (ZM2013DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file ZMGE61FL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/zmb/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/zmb/`.

**Why this survey:** The 2018 and 2024 DHS left v131 empty ('NA - ethnicity'); the 2013-14 DHS is the latest with ethnicity (62 tribes). The 2024 survey's native-language variable (v045c) would be a more recent but coarser proxy.

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 103 (94 ADM2 units on their own). Respondents: 31,080, located: 30,992. Dots: 216,090.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
(foreign answers: survey share vs people moved to the UN DESA migrant mix; built ethnic shares then include migrants)
ZMB dots 216090 unk in survey 1.32 info: {'still_unlabelled_pop': None, 'resolved': {'foreign': 285890, 'continent:unk.asian_unspecified': 41850, 'non_answers': 252919}}
  bnt.bemba                        survey  24.18  gridweighted  22.36  built  22.20 <<
  bnt.tonga_zambezi                survey  14.32  gridweighted  14.19  built  14.04
  bnt.chewa                        survey   8.11  gridweighted   7.69  built   7.67
  bnt.lozi                         survey   5.74  gridweighted   6.24  built   6.31
  bnt.nsenga                       survey   5.46  gridweighted   4.78  built   4.75
  bnt.tumbuka                      survey   4.98  gridweighted   4.10  built   4.25
  bnt.ngoni                        survey   4.27  gridweighted   3.84  built   3.83
  bnt.lunda                        survey   3.05  gridweighted   3.55  built   3.54
  bnt.lala                         survey   2.89  gridweighted   3.13  built   3.12
  bnt.namwanga                     survey   2.89  gridweighted   2.92  built   3.03
  bnt.mambwe                       survey   2.89  gridweighted   2.79  built   2.78
  bnt.kaonde                       survey   2.56  gridweighted   2.90  built   2.88
max abs diff vs gridweighted 0.16
max abs diff 1.98
```

## Crosswalk

62 codes, nearly all with their own leaf. Tonga -> bnt.tonga_zambezi; Lunda (Luapula and North-Western) -> bnt.lunda; Ushi -> bnt.aushi;
small Luba-Lunda-Bemba peoples without leaves (Ngumbo, Swaka, Kabende, Chishinga, Bwile, Shila, Unga, Lima, Ambo, Luano) ->
bnt.other_luba_lunda; Luyana groups (Mashi, Nyengo, Koma, Totela) -> bnt.other_southwest; Kwangwa, Mwenyi, Kwandi, Simaa, Imilangu -> bnt.lozi;
Sala -> bnt.lenje; Gowa -> bnt.tonga_zambezi; Yombe -> bnt.tumbuka; Chikunda, Tambo -> bnt.other_east_central.

## Verification

Built shares match the grid-weighted survey within 0.2 points; against the survey's weights Bemba is 22.2% vs 24.2% (the grid gives
Lusaka, Southern and Western provinces more people). 2010 census for comparison: Bemba 21.0%, Tonga 13.6%, Chewa 7.4%, Lozi 5.7%.



## Audit 5 (1 Dec 2026)

- The 2022 census published ethnicity (Zambia Statistics Agency, Ethnicity Descriptive Tables, Table C3.0,
  18,340,343 people, 73 groups; downloaded and read). Bwile (105,417, 0.57%) and Chishinga (62,533) pass the
  threshold for a leaf: survey codes 17 and 6 now map to proposed leaves `bnt.bwile` and `bnt.chishinga` instead
  of `bnt.other_luba_lunda`. The other small census groups (Ambo, Chikunda, Gowa, Kabende, Kwangwa, Makoma, Mashi,
  Ngumbo, Nyengo, Sala, Shila, Swaka, Unga) are under 0.5% and 50,000 and keep their current mappings.
- National totals still come from the survey (e.g. Bemba 22.2% vs census 25.4%, Aushi 1.79% vs 0.87%). Each
  survey code is one census group, so census fitting (`census_fit=True` with a national_targets.csv built from
  Table C3.0) would fix them; that is a code change, proposed in taxonomy/proposed/africa_notes.md.
