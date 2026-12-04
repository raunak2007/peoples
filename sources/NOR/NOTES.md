# Norway (NOR)

Source: SSB 09817 (immigrants and Norwegian-born to immigrant parents by country background) and 07459
(population), 1 January 2024. Units: GISCO LAU 2024 (357 kommuner, 2024 codes).

## Method
- Country background counts per kommune (scaled to the published total, as SSB rounds 1s and 2s to 0 or 3);
  everyone else -> `nwe.norwegian` (residual). Oslo is split into bydeler (below).

## Decisions
- Second generation counted; third generation and children of one Norwegian-born parent are residual.
- Sámi and Kven not counted (rule 8).

## Crosswalk

`crosswalk.csv` is generated, not hand-written: `python3 sources/NOR/adapter.py crosswalk` writes one
row per (source category, taxonomy leaf) with the origin country's ethnic mix from this project's own
build of that country (`pipeline.origin.origin_mix`, which also applies `taxonomy/diaspora_overrides.csv`).
Re-run it after origin countries are rebuilt (mixes change), then rebuild NOR. Origins with no build
yet use a single leaf or a cited national split (FALLBACK in adapter.py; e.g. Brazil: IBGE 2022
cor ou raça; Peru: INEI 2017; Ecuador: INEC 2022); tiny territories with no build go to
`unk.foreign_unspecified`.

## Verification (build of 2026-12-01)

- Dots: 55,934; grid population 5,600,242.
- Largest groups, source share vs built share (%): `nwe.norwegian` 79.24 / 79.25; `eeu.polish` 2.33 / 2.33; `eeu.ukrainian` 0.99 / 0.99; `horn.somali` 0.81 / 0.81; `eeu.russian` 0.78 / 0.78; `eeu.lithuanian` 0.78 / 0.78; `mena.syrian` 0.73 / 0.73; `nwe.swedish` 0.63 / 0.63.
- Largest differences (source vs built, %): `nwe.norwegian` 79.24 / 79.25; `eeu.polish` 2.33 / 2.33; `eeu.ukrainian` 0.99 / 0.99. All within 1 percentage point.
- still_unlabelled_pop: 0.23952899873256683; units without cells: None; counts for unknown units: None; population given the national mix: 0.23952900037875224; unmatched source units: [].

## Audit 5 (1 Dec 2026)

`crosswalk.csv` regenerated with `write_crosswalk()` against the current origin-country builds and `taxonomy/diaspora_overrides.csv` plus the proposed `taxonomy/proposed/europe_overrides.csv` (audit 5). Rows without an origin-mix note were not changed. This removes stale origin mixes from before the audit 3-4 country fixes (Albania 8% Greek / 6.5% Aromanian, Venezuela 12.6% Afro-Venezuelan, Bolivia 31% Quechua, São Tomé 'Fang', old Guinea-Bissau, Turkey 4.6% 'Arab (Turkey)'), and gives Ukrainian citizens/refugees the Razumkov 2017 mix (Ukrainian 0.92, Russian 0.06) instead of the 2001 census (Russian 0.18). Confidence of the affected rows is unchanged (medium for named countries). Not done: Sámi (overlay proposed); Sri Lankan Tamil share (no citable source).

## Oslo bydeler (city detail, 3 Dec 2026)
- Oslo's kommune counts are split over its 15 bydeler + Sentrum + Marka with
  `pipeline.finesplit.disaggregate`, by SSB 13882 (immigrants + Norwegian-born to immigrant parents
  by world region, 2026): each background country follows its SSB world region
  (`taxonomy/country_groups.csv`, column ssb_world_region: G11 Nordic, G12 EU/EFTA to 2004 + UK,
  G13 new EU, G14 USA/Canada, G15 Australia/NZ, G21 Europe outside the EU (incl. Turkey), G22
  Africa, G23 Asia, G24 Latin America, G25 Oceania; G91 stateless, G92 unknown), and the
  residual Norwegians follow the bydel's population minus immigrants and their children.
- Bydel populations: Oslo kommune BEF024 (2026, delbydeler summed to bydel); Sentrum and Marka
  (lumped with "no address" in BEF024) from 13882's population shares (Personer / Andel).
- Polygons: SSB grunnkretser 2026 for Oslo (Kartverket WFS, `oslo_grunnkretser_2026.geojson`,
  591) dissolved by the KLASS correspondence bydel 2020 - grunnkrets 2026 (table 2815).
- Not done: delbydeler (98, BEF028, 3 groups). Oslo kommune's delbydel - grunnkrets key was not
  found (the kommune geoserver is unreachable here and grunnkrets names match only half the
  delbydel names). Bergen, Trondheim, Stavanger: nothing finer than kommune in Statbank.
- Check (build 2026-12-03): stage counts by group within 0.004% of before. Correlation of dot
  shares by bydel with 13882: Somali vs Africa-background 0.97 (before 0.51), Polish vs new-EU
  0.97 (before -0.11), Norwegian vs residual 0.999 (before -0.26). Somali dots: Stovner 4.6%,
  Søndre Nordstrand 4.3%, Grorud 4.3% vs Vestre Aker 0.6%, Ullern 0.6%.

## Bergen, Trondheim, Stavanger by bydel (city detail audit 2, 4 Dec 2026)
- SSB 11366 (population by bydel and citizenship, 264 citizenships, 1 January 2026) splits the
  kommune counts of Bergen (8 bydeler), Trondheim (4) and Stavanger (9) with
  `pipeline.finesplit.disaggregate` (approach B, as Oslo): each background country follows its own
  citizens in the kommune where the kommune has at least 50 of them (`C<code>`), else its SSB world
  region's citizens, else all foreign citizens; the residual Norwegians follow Norwegian citizens.
  People with an unknown bydel (code ..99, 224-432 per city) are left out of the shares.
- Polygons: Kartverket grunnkretser 2026 for the three kommuner (`sources/NOR/fetch_city.py`; 363,
  468, 247 grunnkretser, all in the KLASS bydel correspondence) dissolved by bydel. Grid population
  per bydel within 3% of 11366 (Østbyen 0.97, Midtbyen 1.02).
- Citizenship is a proxy: groups with few non-naturalised citizens (Somali, Eritrean, Vietnamese)
  fall back to their world region (Africa, Asia).
- Check (build 2026-12-04): stage totals by group within 0.02%; final totals within 1% for 50 of
  51 groups of 5,000+ (Tagalog +3.8%, 300 people: dot noise). Bydel shares vs 11366 citizens:
  Polish corr 0.999 in all three cities (Arna 6.4% vs 5.4% Polish citizens; Finnøy 6.3% vs 4.9%),
  Lithuanian 0.999-1.000, Ukrainian 0.98-1.00; D across bydeler 0 -> 0.12 (Bergen Polish; source
  0.13). Build 44 s, peak 1.6 GB.
