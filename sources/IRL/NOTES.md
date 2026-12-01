# Ireland (IRL)

Source: CSO Census 2022, SAPS Theme 2 Table 2 (ethnic or cultural background) by Small Area; F5066 (State).
Tier 1: the census asks ethnicity (self-identification).

## Method
- Unit: Small Area (18,919), Tailte Éireann generalised 20 m boundaries; rescaled per Local Electoral Area.
- White Irish -> `nwe.irish`; White Irish Traveller -> `nwe.irish_traveller`; Not stated -> `unk.unspecified`.
- SAPS merges the 12 form categories into 8. Any other White, Black, Asian and Other (= Roma + Arab + other incl.
  mixed) are split into (detailed ethnicity, citizenship) pairs with weight N[d,c] / N[all, C(c)] x cit_SA[C(c)]
  where N is F5066 (State) and cit_SA the SA's citizenship counts (Ireland, UK, Poland, India, other EU, rest of
  world, not stated). This is a second variable from the same census (rule 8).
- (d, c) -> leaf: Roma -> `eeu.roma`, Arab -> `mena.arab_unspecified`, Chinese -> `eas.han.unspecified`,
  other White by the citizenship country's European groups (Irish citizens and aggregates ->
  `nwe.european_unspecified`), Indian citizens of Indian/Pakistani/Bangladeshi background -> origin_mix(IND),
  others of that category -> `sas.unspecified`, Black African -> `unk.african_unspecified`, other Asian ->
  `unk.asian_unspecified`, other incl. mixed -> `mix.unspecified` (Brazilians -> pardo/afro-Brazilian).

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/IRL/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild IRL. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 52,797; grid population 5,282,607.
- Largest groups, source share vs built share (%): `nwe.irish` 76.57 / 76.53; `unk.unspecified` 6.16 / 6.18; `nwe.european_unspecified` 3.73 / 3.73; `eeu.polish` 1.74 / 1.74; `unk.african_unspecified` 1.31 / 1.31; `mix.unspecified` 1.08 / 1.09; `nwe.british_unspecified` 1.0 / 1.0; `sas.unspecified` 0.86 / 0.86.
- Largest differences (source vs built, %): `nwe.irish` 76.57 / 76.53; `unk.unspecified` 6.16 / 6.18; `nwe.european_unspecified` 3.73 / 3.73. All within 1 percentage point.
- still_unlabelled_pop: 2.3486249446868896; units without cells: 56; counts for unknown units: None; population given the national mix: None; unmatched source units: n/a.
