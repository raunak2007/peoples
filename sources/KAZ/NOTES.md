# Kazakhstan (KAZ) notes

## Source
- BNS census 2021 collection "population by ethnic group, settlement and age" (published
  2025-11-28), table 2.1: 45 ethnic groups + not stated + other, for each KATO unit (levels 0
  country, 1 region, 2 district/city administration, 3 rural okrug, 4 settlement). "Other" is a
  formula cell (total minus listed) — read with cached values.
- Checks: each row's groups sum to its total; the 17 regions add up to the national row.

## Units
- Regions (level 1) with geoBoundaries ADM1 (OSM 2017). Shymkent city (KATO 79) is merged into
  South Kazakhstan (KZ-YUZ), which in 2017 contained it; census-date Turkestan oblast = rest of
  KZ-YUZ. Placement inside regions by `model_regions` (D-020).
- Improvement path: district polygons with KATO codes (not found openly) would allow the 235
  level-2 units.

## Crosswalk
- Турки -> `iac.meskhetian_turk` (Kazakhstan's Turks are Meskhetian deportees); Греки ->
  `seu.pontic_greek`; Корейцы -> `eas.korean_people` (Koryo-saram); Дунгане -> `eas.hui`.
- Цыгане (4,200) -> `eeu.roma`, census count, undercounted (includes Central Asian Lyuli).

## Verification (build 2026-12-01)
- Kazakhs 70.5% (census 70.35%), Russians 15.4% (15.5%), Uzbeks 3.24% (3.20%), Ukrainians 1.99%
  (2.02%), Uyghurs 1.53% (1.51%). All within 0.2 pp.
