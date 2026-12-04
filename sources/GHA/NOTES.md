# GHA: PHC 2021 census adapter (district level)

**Source (since 4 Dec 2026):** Ghana Statistical Service, 2021 Population and Housing Census, StatsBank
(PxWeb API): `Population/ethnic_table.px` (major ethnic group of Ghanaians by district) and
`Population/nationality_table.px` (nationality by district), all ages, both sexes, education total
(`data/raw/gha/fine/`, downloaded for the city-detail audit 2). It replaces the DHS 2022 adapter
(described below for the record), whose units were 87 districts with enough respondents and 15
"rest of region" units.

## Method (`sources/GHA/adapter.py`)
- Units: the 260 geoBoundaries ADM2 districts. The 261 census districts match by normalised name, 22
  by a hand table (`NAMES`); Guan District (Oti, created 2021 out of Biakoye) has no polygon and is
  counted with Biakoye. Sub-metro rows (AMA-, KMA-, TMA-, STMA-, CCMA-) are dropped: they sum to their
  metropolis.
- Codes per district: the eight major groupings + "Others" of Ghanaians (by birth or dual; the
  population asked the question) use the DHS adapter's codes 1-8 and 96 and its crosswalk rows
  unchanged (Akan sub-groups from the 2000 census, Mole-Dagbani / Gurma / Grusi / Mande / Ga-Dangme
  splits, "within:" regions); naturalised Ghanaians (no ethnicity asked) -> code 99,
  `unk.unspecified`; foreign nationals -> `F|<ISO3>` codes with the origin country's mix
  (`origin_mix`), the residual nationality groups (other ECOWAS, other Africa, America, Asia,
  Europe, Oceania) by the UN DESA 2024 migrant stock in Ghana. `python3 sources/GHA/adapter.py
  crosswalk` regenerates the nationality rows and keeps the ethnic rows.
- Each district's census mix x its 2025 grid population. Multi-leaf codes are split over districts
  as in `sources/_dhs/dhs_regional.py` step 6 (homeland 90% / population 10%, IPF to the crosswalk
  shares); `model_regions` places each district's totals inside it by GREG homelands (D-020).
- The DHS raw files in `data/raw/dhs/gha/` are no longer read (they stay, uncommitted; DHS terms:
  aggregated results only). The old adapter's code is in git history.

## Check (build 2026-12-04)
- National shares (all people): Akan 46.2% (census, of Ghanaians: 45.7%; DHS build 44.7%),
  Mole-Dagbani 18.5 (18.5; 18.3), Ewe 12.9 (12.8; 12.9), Ga-Dangme 7.0 (7.1; 7.9), Gurma 6.4 (6.4;
  6.6), Guan 3.3 (3.2; 3.3), Grusi 2.7 (2.7; 3.5), Mande 2.1 (2.0; 2.8), foreign nationals 0.9 (new:
  Hausa 35k, Mossi 30k, Yoruba 23k, Fula, Igbo, Ewe of Togo, Kabye ...). Census "other" and
  naturalised are resolved into the stated groups, so groups are about 1.8% above their census
  share of Ghanaians.
- District shares against the census (correlation over all districts, before -> after): Mande
  0.25 -> 1.00, Ga-Dangme 0.68 -> 1.00, Guan 0.67 -> 1.00, Grusi 0.79 -> 1.00, Gurma 0.83 -> 1.00,
  Akan 0.90 -> 1.00, Mole-Dagbani 0.90 -> 1.00, Ewe 0.94 -> 1.00. D across districts: Greater
  Accra Ga-Dangme 0.33 (census) / 0.22 (DHS build) / 0.31 (now); Ashanti Mole-Dagbani 0.26 / 0.03 /
  0.26 and Ewe 0.31 / 0.02 / 0.31 (Ashanti was mostly "rest of region" in DHS); Northern
  Mole-Dagbani 0.62 / 0.50 / 0.60; Upper East Grusi 0.87 / 0.66 / 0.87.
- Build 44 s, peak 1.9 GB.

## Not done
- Akan sub-groups by district: `phc2021_ghlang_literacy_district.csv` (literacy by Ghanaian language:
  Asante Twi, Akuapem Twi, Fante, Nzema ...) could localise Asante / Fante / Akuapem / Nzema inside
  regions; not used yet (literacy language is a proxy, many non-Asante Akan read Twi).
- PHC 2021 Volume 3C region-level detailed ethnicity (`gh2021_vol3c.pdf`) would update the 2000-census
  Akan sub-group shares.

---

# (Before 4 Dec 2026) GHA: DHS regional adapter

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
