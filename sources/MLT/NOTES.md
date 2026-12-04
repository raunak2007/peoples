# Malta (MLT) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Census 2021 citizenship replaces the homeland map plus UN birthplace stock, which turned 87k UK-, Australia- and Canada-born residents (mostly returning Maltese emigrants and their children) into 11% English/Scottish/Irish (audit 4 item 20). Census: 404,113 Maltese citizens, 10,614 British citizens against 54,739 UK-born (UN DESA 2024). The ten listed citizenships are taken as published. The three residual blocks ('Other EU', 'Other European', 'Other') are split by UN DESA 2024 birthplace stock (estimate). UN stock is old for recent labour migrants (it has only 1,375 India-born against 7,764 Indian citizens), and nationalities missing from it (e.g. Colombians) are not represented in 'Other'. The population grew to about 574k by 2024 mostly by immigration, so the foreign share today is higher than in 2021. No `unk.foreign_unspecified` row.

Confidence: medium. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- NSO Malta, Census of Population and Housing 2021, population by citizenship (519,562

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| seu.maltese | 65.00 | seu.maltese | 77.78 |
| nwe.english | 8.80 | seu.italian_people | 2.66 |
| seu.italian_people | 1.84 | nwe.british_unspecified | 2.04 |
| horn.somali | 1.43 | sas.indian_unspecified | 1.49 |
| nwe.scottish | 1.34 | aun.filipino_unspecified | 1.46 |
| nwe.german_people | 1.29 | horn.somali | 1.27 |
| nwe.irish | 1.10 | eeu.serb | 1.06 |
| mena.libyan_arab | 0.94 | nwe.german_people | 0.88 |

## Audit 5 (1 Dec 2026)

The 'Other' citizenship block (23,569) is now split with the census racial-origin question (volume 1, table 4.3) instead of UN birthplace stock alone:
- Hispanic or Latino 6,511 (1.25%) -> `mix.latino_unspecified` (Colombians, Brazilians, Venezuelans were missing: UN stock has no Colombia row).
- The African groups of the block (Somali, Eritrean, Ethiopian, Nigerian, Ghanaian …) are scaled to the census 'African' total 8,178 (1.57%); Somali 1.27% -> 0.77%.
  The UN stock reflected boat arrivals of 2008-2013, many of whom have since left.
- The rest of the block (Asian, Arab and other origins) fills the remainder in its UN-stock proportions.
- 'More than one racial origin' 6,101 (1.17%) -> `mix.unspecified`, taken from Maltese citizens (`seu.maltese` 77.78% -> 76.61%).

Source: NSO Malta, Census of Population and Housing 2021, volume 1, table 4.3 (https://nso.gov.mt/wp-content/uploads/Census-of-Population-2021-volume1.pdf#page=150),
racial-origin counts as reported by the auditors (6,511 Hispanic or Latino; 8,178 African; 6,101 more than one). Confidence: medium.

## Grid placement (city detail, 4 Dec 2026)

`adapter.py` replaces the Tier 4 homeland model; the national totals are still `national_targets.csv`.
- `data/raw/mlt/census_grid_2021_MT_birthplace.csv` is extracted from the Eurostat Census 2021 grid V3
  (`CENSUS_GRID_N_MT_2021.csv` in data/raw/bel/grid; STAT T, NAT, EU_OTH, OTH; 408 cells, 519,562
  people, 25.7% born abroad).
- IPF cell x group: rows = cell population, columns = targets. Seeds: Maltese and 'more than one
  racial origin' <- born in Malta + 15% of the foreign-born; Italians, Bulgarians and the 'Other EU'
  block <- born in another EU state; every other group <- born outside the EU. Cells < 50 people use
  their 10 km cell's birthplace shares.

### Verification (build 4 Dec 2026)
- Final totals now follow the targets: Maltese 76.5% (target 76.6%; model build 62.2%), British
  2.0%, English 0 (model build 8.0%, plus Scottish 1.3%, Welsh 0.4%). The model build's extra
  foreigners came from the second-generation overlay, which applies the UN DESA 2024 birthplace stock
  as a floor only in countries without an adapter: it added 104,600 people (UK-, Australia-born ...:
  the returnee problem audit 4 removed from the targets). With the adapter only Ukraine-born are
  raised (900).
- Share of Maltese among dots (model build -> now): Gozo 34 -> 76%, Sliema / St Julian's / Gżira /
  Msida 78 -> 60%, St Paul's Bay / Buġibba 66 -> 49%, Żejtun / Marsaskala / Birżebbuġa 61 -> 82%.
- Build 18 s (was 4 s), peak RSS 1.4 GB.
