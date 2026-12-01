# Portugal (PRT)

Source: Eurostat Census 2021 population grid V3 (Portuguese cells from INE); Eurostat migr_pop1ctz PT 2021.

## Method
- As BEL: 1 km cell born in Portugal / EU / elsewhere; born in Portugal -> `seu.portuguese` (residual).
- Portugal reports no country-of-birth detail to Eurostat (migr_pop3ctb empty for 2019-2024), so the foreign-born
  are split by the national mix of foreign citizens (migr_pop1ctz 2021).

## Problems
- Retornados and emigrants' children born abroad with Portuguese nationality (Angola, Mozambique, France,
  Venezuela, Brazil) are in the foreign-born count and receive the foreign-citizen mix: the Portuguese share is
  understated by up to ~3 points (foreign-born 10.5% vs ~5.4% foreign citizens). A cited override or INE's own
  census tables (country of birth by nationality) would fix this.

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/PRT/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild PRT. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 104,151; grid population 10,419,834.
- Largest groups, source share vs built share (%): `seu.portuguese` 89.5 / 89.48; `mix.pardo_bra` 1.53 / 1.53; `edn.branco_bra` 1.48 / 1.48; `nwe.british_unspecified` 0.68 / 0.68; `mix.cape_verdean` 0.62 / 0.62; `eeu.ukrainian` 0.41 / 0.41; `eas.han.unspecified` 0.37 / 0.37; `seu.italian_people` 0.36 / 0.36.
- Largest differences (source vs built, %): `seu.portuguese` 89.5 / 89.48; `seu.italian_people` 0.36 / 0.36; `eeu.romanian` 0.34 / 0.34. All within 1 percentage point.
- still_unlabelled_pop: 99.88933563232422; units without cells: 16; counts for unknown units: None; population given the national mix: None; unmatched source units: n/a.

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Fang (São Tomé) and the old Guinea-Bissau mix are gone. Not done: Roma (overlay proposed; INE ICOT 2023); White Brazilians shown as Spanish is fixed by D-041 (owner) at the next build.
