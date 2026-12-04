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

## NUTS 3 regional mix (city detail, 4 Dec 2026)
- `pipeline.nuts3mix`: each of the 25 NUTS 3 regions splits its grid EU-born and non-EU-born into
  countries by its own foreign citizens (Eurostat census 2021 `cens_21ctz_r3`, in
  `data/raw/eurostat_fine/`), by IPF to the region's grid totals and the national migr_pop1ctz 2021
  counts (so national country totals are unchanged). Cells are assigned to NUTS 3 by centre (GISCO
  NUTS 2021). Each country's ethnic mix comes from the new `crosswalk.csv` blocks `PT|C|<ISO3>`
  (origin_mix, leaves >= 0.1% of the origin, renormalised per origin). The old class rows `PT|EU_OTH`
  and `PT|OTH` are still written but no longer used.
- Citizenship stays the proxy: `cens_21cob_r3` has country of birth per NUTS 3 too, but would give
  157,000 Angola-born and 65,000 Mozambique-born (mostly retornados) the Angolan / Mozambican mix.
- `crosswalk.csv` was regenerated (`python3 sources/PRT/adapter.py crosswalk`). The refresh of the
  origin mixes alone (old class rows, old vs new) moves Han -86% (China's build splits Han), Spanish
  -48% (Spain's build has Catalans, Andalusians ...), Germans +24%, Italians -9%, Ovimbundu -17%;
  dropping the class-level tail cut (REST_MIN) lowers the other non-EU groups by ~4%.

### Verification (build 4 Dec 2026)
- Final totals vs the 3 Dec build: Portuguese +0.1%, Pardo Brazilians -0.3%, White Brazilians +0.1%,
  Cape Verdeans -3.2%, English -1.0%, Ukrainians -1.4%, Romanians +1.1%, Hindi +2.2%, Bengali -1.1%;
  Italians -11.5%, Spanish -47%, Han -86%, Germans +22% (mix refresh, above).
- Regional distribution of dots vs the census citizenship table (index of dissimilarity across the
  25 NUTS 3, before -> after): Cape Verdeans 0.36 -> 0.06 (Lisbon AML 47 -> 79% of them, census
  81%), English 0.52 -> 0.21 (Algarve 7 -> 29%, census 49% of UK citizens), Ukrainians 0.23 -> 0.12,
  South Asians 0.24 -> 0.14, Brazilians 0.08 -> 0.08.
- Build 56 s (was 13 s), peak RSS 2.3 GB.
