# Denmark (DNK)

Source: Statistics Denmark FOLK1C, 1 January 2025 (2025Q1). Units: GISCO LAU 2024 (98 kommuner + Christiansø).

## Method
- Country of origin (own birth country for immigrants, parents' for descendants) per kommune; persons of
  Danish origin -> `nwe.danish` (residual). Greenland and Faroe Islands use their own builds (Kalaallit, Faroese).

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/DNK/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild DNK. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 59,873; grid population 5,990,921.
- Largest groups, source share vs built share (%): `nwe.danish` 83.7 / 83.8; `eeu.polish` 0.98 / 0.98; `iac.turkish` 0.89 / 0.88; `eeu.romanian` 0.72 / 0.72; `nwe.german_people` 0.7 / 0.7; `eeu.ukrainian` 0.68 / 0.68; `mena.syrian` 0.68 / 0.68; `mena.iraqi_arab` 0.48 / 0.48.
- Largest differences (source vs built, %): `nwe.danish` 83.7 / 83.8; `iac.turkish` 0.89 / 0.88; `mena.iraqi_arab` 0.48 / 0.48. All within 1 percentage point.
- still_unlabelled_pop: 0.0; units without cells: None; counts for unknown units: None; population given the national mix: None; unmatched source units: [].

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Not done: Faroe- and Greenland-born (below the 50,000 bar); Sri Lankan Tamil share (no citable source); former Soviet Union / Yugoslavia / Czechoslovakia rows (left unsplit).

## Copenhagen roder (city detail, 3 Dec 2026)
- Copenhagen (101) is split into its 400 roder (statistical districts, ~1,700 people) with
  `pipeline.finesplit.disaggregate`, by Københavns Kommune's statistikbank KKBEF3 (population by
  rode and citizenship, 2025K1: Danish / Western / non-Western countries). Persons of Danish origin
  follow Danish citizens, Western origins (DST list, `taxonomy/country_groups.csv` dst_western)
  follow Western citizens, non-Western origins and former states follow non-Western citizens;
  "not stated" and stateless follow the total. Copenhagen = rescale_group.
- Citizenship is a proxy: naturalised immigrants and most descendants hold Danish citizenship and
  live where non-citizen compatriots live only on average. The KKBEF3 web table was fetched with a
  form POST (statbank5a has no API); the CSV keeps its thousands separators ("1 080").
- 101~rest: part of the GISCO Copenhagen polygon outside every rode (harbour, Amager Fælled); its
  ~8,100 grid people are drawn in Copenhagen's counted roder.
- Not used: Statistics Denmark KMSTA001 (sogn x herkomst, whole country, downloaded in
  `data/raw/dnk/city/`), because parish polygons (DAGI via Dataforsyningen) need a token. With a
  token it would split every kommune (Aarhus, Odense ...) by true origin (herkomst).
- Check (build 2026-12-03): stage counts by group identical. Share of non-Western-origin dots by
  bydel vs non-Western citizens: correlation 0.97 (before -0.38); Brønshøj-Husum 24.4%,
  Bispebjerg 17.9%, Amager Vest 18.4% vs Indre By 9.3%, Østerbro 9.8%. D across roder 0.26 -> 0.36.

## All kommuner by parish (city detail audit 2, 4 Dec 2026)
- Every kommune except Copenhagen now places its dots by parish (sogn), with `refine_fine`
  (`fine_labels` / `fine_counts`, `pipeline/build.py`): the kommune counts, units, rescaling and
  overlays are unchanged; after the overlays each kommune's people of a group are spread over the
  kommune's parishes by Statistics Denmark KMSTA001 (1 January 2026, sogn x herkomst).
- Weights: w[parish, leaf] = sum over origin country c and herkomst h (immigrant / descendant) of
  N_K[c, h] x(leaf | c) F[parish, k] / F[K, k], with k = immigrants or descendants from Western or
  non-Western countries (DST list, `country_groups.csv` dst_western) and persons of Danish origin
  for the residual; N from FOLK1C 2025Q1 by herkomst. "Not stated" and stateless follow the parish
  population.
- Parish polygons: DAGI sogneinddeling 2026 (2,097, `data/raw/dnk/fine/dagi_sogne_2026.gpkg`, GeoInfo
  ArcGIS mirror of Datafordeler; 2.5% invalid polygons, made valid). Each parish is assigned to the
  kommune of its representative point; 2,040 parishes outside Copenhagen carry weights.
- Copenhagen keeps its 400 roder (finer than its ~57 parishes); its cells get no parish label, so
  its dots are placed as before.
- Check (build 2026-12-04): stage counts and final totals identical to the previous build (all 44
  groups of 5,000+). Parish shares of non-Western immigrants + descendants (leaves with 80%+ of their
  people from non-Western origins) against KMSTA001, parishes of 500+: Aarhus D 0.371 (source 0.380,
  before 0, corr 1.00), range 2.1-54.3% (source 1.9-56.9%), Gellerup 54%, Ravnsbjerg 44%; Odense D
  0.302 (0.314); Aalborg 0.288 (0.293); Esbjerg 0.312 (0.320). Build 34 s, peak 1.9 GB.
