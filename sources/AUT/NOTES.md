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

## Vienna Zählbezirke (city detail, 3 Dec 2026)
- Approach C of the city detail audit. The Eurostat grid's EU_OTH and OTH counts are split into
  five buckets before the crosswalk: EU_OLD (EU members by 1995), EU_NEW (2004+), OTH_YU (BA, RS,
  ME, MK, XK), OTH_TR, OTH_REST. In the 354 1 km cells whose centre lies in Vienna the split comes
  from the overlapping Zählbezirke (Registerzählung 2021 `DEM_GEBSTAAT_2..6`, area-weighted); in
  all other cells from the rest of Austria (migr_pop3ctb national counts minus Vienna's). Each
  bucket has its own national country mix in `crosswalk.csv` (codes AT|EU_OLD ... AT|OTH_REST;
  the old AT|EU_OTH and AT|OTH rows are still written but no longer used).
- Grid and register agree on Vienna's non-EU-born (451,452 vs 453,382). Vienna's group 2
  (EU-14/EFTA) also holds EFTA- and UK-born, whom the grid counts as non-EU: a small mismatch.
- `crosswalk.csv` was regenerated (`python3 sources/AUT/adapter.py crosswalk`) against today's
  origin builds; that alone moves several groups (Han -84%: China's build now splits Han
  subgroups; Ukrainians +11%, Syrians -10%, Albanians +5%). The before/after check below uses the
  committed adapter with the regenerated crosswalk as "before", to isolate the Vienna change.
- Effect of the bucket split on national totals (stage counts): Serbs -4.9%, Bosniaks -5.0%,
  Turks -4.6%, Kurds -3.0%, Croats -2.5%; other groups over 20,000 within ±1.3%. Cause: the single
  national OTH mix dropped every leaf under 0.05% (REST_MIN) and renormalised, which inflated the
  big groups by about 6%; per-bucket mixes lose much less tail. Serbs now equal the
  migr_pop3ctb-based expectation (Serbia 86%, Bosnia 32% Serb) within 2%.
- Check (build 2026-12-03): dot shares by Bezirk vs Registerzählung, correlation after (before):
  Turkish+Kurdish+Zaza vs born in Turkey 0.95 (0.79), D across Bezirke 0.19 (0.10); Serb+Bosniak+
  Macedonian vs born in ex-Yugoslavia 0.97 (0.88). Favoriten 10.7% Turkish-origin dots (6.2% born
  in Turkey; the dots include Kurds and the second generation) vs Hietzing 3.7% (1.0%).
- Not done: Graz districts; a C mix for the rest of Austria (municipal country-of-birth tables).
