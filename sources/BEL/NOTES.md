# Belgium (BEL)

Source: Eurostat Census 2021 population grid V3 (Belgian cells from Statbel); Eurostat migr_pop3ctb BE 2021.

## Method
- Unit: 1 km census grid cell (country file, Belgian values only); rescaled per 10 km cell.
- Born in Belgium -> `nwe.belgian` (residual); born in another EU state / elsewhere -> national country-of-birth
  split (Eurostat), each country -> origin mix. Small cells (< 50 people) use the 10 km composition.

## Problems
- Statbel's open-data portal (nationality and origin by commune / statistical sector) returns a JavaScript bot
  challenge (F5 TSPD) to curl, so the commune-level origin mix could not be used. A manual download of Statbel's
  "population by nationality" or "origin" files would allow a two-level version.
- Second generation invisible; no Flemish/Walloon split (rule 8).

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/BEL/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild BEL. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 117,291; grid population 11,749,843.
- Largest groups, source share vs built share (%): `nwe.belgian` 82.11 / 82.13; `nwe.french_people` 1.59 / 1.59; `mena.moroccan_arab` 1.47 / 1.47; `seu.italian_people` 1.01 / 1.01; `nwe.dutch_people` 0.9 / 0.89; `iac.turkish` 0.88 / 0.88; `eeu.romanian` 0.84 / 0.84; `nwe.german_people` 0.74 / 0.74.
- Largest differences (source vs built, %): `nwe.belgian` 82.11 / 82.13; `mena.moroccan_arab` 1.47 / 1.47; `nwe.french_people` 1.59 / 1.59. All within 1 percentage point.
- still_unlabelled_pop: 1.0425119400024414; units without cells: 10; counts for unknown units: None; population given the national mix: None; unmatched source units: n/a.

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Not done (see taxonomy/proposed/europe_notes.md): Statbel origin rows for the second-generation overlay; German-speaking Community placement; Riffian share of Moroccans (no Belgian source).
