# Germany (DEU)

Source: Zensus 2022 (reference date 15 May 2022), Destatis Gitterdaten, dl-de/by-2-0.

## Method
- Unit: INSPIRE 1 km grid cell (210,556 populated), rescaled to the grid per 10 km cell.
- Citizenship groups (Germany, EU27, other Europe, rest of world, other/stateless) and 12 named countries
  (BA, GR, IT, KZ, HR, NL, AT, PL, RO, RU, TR, UA) on the same cells. German citizens -> `nwe.german_people`
  (residual). Named countries -> origin mix. Group remainders (EU27 minus 7 named, other Europe minus BA/RU/TR/UA,
  rest of world minus KZ) are split by Eurostat migr_pop1ctz DE 2022 (national; Syria, Afghanistan, Iraq,
  Bulgaria, Hungary, Kosovo, Serbia... ) and combined mixes are pruned at 0.1% of the remainder.
- Cells under 50 people (and cells with all categories zeroed) take their 10 km cell's composition:
  the grid's secrecy procedure sets small values to zero ("Genau Null oder auf Null geändert").
- Rows under 0.1 person per cell and group are pooled per 10 km cell (memory).

## Decisions
- Citizenship rather than birthplace (Geburtsland groups exist but carry no country detail): Aussiedler and
  Spätaussiedler are German citizens and so already in the German residual; no override needed (R6).
- The 100 m grid was not used: most foreign counts are zeroed at 100 m.
- Gemeinde tables with Einwanderungsgeschichte (migration background) need a Zensusdatenbank account
  (GENESIS API 401 for the guest account), so the second generation and naturalised Germans are invisible.

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/DEU/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild DEU. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 843,885; grid population 84,408,542.
- Largest groups, source share vs built share (%): `nwe.german_people` 86.76 / 86.8; `iac.turkish` 1.24 / 1.24; `mena.syrian` 0.96 / 0.95; `eeu.polish` 0.87 / 0.87; `eeu.romanian` 0.83 / 0.83; `seu.italian_people` 0.68 / 0.68; `eeu.ukrainian` 0.63 / 0.63; `eeu.croat` 0.49 / 0.49.
- Largest differences (source vs built, %): `nwe.german_people` 86.76 / 86.8; `mena.syrian` 0.96 / 0.95; `eeu.croat` 0.49 / 0.49. All within 1 percentage point.
- still_unlabelled_pop: 379.25372314453125; units without cells: 43; counts for unknown units: None; population given the national mix: None; unmatched source units: n/a.

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Generated WITHOUT the DEU Aussiedler overrides (KAZ, RUS, POL, ROU, KGZ, German share of UKR): this table counts foreign citizens, and (Spät-)Aussiedler are German citizens. adapter.py mix_for() passes destination='DEU', so a plain `adapter.py crosswalk` run would apply them; see europe_notes.md section 1. The Aussiedler overrides still apply in the second-generation overlay (Mikrozensus migration background), where they belong.
