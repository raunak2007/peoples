# Spain (ESP)

Source: INE Estadística del Padrón Continuo, 1 January 2022 (the last year with municipal nationality detail).

## Method
- Unit: municipio (8,131), GISCO LAU 2022; rescaled per province.
- 52 provincial tables "Población por sexo, municipios y nacionalidad (principales nacionalidades)" from the
  INE Tempus API (parsed into data/interim/ESP/padron_nacionalidad_2022.parquet).
- Spanish nationals -> `seu.spanish` (residual). 28 named nationalities -> origin mix. Continental remainders
  (Europe, Africa, America, Asia minus named) -> Eurostat migr_pop1ctz ES 2022 national split.
  "Oceanía y apátridas" -> `unk.foreign_unspecified`.

## Decisions
- Basque, Catalan, Galician and Gitano are not counted by any source: they stay in `seu.spanish` (rule 8, brief
  section 5, coordinator instruction). The Tier 4 build had given 28% of Spain to Catalan/Galician/Basque/Gitano.
- Nationality rather than birthplace: the birthplace table includes ~800,000 Spaniards born abroad.

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/ESP/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild ESP. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 479,068; grid population 47,905,166.
- Largest groups, source share vs built share (%): `seu.spanish` 88.33 / 88.26; `eeu.romanian` 1.22 / 1.21; `mena.moroccan_arab` 1.11 / 1.11; `mix.mestizo_col` 0.59 / 0.59; `seu.italian_people` 0.57 / 0.58; `nwe.british_unspecified` 0.46 / 0.46; `eas.han.unspecified` 0.45 / 0.45; `mix.mestizo_hnd` 0.31 / 0.31.
- Largest differences (source vs built, %): `seu.spanish` 88.33 / 88.26; `seu.italian_people` 0.57 / 0.58; `mena.moroccan_arab` 1.11 / 1.11. All within 1 percentage point.
- still_unlabelled_pop: 4.092597007751465; units without cells: None; counts for unknown units: None; population given the national mix: None; unmatched source units: [].

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries).
