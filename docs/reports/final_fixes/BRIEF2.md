# Round 2: fix every remaining known issue

Read docs/reports/final_fixes/BRIEF.md first (formats, sourcing rules, ADM1 names), then
docs/known_issues.md ("Known and pending"), DECISIONS.md D-044 and the reports in
docs/reports/final_fixes/ (asia.md, rest.md, migrants.md) for what was already done.
Overlay files already in use: taxonomy/overlays/convert_*.csv, relocate_*.csv, minorities*.csv,
displacement/*.csv, taxonomy/diaspora_overrides.csv, sources/<ISO3>/national_targets.csv.
Do not edit code, do not run builds, do not edit taxonomy/groups.yaml. Write only the files your
task names. You may write helper scripts in your own scratch directory.

## New groups (leaves)

If a group needs a leaf that does not exist, propose it in
`taxonomy/proposed/final2_<task>_new_leaves.csv`:
`id,name,parent_id,endonym,alt_names,reason,source` (alt_names separated by |). parent_id must be
an existing node in taxonomy/groups.yaml (the parent of the closest existing leaf). Your overlay
rows may then use the new id; the lead merges the leaves before building.

## Other formats

- Region/national 2026 totals: taxonomy/overlays/displacement/region_population_2026.csv (see its
  header and the existing rows; admin1_name `*` = national total).
- Camps and missing towns: displacement/camps.csv (same header).
- Post-census migrant stocks (raise-only targets by host and origin, applied like refugee stocks):
  `taxonomy/overlays/displacement/refugees_by_country_2026_<task>.csv` with header
  `iso3_host,origin_iso3,people,date,source,url,note`.
- Migrant mixes: rows appended to a new file `taxonomy/proposed/final2_<task>_overrides.csv`
  (same header as taxonomy/diaspora_overrides.csv; a destination–origin pair replaces existing rows).
- National targets of modelled countries: edit `sources/<ISO3>/national_targets.csv` only for
  the countries your task names; shares must still sum to 1; cite every changed row.

Note on relocate in modelled countries: their units are large homeland polygons; admin1 rows work
(units are split along the region boundary first). Point+radius rows also work.

Finish with a report `docs/reports/final_fixes/<task>2.md`: what you changed, sources, what
you could not source and why (plainly).
