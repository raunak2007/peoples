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
