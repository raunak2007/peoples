# Tanzania (TZA) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file (EPR 2021 sizes split over GREG homelands before; many groups had identical shares, e.g. Gogo and
  Chaga 4.543%, Mwera and Rangi 1.496%). Tanzania has not asked ethnicity since 1967.
- Natives (98.6%) are set to self-identification in Afrobarometer R9 (2022) and R10 (2024), 2,400 respondents
  each (computed from the merged data, household weights, mean of the two rounds). The survey's 'other' (~7%)
  is spread over the previous model's remaining Tanzanian groups pro rata, so small peoples keep a share
  (Barundi excluded: Burundians come from the UN DESA migrants).
- Changes flagged by audit 5: Fipa 1.1 -> 2.2, Gogo 4.5 -> 2.6, Haya 4.3 -> 2.6, Maasai 1.3 -> 2.0 (+ Arusha
  0.24, existing leaf `nsa.arusha`). **Ndendeule** (0.53-0.62%) gets the proposed leaf `bnt.ndendeule`.
  Nyambo (0.48-0.94%) has no leaf: its parent `bnt.great_lakes` also holds the branch `bnt.luhya`, so a new leaf
  cannot go there under the brief's rule; Nyambo stay in `bnt.other_great_lakes` (proposal in
  taxonomy/proposed/africa_notes.md). Manyema (0.30-0.43%), Tanzanian Meru (0.26-0.62%) and Tumbatu
  (0.14-0.26%) are below 0.5%: Manyema and Meru -> `bnt.other_northeast_coast`, Tumbatu -> Shirazi.
- Non-Africans: the CIA's mainland 'other 1% (Asian, European, Arab)' is the only verified bound. Split by
  judgement: Omani/Arab 0.3% (was 0.5% = 346k), Gujarati 0.2%, Kutchi 0.1%, English 0.1%, Chinese 0.1%. Indians
  were 7k by India's national mix (Hindi first); they now use Gujarati/Kutchi.
- Immigrants: UN DESA 2024 (0.61%, mostly Burundians) via `unk.foreign_unspecified`.

Confidence: medium for the large groups (survey of adult citizens); low for non-Africans.

## Sources

- Afrobarometer merged data R9 and R10: https://www.afrobarometer.org/data/merged-data/
- CIA World Factbook, Tanzania (final edition, factbook.json mirror)
- UN DESA International Migrant Stock 2024

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| bnt.sukuma | 18.17 | bnt.sukuma | 16.73 |
| bnt.ha | 4.66 | bnt.ha | 6.07 |
| bnt.chaga | 4.54 | bnt.chaga | 3.84 |
| bnt.gogo | 4.54 | bnt.makonde | 2.94 |
| bnt.haya | 4.25 | bnt.nyakyusa | 2.93 |
| bnt.nyamwezi | 3.95 | bnt.nyamwezi | 2.77 |
| bnt.makonde | 3.69 | bnt.hehe | 2.69 |
| bnt.nyakyusa | 2.89 | bnt.haya | 2.61 |
| bnt.hehe | 2.72 | bnt.gogo | 2.59 |
| bnt.other_east_central | 2.72 | horn.iraqw | 2.55 |
| bnt.shambaa | 2.63 | bnt.zigua | 2.53 |
| bnt.luguru | 2.53 | bnt.luguru | 2.38 |
