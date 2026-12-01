# Puerto Rico — notes

WorldPop grids Puerto Rico on its own (`pri_pop_2025.tif`), so it has its own adapter, which reuses
the United States code (`sources/USA/adapter.py`: `build({"72"}, pr=True)`) and raw files
(`data/raw/usa/`: Detailed DHC-A PR-TRACT/PR-COUNTY/PR-STATE rows, `pl/pr2020.pl.zip`, tract
boundaries). `crosswalk.csv` is written by `sources/USA/build_crosswalk.py` (the US crosswalk without
the ACS rows, plus two Puerto Rico rows). Read `sources/USA/NOTES.md` for the method.

## Puerto Rico rule

95.5% of residents are of Puerto Rican origin, so the US rule (Hispanic people by origin) would give
the whole island one leaf. Race is the only differentiator, and the taxonomy has Puerto Rico race
leaves. People of Puerto Rican origin in each tract are split by the tract's Hispanic race shares
(P1 minus P2; no origin-by-race table exists at tract):

- White alone → edn.white_pri
- Black alone → afd.afro_puerto_rican
- Some Other Race, two or more races, Asian, NHPI → mix.puerto_rican
- American Indian alone → AIAN tribes (Taíno etc.), as in the US adapter.

Puerto Ricans on the mainland all go to mix.puerto_rican (rule 5 is kept at leaf-family level only).
No ACS ancestry split (not needed; the few non-Hispanic White residents stay edn.white_usa).

## Results (build 2026-12-01)

32,451 dots; grid 3.24 M (2025) vs census 3.29 M (2020). Rescaled by municipio (ratio ≈ 0.986
everywhere). still_unlabelled_pop 1.6.

| Leaf | Map | Census 2020 |
|---|---|---|
| mix.puerto_rican + edn.white_pri + afd.afro_puerto_rican | 95.48% | 95.53% Puerto Rican origin |
| edn.white_pri | 15.81% | 17.06% White alone (all origins) |
| afd.afro_puerto_rican | 6.56% | 6.96% Black alone (all origins) |
| mix.mestizo_dom | 1.58% | 1.63% Dominican origin |
| ind.taino + other AIAN | 0.5% | 0.54% AIAN alone |

The White and Black leaves are below the census race totals because only people of Puerto Rican
origin are split by race; White and Black people of other origins keep their origin leaf.
