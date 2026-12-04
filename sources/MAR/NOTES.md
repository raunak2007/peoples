# Morocco (MAR) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces EPR 2021 (Moroccan Arab 59.2, Shilha 14.1, Amazigh unspecified 13.3,
Central Atlas 7.8, Riffian 3.9, Sahrawi 1.6), whose 13.3% 'Amazigh, unspecified' had no census basis and lifted Amazigh to 39%.

Source: HCP, RGPH 2024 census (17 Dec 2024): languages used daily - Tachelhit 14.2%, Tamazight 7.4%, Tarifit 3.2% (Amazigh 24.8%),
Hassaniya 0.8%, Arabic only the rest; legal population 36,828,330 incl. 148,152 foreigners (HCP, Les résidents étrangers au Maroc,
Nov 2025). Hassaniya is mostly spoken in the southern provinces mapped separately as ESH, so Sahrawi = 0.4% for Morocco proper.
Foreigners → `unk.foreign_unspecified` (UN migrant data). Moroccan Arab = the rest (74.4%).

Caveat: language is not self-identified ethnicity. Afrobarometer round 10 (2024): Arab 45.6%, Amazigh 18.3%, Sahrawi 2.8%, national
identity only 33.3% (68.4% Arab if spread). The census is preferred. Confidence: medium.
Placement (Central Atlas polygon over Marrakech; Shilha spread nationwide) is a homeland-map problem, see the proposals notes.

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| mena.moroccan_arab | 59.05 | mena.moroccan_arab | 74.40 |
| mena.shilha | 14.07 | mena.shilha | 14.20 |
| mena.amazigh_unspecified | 13.30 | mena.central_atlas_amazigh | 7.40 |
| mena.central_atlas_amazigh | 7.82 | mena.riffian | 3.20 |
| mena.riffian | 3.91 | unk.foreign_unspecified | 0.40 |
| mena.sahrawi | 1.60 | mena.sahrawi | 0.40 |

## City detail (impl F, 4 Dec 2026): commune adapter

Morocco now has an adapter (`adapter.py`); the Tier 4 model is no longer used. See
`docs/reports/city_detail/impl_f.md`.

- Units: communes and arrondissements of RGPH 2014 (1,538 rows), on OSM commune polygons (Kontur
  Boundaries 2023-06-28); 1,504 matched by name inside their province, the rest pooled per province.
- Composition: "langues locales utilisées" 2014 (Tachelhit, Tamazight, Tarifit, Hassania; non-exclusive,
  sums above 100% scaled down); the rest Moroccan Arab.
- Totals: raked to `national_targets.csv` (RGPH 2024) and to the RGPH 2024 regional rates (Tachelhit in
  5 regions, Tamazight in 3, Tarifit in 2), grid population as unit total.
- `relocate_rest.csv` MAR rows: they encoded the same 2024 regional rates as circles because the model had
  no sub-national counts. The rake now meets those regional rates exactly, and the commune pattern places
  speakers inside each region, so the ten rows were removed: kept, they would pull speakers towards the circle centres
  against the commune data (relocate tops a circle up to its share; it does not know communes). The
  original rows are in git history.
