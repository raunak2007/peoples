# Czechia (CZE) notes

## Source
- ČSÚ open data `sldb2021_narodnost.csv` (79 nationalities, "<X> celkem" = everyone who gave X
  alone or with another nationality; plus the population total) for every territorial level.
  Municipalities (uzemi_cis 43): 6,254, population 10,524,167.
- Not stated is derived per municipality as population minus answers (see source.yaml). The
  "single nationality" counts exist only in the ČSÚ public database (VDB), not fetched.

## Boundaries
- ČÚZK RÚIAN state SHP (OBCE_P, S-JTSK), exact code match for all 6,254; 4 newer municipalities
  (503941, 545422, 555177, 592935) left out. rescale_group = LAU1 (okres).

## Crosswalk
- Moravská/Slezská/Československá/Evropská kept as their own leaves (self-identification).
- National-origin answers (American, Canadian, Australian, Belgian, Swiss, Indian, Iraqi) to the
  country's unspecified/majority leaves.

## Verification (build 2026-12-01)
- Czech 60.97% (answers / population 60.96%), Moravian 5.28% (5.29%), Slovak 1.55% (1.54%),
  Ukrainian 0.89% (0.88%), Vietnamese 0.37% (0.37%), not stated 27.5% (derived).

## City parts (city detail, 3 Dec 2026)
- The eight cities that have městské části / obvody are split into them: uzemi_cis 44 of the same
  file (142 parts: Prague 57, Brno 29, Ostrava 23, Plzeň 10, Opava 9, Pardubice 8, Ústí nad Labem 4,
  Liberec 2). Their populations and answers sum exactly to the city rows. "Not stated" is derived
  per part with the same rule. Unit ids `M<kod>`; rescale_group = the city's okres (unchanged).
- Polygons: RÚIAN layer 8 (MestskyObvodMestskaCast) from the ČÚZK ArcGIS REST service
  (`data/raw/cze/city/momc_ruian.geojson`, 142 features, matched on code). The ČÚZK SHP/VFR
  downloads were too slow from this machine (a few KB/s); the REST query took seconds.
- Check (build 2026-12-03): stage counts by group identical to before. Final stats differ by up to
  9% for groups of 10-20k people (Czechoslovak 20.3k -> 18.5k): that is resolve's whole-dot draw
  of the 2.99M non-answers, which now runs per city part (±1 SD ≈ 7% for a 200-dot group).
  Vietnamese share of dots in Prague parts, after (census): Praha 11 2.8% (1.6), Praha 12 2.6
  (1.8), Praha 1 2.0 (1.4), Praha 4 1.2 (1.0), Praha 6 0.3 (0.3), Praha 10 0.3 (0.4); before, every
  part showed 0.7-1.2%.
