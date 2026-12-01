# Netherlands (NLD)

Source: CBS, population by herkomstland, 1 January 2025 (CC BY 4.0).

## Method (two-level)
- Unit: PC4 postcode area (CBS PC4 2025 geometry), 85640NED: Netherlands, Indonesia, Morocco, Dutch Caribbean,
  Suriname, Turkey, Belgium, Germany, Poland, other Europe, Africa excl. Morocco, America & Oceania excl.
  Suriname/Caribbean, Asia excl. Indonesia/Turkey, unknown.
- Remainder categories (and the Dutch Caribbean into Aruba / Curaçao / rest) are split by the PC4's
  municipality (most addresses, CBS pc6hnr 2026) using 85458NED (~50 named countries). What is left after the
  named countries -> unspecified leaves; former Yugoslavia/Czechoslovakia -> `eeu.slavic_unspecified`, former USSR
  -> `eeu.unspecified`.
- Herkomst Nederland -> `nwe.dutch_people` (residual). Rescaled per municipality.

## Decisions
- Herkomstland includes the second generation (mother's, else father's, country of birth).
- Herkomst Indonesia (352,000) is mostly Indo-Dutch and Moluccan, not Javanese/Sundanese: added
  `taxonomy/diaspora_overrides.csv` rows NLD/IDN (mix.indo 0.83, aun.ambonese 0.13, aun.indonesian_unspecified 0.04),
  citing Beets et al. (2002, NIDI) and Smeets & Steijlen (2006). Shares are approximate (low confidence).
- Frisians not counted (rule 8).

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/NLD/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild NLD. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 183,049; grid population 18,191,058.
- Largest groups, source share vs built share (%): `nwe.dutch_people` 71.53 / 71.45; `iac.turkish` 2.01 / 2.02; `nwe.german_people` 1.8 / 1.79; `mix.indo` 1.62 / 1.62; `mena.moroccan_arab` 1.44 / 1.45; `eeu.polish` 1.36 / 1.36; `eeu.unspecified` 1.21 / 1.21; `unk.asian_unspecified` 1.1 / 1.1.
- Largest differences (source vs built, %): `nwe.dutch_people` 71.53 / 71.45; `mena.moroccan_arab` 1.44 / 1.45; `iac.turkish` 2.01 / 2.02. All within 1 percentage point.
- still_unlabelled_pop: 30.061965942382812; units without cells: 1; counts for unknown units: None; population given the national mix: None; unmatched source units: ['1099', '2268', '2633', '2885', '6679', '6683', '7089', '8292', '9662'].
