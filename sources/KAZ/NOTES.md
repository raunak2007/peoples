# Kazakhstan (KAZ) notes

## Source
- BNS census 2021 collection "population by ethnic group, settlement and age" (published
  2025-11-28), table 2.1: 45 ethnic groups + not stated + other, for each KATO unit (levels 0
  country, 1 region, 2 district/city administration, 3 rural okrug, 4 settlement). "Other" is a
  formula cell (total minus listed) — read with cached values.
- Checks: each row's groups sum to its total; the 17 regions add up to the national row.

## Units (city detail, 4 Dec 2026; before: 17 regions + GREG)
- Units are the 218 level-2 rows (districts and city administrations, "Г.А."), the three cities of
  republican significance as one unit each: 205 units. No polygons with KATO codes exist, so the
  units are built from the settlements (`locate`, `cell_labels`):
  - every level-4 settlement is looked up in GeoNames (KZ dump, feature class P, all alternate
    names; names normalised: type prefixes с./п./г./ст./рзд. ..., "им.", ё->е, punctuation)
    inside its region (ADM1 + 10 km). Each district's anchor is the median of its settlements
    with a unique match; every settlement takes its candidate nearest the anchor (<= 150 km).
    A second pass accepts similar names (difflib ratio >= 0.8) within 60 km of the anchor.
    Aliases: Байконыр -> Байконур, Косшы -> Тайтобе. Settlements under a city administration
    named "... район" (Aktobe, Karaganda city districts) take the city's name.
    Result: 4,720 of 7,049 settlements, 87.8% of the settlement population; every district has one.
  - every populated WorldPop cell takes the located settlement of its region with the smallest
    distance minus radius, radius = 0.6 km x sqrt(population / 1000), at most 20 km, doubled on
    built-up cells (25+ people per 100 m) for towns; the unit is that settlement's district.
    Nur-Sultan and Almaty cells (ADM1 polygons) are their city; Shymkent is a point in KZ-YUZ.
  - `rescale_group` = ADM1 region (D-014): the census split between districts is kept, the grid
    only scales each region.
- Fine placement: the settlement counts (level 4, 45 groups) are the weights for
  `pipeline.build.refine_fine`; settlements not located add nothing to the weights.

## Crosswalk
- Турки -> `iac.meskhetian_turk` (Kazakhstan's Turks are Meskhetian deportees); Греки ->
  `seu.pontic_greek`; Корейцы -> `eas.korean_people` (Koryo-saram); Дунгане -> `eas.hui`.
- Цыгане (4,200) -> `eeu.roma`, census count, undercounted (includes Central Asian Lyuli).

## Verification (build 2026-12-01)
- Kazakhs 70.5% (census 70.35%), Russians 15.4% (15.5%), Uzbeks 3.24% (3.20%), Ukrainians 1.99%
  (2.02%), Uyghurs 1.53% (1.51%). All within 0.2 pp.

## Verification (build 2026-12-04, district units)
- Totals within ±1% of the region build for every group of 0.05%+ (Ingush, Armenians, Pontic
  Greeks +1.6-2.3%: dot noise).
- D across the 205 districts equals the census's (Russians 0.444 vs 0.445; region + GREG build 0.485;
  Germans 0.466 vs 0.468, was 0.559). Sairam district 66% Uzbek (census 65.9%; region build 15%),
  Uygur district 56% Uyghur (55.4%; 73%), Karaganda city 33% Russian (32.8%; 43%).
- Inside districts, settlement shares from dots follow the table (correlation 0.98-1.00 in Sairam,
  Saryagash, Keles, Uygur, Panfilov, Enbekshikazakh and Kostanay districts).
