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
- Totals: each unit's 2014 population scaled to its province's 2025 grid population (province = rescale
  group). Amazigh and Hassania shares scaled linearly (Arabic the residual) to `national_targets.csv`
  (RGPH 2024) and to the RGPH 2024 regional rates (Tachelhit in 5 regions, Tamazight in 3, Tarifit in 2).
  IPF was tried first and dropped: it took the 2014-2024 decrease out of the mixed city units (Marrakech
  arrondissements 15-20% Tachelhit fell to 4-6%). Result: national shares exact; regional rates within
  0.4 points except Tachelhit in Drâa-Tafilalet (24.4 vs 25.8) and Béni Mellal-Khénifra (11.2 vs 14.4:
  few Tachelhit speakers there in 2014, communes capped at 100%).
- Foreigners: UN DESA 2024 origins scaled to RGPH 2024's 148,152.
- `relocate_rest.csv` MAR rows: they encoded the same 2024 regional rates as circles because the model had
  no sub-national counts. The scaling now meets those regional rates, and the commune pattern places
  speakers inside each region, so the ten rows were removed: kept, they would pull speakers towards the circle centres
  against the commune data (relocate tops a circle up to its share; it does not know communes). The
  original rows are in git history.

## RGPH 2024 commune mother tongue (uploads 1, 4 Dec 2026)

See `docs/reports/city_detail/impl_uploads1.md`.

- New source (owner upload): `data/raw/mar/fine2024/amazigh_pct_by_commune_2024.csv` and
  `arabic_pct_by_commune_2024.csv`, RGPH 2024 "Langue maternelle" Amazigh % and Arabic % (Ensemble) for
  1,535 communes and arrondissements, Arabic and French names only (no codes, no province). The files
  carry no URL; HCP terms of use (Conditions générales d'utilisation v1.0) allow reuse with precise
  citation and without altering the data. SHA-256 in `source.yaml`.
- Matching to the 2014 rows (`read_2024`): files paired by (Arabic, French) name, 9 duplicate names
  resolved by Amazigh + Arabic closest to 100%; Sebta and Melilia have no values. Names matched by a
  normalised French key; repeated keys (Oulad Aissa x3 ...) assigned within province by the closest 2014
  Amazigh share; the rest by fuzzy key (ratio >= 0.75) and three renamed Tanger arrondissements.
  Result: 1,533 of 1,533 rows with values matched; 2014 communes left without a 2024 value: Mechouar de
  Casablanca (2,592 people in 2014; takes the 2014 share times the province ratio) and four southern
  communes with no 2014 population. Matched share of the 2014 population: 99.99%.
- Method: Amazigh = the 2024 commune share as is. The varieties are split by the 2014 commune shares and
  refitted (IPF, commune Amazigh fixed) to the published 2024 regional variety rates; Hassaniya from 2014,
  scaled to 0.4%; foreigners placed by the 'other mother tongue' share.
- Definition change: mother tongue, not language used. National Amazigh 20.6% (was 24.8% by language
  used): Shilha 12.44% (was 14.20), Central Atlas 5.74 (7.40), Riffian 2.45 (3.20), Sahrawi 0.38 (0.40),
  Moroccan Arab 78.60 (74.40). `national_targets.csv` is now used only for foreigners and Sahrawi; its
  Amazigh shares (languages used) are no longer met, by design.
- Checks (map vs source 2024 Amazigh %): every province exact; Casablanca prefecture 4.6 / 4.6 (16 units,
  2.6-8.1, r = 0.999); Agadir prefecture 52.9 / 53.2; Marrakech 9.2 / 9.3; Rabat 4.5 / 4.6; Tanger 3.7 /
  3.7; Nador province 64.0 / 64.0 (Riffian 59.6); Al Hoceima province 54.7 / 54.8 (Riffian 45.5);
  Driouch 11.3 / 11.3. Dots inside commune polygons: Al Hoceima city 64.8 / 64.8, Nador city 63.1 / 63.2,
  Agadir city 40.4 / 40.7, Sidi Moumen 3.7 / 3.7.
- Variety split within Amazigh in the published regions matches the 2024 rates (Drâa-Tafilalet
  Tachelhit 0.36 / Tamazight 0.64; Béni Mellal-Khénifra 0.34 / 0.65; Souss-Massa 0.98 Tachelhit;
  Oriental and Tanger-Tétouan-Al Hoceima Tarifit 0.78).
- Open: Al Hoceima province shows 7.0% Shilha (from the 2014 'Tachelhit' 4.4% there, probably Senhaja
  speakers), and regions without published 2024 variety rates keep the 2014 split.
