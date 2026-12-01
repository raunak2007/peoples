# Romania (ROU) notes

## Source
- INS RPL2021 definitive results, Tabel 2.02.2 (ethnicity by UAT): 3,181 UATs (Bucharest as one
  unit), 23 columns (21 ethnicities, "Altă etnie", "Informație nedisponibilă").
- Suppressed cells ("*") are filled with the row's remainder (total minus published cells),
  split between the suppressed cells in proportion to the category's national total. Without
  weighting, an equal split inflated small groups (Italians 4,039 -> 18,844).

## Boundaries
- geoBoundaries ROU ADM2 (ANCPI 2016) has names only (uppercase, no diacritics), several
  features per UAT for multi-part units. Each feature is assigned its county by representative
  point within geoBoundaries ADM1, then dissolved by (county, normalised name).
- 3,181/3,181 census UATs matched after two aliases: CLUJ|RISCA -> Râșca; a detached piece of
  Poienarii Burchii falling inside Dâmbovița -> PRAHOVA. Bucharest's six sectors are merged.
- `rescale_group` = county (D-014); 8 units differ from the grid by more than 15%.

## Crosswalk
- Rusi-Lipoveni -> `eeu.russian` (Lipovans are an alt name of the leaf); Tătari ->
  `tms.crimean_tatar` (Dobrujan Tatars alt name); Ruteni -> `eeu.rusyn`.
- No Moldovan category in this table (Moldovans are within "Altă etnie").
- Roma: census count kept (3.0%); undercount noted, no rescaling.

## Verification (build 2026-12-01)
- Romanians 77.68% (census 77.68%), Not available 13.01% (13.04%), Hungarians 5.29% (5.26%),
  Roma 3.00% (2.99%), Ukrainians 0.24% (0.24%). All within 0.1 pp.
