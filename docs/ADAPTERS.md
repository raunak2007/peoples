# Writing a country adapter

A country moves off the Tier 4 world model when it has an adapter in `sources/<ISO3>/`.
`sources/GBR/` is the reference implementation.

## Files

| File | Purpose |
|---|---|
| `adapter.py` | `run() -> pipeline.build.AdapterResult` |
| `crosswalk.csv` | source category → taxonomy leaf (brief section 4 format; `dots validate` checks it) |
| `source.yaml` | metadata for the source panel and attribution (`sources/TEMPLATE.source.yaml`) |
| `NOTES.md` | what was tried, what was odd, decisions specific to this country |
| `new_groups.yaml` | only if a leaf you need does not exist (staging format, no gid; see below) |

Raw downloads go in `data/raw/<iso3 lowercase>/` (never committed). Record each file's URL,
retrieval date and SHA-256 in `source.yaml` (`sha256:` map). Never edit raw files.

## `run()` contract

Return `AdapterResult(counts=..., units=..., meta={...})`:

- `units`: GeoDataFrame in EPSG:4326 with `unit_id` (str, stable source code), `name`,
  `admin_level` (int), `source_pop` (source's total population of the unit), `geometry`.
  Optional `rescale_group`: a coarser region id. Use it when units are small (under ~5,000
  people), so counts are matched to the population grid per region rather than per unit
  (DECISIONS D-014).
- `counts`: DataFrame with `unit_id, group_id, count, basis, confidence, source_id, year`.
  - `group_id` must be a **leaf** of `taxonomy/groups.yaml` (no children).
  - `count` may be fractional (shares from the crosswalk, 1/k splits of multiple responses).
  - `basis` ∈ `self_id, ancestry, official_category, race, language, religion, birthplace, citizenship, residual, modelled`.
  - Every person in the source total must appear exactly once (rule 3). People the source cannot
    classify go to an explicit unspecified leaf (rule 7). For proxy countries the national
    majority is the residual (`basis: residual`).
- `meta`: free-form dict shown in build stats.

The pipeline then: harmonises, rasterises units onto the 100 m grid (cells outside every unit
take the nearest unit within 5 km; units too small to own a populated cell hand their counts
to the unit at their representative point), rescales to the 2025 grid, samples dots
deterministically and writes `data/dots/<ISO3>.parquet` and `data/stats/<ISO3>.json`.

Boundaries: prefer boundaries published with the source for the same year (`boundary_vintage`).
Otherwise geoBoundaries (`https://www.geoboundaries.org/api/current/gbOpen/<ISO3>/ADM<n>/`) and
match names carefully; report unmatched units.

## Taxonomy rules for crosswalks

- Use existing leaves. Search `taxonomy/groups.yaml` by name and `alt_names` first.
- Leaf ids that clash with an L2 slug carry `_people` (`nwe.french_people`, `seu.italian_people`).
- National-origin answers (e.g. "Nigerian", "Indian" in a diaspora census) that span several L1s:
  use an existing `<l1>.<country>_unspecified`-style leaf under the majority L1, or split with
  shares from a cited second source (rule 8). Note the choice in `NOTES.md`.
- If you must add a leaf, write it to `sources/<ISO3>/new_groups.yaml` in staging format
  (`id, name, level, parent, endonym, alt_names, tags, external, notes`; no `gid`) and check it
  with `python3 -m pipeline.taxonomy_merge check sources/<ISO3>/new_groups.yaml`. The
  coordinator merges it.

## Running

```bash
flock /tmp/worlddots-build.lock python3 -m pipeline.world build <ISO3> --jobs 1
```

The lock matters: several builds at once can exhaust memory (15 GB shared). Builds of large
countries (India, China, USA, Russia, Brazil) take several GB.

Check afterwards, in `data/stats/<ISO3>.json` and against the source's published national
totals: group totals within 1% of the source after scaling (MILESTONE_0 R13), `still_unlabelled_pop`
small, and the largest groups plausible.

## National totals only

A country whose census publishes ethnic shares only nationally does not need an adapter. Put
`sources/<ISO3>/national_targets.csv` (`group_id,share,source,year`) and a `source.yaml` (tier 4,
basis self_id or official_category). The Tier 4 world model then fits the homeland map to these
census shares instead of EPR's. Shares may sum to less than 1; the remainder keeps the homeland
map's composition.
