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
