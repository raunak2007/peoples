# Kuwait (KWT) — notes

Census 2021 (CSB/PACI) via the GLMM database (CSB and PACI hosts reset or time out from here).
Kuwaiti/non-Kuwaiti by governorate (table 9764) and nationality group by governorate (9766).
Non-Kuwaiti GCC = "GCC countries" minus Kuwaitis. Groups are continental aggregates → aggregate
leaves (Asian → `unk.asian_unspecified`, Arab and other GCC → `mena.arab_unspecified`, ...).
"Not stated" governorate (4,578) dropped. Six governorates placed with model_regions.
Check: Kuwaiti 33.97 vs 33.97, Asian 36.50 vs 36.8, Arab+GCC 27.82 vs 27.6.
The census fell in a low point (2.90 M non-Kuwaitis vs 3.32 M in 2024); the grid rescaling keeps
the 2021 shares. Upgrade: PACI publishes population by nationality (country) — not reachable here.
