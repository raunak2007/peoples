# GHA: DHS regional adapter

**Source:** Ghana Demographic and Health Survey 2022 (GH2022DHS): women's (IR) and men's (MR) individual recodes, ethnicity v131/mv131; GPS cluster file GHGE8AFL. Downloaded with the DHS project 251087 account (D-030, D-036) into
`data/raw/dhs/gha/` (never committed). Boundaries: geoBoundaries gbOpen ADM1/ADM2 in `data/raw/gha/`.

**Why this survey:** Most recent standard DHS with ethnicity; it records the 8 major census ethnic groupings only (Akan, Mole-Dagbani, Ewe, Ga-Dangme, Gurma, Grusi, Guan, Mande).

## Method (shared code: `sources/_dhs/dhs_regional.py`)

- Women's (IR) and men's (MR) respondents pooled, weights v005/mv005 / 1e6.
- Clusters located with the GPS file (clusters at 0,0 dropped) and assigned to geoBoundaries ADM2 units; an ADM2 unit stands alone with >= 50 respondents in >= 3 clusters, the remaining ADM2 units of an ADM1 are merged into "rest of <ADM1>" (shares from their pooled respondents, or the whole ADM1 when fewer than 50).
- Weighted shares per unit x the unit's 2025 grid population; codes -> leaves via `crosswalk.csv`; codes with several leaves are split inside each unit by the leaves' homeland population (90%) and population (10%).
- `model_regions` places each unit's counts inside the unit by GREG homelands (D-020).
- Only aggregated unit shares leave the module; no microdata or cluster coordinates are written anywhere.

Units: 102 (87 ADM2 units on their own). Respondents: 22,058, located: 22,058. Dots: 347,460.

## Verification (national shares, %; unknown/other removed and renormalised)

"survey" = the survey's own weighted national shares; "gridweighted" = unit shares weighted by
2025 grid population (what the method should reproduce); "built" = dots.

```
GHA dots 347460 unk in survey 0.9 info: {'still_unlabelled_pop': None, 'resolved': {'non_answers': 317005}}
  waf.akan.unspecified             survey  46.47  gridweighted  44.78  built  44.64 <<
  waf.ewe                          survey  11.60  gridweighted  12.88  built  12.96 <<
  waf.dagomba                      survey   6.13  gridweighted   6.07  built   6.05
  waf.ga                           survey   3.80  gridweighted   4.29  built   4.34
  waf.konkomba                     survey   4.06  gridweighted   3.94  built   3.93
  waf.dangme                       survey   3.11  gridweighted   3.51  built   3.55
  waf.guan                         survey   3.37  gridweighted   3.30  built   3.32
  waf.dagaba                       survey   3.16  gridweighted   3.13  built   3.12
  waf.frafra                       survey   2.60  gridweighted   2.58  built   2.57
  waf.gurunsi                      survey   2.09  gridweighted   2.11  built   2.11
  waf.kusasi                       survey   2.04  gridweighted   2.02  built   2.01
  waf.bissa                        survey   1.56  gridweighted   1.52  built   1.52
max abs diff vs gridweighted 0.14
max abs diff 1.83
```

## Crosswalk

Akan -> waf.akan.unspecified (no sub-groups in the survey). Mole-Dagbani, Grusi, Gurma, Mande and Ga-Dangme are split into
leaves (approximate proportions from the 2010/2021 censuses' sub-group tables; low confidence), localised inside each unit by GREG
homelands, or by region ("within:") where GREG has no homeland (Ga, Dangme, Builsa, Nanumba, Wala, Bassar, Gurma).
A census adapter using the 2021 PHC Volume 3C ethnic tables (data/raw/gha/gh2021_vol3c.pdf, by region and district) would be better
than this survey; this adapter can be replaced by one.

## Check against the 2021 census

2021 PHC national shares: Akan 45.7%, Mole-Dagbani 18.5%, Ewe 12.8%, Ga-Dangme 7.1%, Gurma 6.4%, Guan 3.2%, Grusi 2.7%, Mande 2.0%.
Built: Akan 44.6%, Ewe 13.0%, Ga+Dangme 7.9%; within 1 point except Ga-Dangme (+0.8).



## Audit 5 (1 Dec 2026): Akan sub-groups

The survey's Akan code is now split into the sub-groups of the 2000 census (the last with a published Akan
breakdown; the 2021 Vol. 3C tables give only the eight major groupings): Asante 14.8, Fante 9.9, Bono 4.6,
Akyem 3.4, Akuapem 2.9, Kwahu 1.9, Ahanta 1.5, Agona 1.4, Wassa 1.4, Nzema 1.2, Sefwi 1.2, Ahafo 1.1, Assin 0.8,
Akwamu 0.6, Aowin 0.6, Denkyira 0.5, Chokosi + Evalue 0.5 (-> `waf.akan.other`), not specified 0.8 (% of the
2000 population; source: GSS 2000 PHC as tabulated in Gyimah-Boadi and Asante, UN Working Group on Minorities,
2003). Proportions within Akan are applied to the survey's (census-sized) Akan total. GREG has one Akan homeland,
so each sub-group is placed by home regions (`within:`; Greater Accra added for the large groups) with 10% of
its weight by population everywhere. 'Akan, sub-group not stated' falls from 44.6% to about 0.7%.
Guan, Grusi and Gurma sub-groups (Gonja, Nkonya, Kasena, Mo, Vagla ...) stay in their existing leaves
(`waf.guan`, `waf.gurunsi` list them as alt names).
