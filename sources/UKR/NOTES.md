# Ukraine (UKR) notes

## Source
- All-Ukrainian Population Census 2001 (the only census since independence), table 5.1W
  "Distribution of the population by nationality and native language", permanent population,
  both sexes, all settlement types. 27 regions + Ukraine, 6 HTML pages each (25 rows per page),
  fetched from `2001.ukrcensus.gov.ua` (the `select_5` form; the `n_page` parameter is needed).
- Checks in the adapter: every region's 134 nationality rows (incl. "not stated" and "other")
  sum to its total; the 27 regions sum to the Ukraine page row by row (48,240,902).
- Raion level: the census database `database.ukrcensus.gov.ua` returns 503 from here. The region
  pages give only the top groups in thousands. So regions + `model_regions` (D-020).

## Crimea and Sevastopol
- Per the coordinator's brief: use the census that actually counted the area and say which.
  Ukraine's grid (WorldPop) contains Crimea and Sevastopol, and the RUS adapter leaves them out,
  so the 2001 Ukrainian census is used for all of Ukraine's grid, Crimea included. Russia's 2021
  census of Crimea (and Crimean Tatar / Russian / Ukrainian shifts since 2001) is not used.

## Stale
- `stale: true`: 2001 data; war since 2014 and 2022.

## Crosswalk choices
- Moldovans (258,619) and Romanians (150,989) kept separate as self-identified (brief section 5).
- Tatars (73,304) -> `tms.tatar.unspecified`; Crimean Tatars separate.
- "Peoples of India and Pakistan" (census aggregate) -> `sas.unspecified` (low).
- Greeks -> `seu.greek_people` (Azov Greeks, both Rumaiic and Urum speakers; no split).
- Cubans -> `edn.blanco_cub`, Chileans -> `mix.mestizo_chl` (national-origin answers; same rule
  as RUS).
- Implausible Siberian/Finnic counts (Oroks, Nivkh, Orochs, Izhorians, Livonians, Chuvans,
  Eskimos) kept as reported with low confidence.
- Roma: census 47,587; not rescaled (no independent estimate applied).

## Verification (build 2026-12-01)
- Shares after rescaling to the 2025 grid: Ukrainians 77.6% (census 77.8%), Russians 17.4%
  (17.3%), Belarusians 0.58% (0.6%), Moldovans 0.56% (0.5%), Crimean Tatars 0.55% (0.5%).
  All within 0.3 pp. Differences come from the 2025 grid's regional distribution.
