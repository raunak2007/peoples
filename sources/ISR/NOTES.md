# Israel (ISR) — notes

**Source.** CBS localities file 2025 (bycode2025.xlsx): for each locality, population 2025 by
"Jews and others", "Arabs" and "foreigners", with ITM coordinates and natural region.

**Units.** No locality polygons are published with the file. Units are Voronoi cells around the
1,093 populated locality points (outside Judea and Samaria), clipped to the grid's bounding box,
with `rescale_group` = natural region (52), so the grid sets each natural region's total and the
census sets the split between its localities. Judea and Samaria district localities are left out
because the WorldPop ISR grid does not cover the West Bank (that population sits in the PSE grid).

**Mapping.** "Jews and others" split nationally (Statistical Abstract 2025 table 2.3, 2024
average): Jews 93.7% → `mena.jewish_unspecified`, "others" 6.3% → `unk.other_unspecified`.
Arabs → `mena.arab_unspecified`: CBS "Arabs" include Druze (153.0k, ~7.3% of Arabs), and no table
of population by religion per locality was found (the 2025 abstract's locality tables 2.11-2.16 are
not at the expected URLs; the locality file only codes each locality's main religion, without Druze).
Mapping all Arabs to `mena.palestinian` would relabel Druze, so the unspecified Arab leaf is used.
Wanted: a locality-by-religion table to split `mena.druze` and `mena.palestinian`.
Foreigners → `unk.foreign_unspecified`.

**Check.** Jews 71.7 (source 70.8 after removing J&S), Arabs 20.7 vs 21.5, others 4.8, foreigners
2.8 vs 2.9. The 0.8 pp Arab difference comes from natural-region rescaling to the grid. 655 Voronoi
units differ from the grid by >15% (expected: Voronoi cells are not real boundaries).
