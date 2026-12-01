# Audit 5: how to fix your region

You are fixing data errors for one region of World Ancestry Dots (repo /home/user/worlddots).
Input: docs/reports/audit_5/<REGION>.csv — rows from two independent auditors (column `auditor`:
fable, astra). They overlap: deduplicate, and treat each row as a claim to verify, not a fact.
Read first: docs/known_issues.md (deliberate choices: do not undo them), DECISIONS.md D-033..D-040,
docs/compositions.csv (what the map shows now), data/stats/<ISO3>.json ("people": leaf -> people).

## What you may edit (only for countries in your region)
- Countries WITHOUT sources/<ISO3>/adapter.py are modelled: write or replace
  sources/<ISO3>/national_targets.csv (header `group_id,share,source,year`, shares of total
  population summing to 1.0 ±0.001) and sources/<ISO3>/NOTES.md (what changed, sources, confidence).
  See sources/NCL/national_targets.csv. `unk.foreign_unspecified` = immigrants filled from UN data
  (use only if you don't list immigrant groups yourself); `unk.no_response` = spread to the area's mix.
- Countries WITH adapter.py (census-based): you may edit sources/<ISO3>/crosswalk.csv (how census
  codes map to groups; keep its columns; shares per source_code sum to 1) and NOTES.md. Do NOT edit
  adapter.py or any pipeline code; describe needed code changes in your proposals file.
- Never edit shared files (taxonomy/groups.yaml, taxonomy/diaspora_overrides.csv,
  taxonomy/overlays/*, pipeline/*). Put shared changes in proposal files instead:
  - taxonomy/proposed/<REGION>_new_leaves.csv: `id,name,parent_id,endonym,alt_names,reason,source`
    (alt_names separated by |). id: lowercase, prefix = the parent's family prefix (e.g.
    aun.ilocano_x). parent_id must be an existing node id in taxonomy/groups.yaml whose children
    are leaves (an L2 or L3 group). Check the id is not already used.
  - taxonomy/proposed/<REGION>_renames.csv: `id,new_name,reason` (existing node ids only).
  - taxonomy/proposed/<REGION>_overrides.csv: same columns as taxonomy/diaspora_overrides.csv, for
    destinations in your region (cited; shares per destination+origin sum to 1).
  - taxonomy/proposed/<REGION>_notes.md: anything else (placement-within-country requests, code
    changes, things you could not fix).
  Your national_targets.csv / crosswalk.csv may use ids from your own _new_leaves.csv.

## Rules
- Verify every change against the cited reference or a better one: official census first, then
  statistics offices, then peer-reviewed/major surveys. No Joshua Project or Ethnologue population
  figures. Wikipedia only where it cites a census (cite the census). If references disagree, prefer
  the census and note the range.
- "missing group" rows: add a leaf only if the group is a distinct ethnic/ancestry group of ≥0.5%
  of the country or ≥50,000 people; otherwise reject with reason. Do not split majority groups into
  dialect or caste groups unless a census counts them that way.
- Keep the owner's deliberate choices (known_issues.md).
- Validate your files: every group_id is a leaf in groups.yaml (a node no other node names as
  parent) or in your _new_leaves.csv; shares sum to 1; crosswalk shares per code sum to 1.
- Do not run builds.

## Report
Write docs/reports/audit_5/<REGION>_resolution.csv: `iso3,group,auditor,action,file,note` with one
row per input row; action = fixed | rejected | proposed | deferred. Then return a short summary:
countries changed (with top-4 shares before → after), counts by action, and the most important
deferred items.
