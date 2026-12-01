# Switzerland (CHE)

Source: Eurostat Census 2021 population grid V3 (Swiss cells from the FSO, STATPOP 2021); Eurostat migr_pop3ctb CH 2021.

## Method
- As BEL: 1 km cell born in Switzerland / EU / elsewhere; foreign-born split nationally by country of birth.
- Born in Switzerland -> `nwe.swiss` (residual).

## Problems
- Swiss-born are one leaf. Splitting them by language region (Swiss German, Romand, Ticinese, Romansh) needs the
  FSO structural-survey main-language counts by commune; not added. The Tier 4 build had a language split from EPR.
- National origin mix; 30% foreign-born.

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/CHE/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild CHE. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 89,597; grid population 8,944,292.
- Largest groups, source share vs built share (%): `nwe.swiss` 69.79 / 69.78; `nwe.german_people` 4.13 / 4.13; `seu.italian_people` 3.24 / 3.24; `seu.portuguese` 2.4 / 2.4; `nwe.french_people` 2.11 / 2.12; `seu.albanian_people` 1.41 / 1.41; `eeu.serb` 1.1 / 1.09; `iac.turkish` 0.92 / 0.91.
- Largest differences (source vs built, %): `nwe.german_people` 4.13 / 4.13; `seu.italian_people` 3.24 / 3.24; `nwe.swiss` 69.79 / 69.78. All within 1 percentage point.
- still_unlabelled_pop: 1601.056884765625; units without cells: 10; counts for unknown units: None; population given the national mix: None; unmatched source units: n/a.

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Proposed override CHE/LKA (Tamil 0.925; Bräunlein NFP 58, 2010) is included: Sri Lankans in the non-EU group were 75% Sinhalese. Not done: Albanians among Serbian and North Macedonian citizens (needs FSO language by citizenship).
