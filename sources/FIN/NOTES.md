# Finland (FIN, mainland)

Source: Statistics Finland StatFin 11rv (origin and background country by municipality) and 11rm (language by
municipality), 31 Dec 2025. Units: GISCO LAU 2024 (292 mainland municipalities). Åland (16 municipalities) is a
separate WorldPop country (ALA) and is excluded.

## Method
- Foreign background (by background country, i.e. parents' birth country) -> origin mix.
- Finnish background is split by the municipality's registered mother tongue among the national languages:
  Finnish -> `nwe.finnish`, Swedish -> `nwe.finland_swede`, Sámi -> `nwe.sami_people` (basis language). The
  register language is self-reported and is the only count of Finland Swedes and Sámi.

## Decisions
- Former Soviet Union background (~115,000: Russians, Estonians, Ingrian Finn returnees) -> `eeu.unspecified`;
  splitting it (e.g. Ingrian Finns as co-ethnic returnees, R6) needs a cited source.

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/FIN/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild FIN. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 55,950; grid population 5,591,885.
- Largest groups, source share vs built share (%): `nwe.finnish` 84.16 / 84.37; `nwe.finland_swede` 4.59 / 4.6; `eeu.unspecified` 2.05 / 2.03; `nwe.estonian` 0.65 / 0.64; `eeu.russian` 0.54 / 0.53; `horn.somali` 0.51 / 0.49; `mena.iraqi_arab` 0.45 / 0.44; `eeu.ukrainian` 0.37 / 0.37.
- Largest differences (source vs built, %): `nwe.finnish` 84.16 / 84.37; `horn.somali` 0.51 / 0.49; `eeu.unspecified` 2.05 / 2.03. All within 1 percentage point.
- still_unlabelled_pop: 0.027737000957131386; units without cells: None; counts for unknown units: None; population given the national mix: 1617.9867999729468; unmatched source units: [].

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Not done: the 'former Soviet Union' row (about 113,000, `eeu.unspecified`) needs Statistics Finland's language x background table; UN DESA successor-state weights for Finland are unusable (see europe_notes.md).
