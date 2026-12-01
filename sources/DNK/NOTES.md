# Denmark (DNK)

Source: Statistics Denmark FOLK1C, 1 January 2025 (2025Q1). Units: GISCO LAU 2024 (98 kommuner + Christiansø).

## Method
- Country of origin (own birth country for immigrants, parents' for descendants) per kommune; persons of
  Danish origin -> `nwe.danish` (residual). Greenland and Faroe Islands use their own builds (Kalaallit, Faroese).

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/DNK/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild DNK. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 59,873; grid population 5,990,921.
- Largest groups, source share vs built share (%): `nwe.danish` 83.7 / 83.8; `eeu.polish` 0.98 / 0.98; `iac.turkish` 0.89 / 0.88; `eeu.romanian` 0.72 / 0.72; `nwe.german_people` 0.7 / 0.7; `eeu.ukrainian` 0.68 / 0.68; `mena.syrian` 0.68 / 0.68; `mena.iraqi_arab` 0.48 / 0.48.
- Largest differences (source vs built, %): `nwe.danish` 83.7 / 83.8; `iac.turkish` 0.89 / 0.88; `mena.iraqi_arab` 0.48 / 0.48. All within 1 percentage point.
- still_unlabelled_pop: 0.0; units without cells: None; counts for unknown units: None; population given the national mix: None; unmatched source units: [].

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Not done: Faroe- and Greenland-born (below the 50,000 bar); Sri Lankan Tamil share (no citable source); former Soviet Union / Yugoslavia / Czechoslovakia rows (left unsplit).
