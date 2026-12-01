# Austria (AUT)

Source: Eurostat Census 2021 population grid V3 (Austrian cells from Statistik Austria); Eurostat migr_pop3ctb AT 2021.

## Method
- As BEL: 1 km cell born in Austria / other EU / elsewhere; foreign-born split nationally by country of birth.
- Born in Austria -> `nwe.austrian` (residual). Small cells use the 10 km composition.

## Problems
- National (not municipal) origin mix; Statistik Austria's municipal country-of-birth tables were not fetched.
- Autochthonous minorities (Burgenland Croats, Carinthian Slovenes, Hungarians, Roma) not counted (rule 8).

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/AUT/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild AUT. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 90,706; grid population 9,114,634.
- Largest groups, source share vs built share (%): `nwe.austrian` 79.42 / 79.27; `nwe.german_people` 2.62 / 2.64; `eeu.serb` 2.21 / 2.23; `iac.turkish` 1.55 / 1.56; `eeu.romanian` 1.46 / 1.46; `eeu.hungarian_people` 1.12 / 1.13; `eeu.bosniak` 1.1 / 1.11; `eeu.croat` 0.93 / 0.94.
- Largest differences (source vs built, %): `nwe.austrian` 79.42 / 79.27; `eeu.serb` 2.21 / 2.23; `nwe.german_people` 2.62 / 2.64. All within 1 percentage point.
- still_unlabelled_pop: 2237.14111328125; units without cells: 12; counts for unknown units: None; population given the national mix: None; unmatched source units: n/a.

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Proposed override AUT/RUS (Chechen 0.5, from ÖIF and press estimates of 30,000-35,000 Chechens) is included in the non-EU birthplace group.
