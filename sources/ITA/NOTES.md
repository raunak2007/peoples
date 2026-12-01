# Italy (ITA)

Source: ISTAT RCS, resident population 1 January 2025 by comune and single citizenship (CC BY 4.0).

## Method
- Unit: comune (7,896), ISTAT generalised boundaries 1 Jan 2025; rescaled per province (COD_UTS).
- Italian citizens -> `seu.italian_people` (residual); each foreign citizenship -> origin mix. Stateless and
  Vatican -> `unk.foreign_unspecified`.

## Decisions
- Citizenship (D-008) rather than country of birth: the birth file counts ~1M Italians born abroad (oriundi
  from Argentina, Brazil, Venezuela, Switzerland, Germany; Istrian and Libyan Italians). Using citizenship avoids
  needing oriundi overrides; naturalised Italians (~1.6M since 2002) go to the residual instead.
- Historic minorities not counted (rule 8). A later improvement: South Tyrol's 2011/2024 language-group
  declarations (ASTAT) by Gemeinde would add `nwe.south_tyrolean` and `seu.ladin` with counts.
- Note: the Tier 4 build had Sardinian/Friulian/Greek/Arbëreshë shares from EPR; this adapter drops them.

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/ITA/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild ITA. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 592,679; grid population 59,250,593.
- Largest groups, source share vs built share (%): `seu.italian_people` 90.89 / 90.89; `eeu.romanian` 1.63 / 1.63; `seu.albanian_people` 0.65 / 0.65; `eas.han.unspecified` 0.5 / 0.5; `mena.moroccan_arab` 0.42 / 0.42; `eeu.ukrainian` 0.4 / 0.4; `sas.bengali` 0.38 / 0.38; `mena.egyptian.unspecified` 0.27 / 0.27.
- Largest differences (source vs built, %): `eeu.romanian` 1.63 / 1.63; `seu.albanian_people` 0.65 / 0.65; `sas.bengali` 0.38 / 0.38. All within 1 percentage point.
- still_unlabelled_pop: 0.0; units without cells: None; counts for unknown units: None; population given the national mix: None; unmatched source units: [].

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Not done: German- and Ladin-speaking South Tyroleans, Slovenes of Friuli-Venezia Giulia, Rom and Sinti citizens (overlays proposed); Indian (mostly Punjabi), Nigerian (mostly Edo) and Romanian (few Hungarians) diaspora mixes (no citable split).
