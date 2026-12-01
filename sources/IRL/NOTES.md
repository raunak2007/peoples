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

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Then edited by hand (audit 5): Black African of every citizenship -> the African groups of the sub-Saharan origins in UN DESA 2024 (South Africa excluded: South Africa-born residents are mostly White; this removed about 21,000 Zulu/Xhosa/Tswana/Sotho); Indian/Pakistani/Bangladeshi -> split by UN DESA stock of India, Pakistan and Bangladesh (was 'Indo-Aryan South Asian, unspecified', 1.2%); 'Any other White' of Irish, UK, dual/no/unknown, other-EU and rest-of-Europe citizenship -> the European groups of the matching UN DESA origins (was 'European, unspecified', 3.9%). Low confidence: UN DESA lists few origins for Ireland (for Africa only Nigeria).
