# Madagascar (MDG) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file (EPR 2021 sizes split over the 18 'foko' before). No census asks ethnicity. Natives are set to
  self-identification in Afrobarometer R9 (2022) and R10 (2024) (computed from the merged data, household
  weights, mean of the two rounds over named answers).
- **Sihanaka** 2.2 -> 3.8% (survey 3.4-4.2). **Masikoro** (2.0-3.0%) and **Vezo** (0.3-1.6%, few respondents)
  get proposed leaves `aun.masikoro`, `aun.vezo` (taxonomy/proposed/africa_new_leaves.csv), taken out of what
  the old model gave Sakalava; Sakalava falls 5.5 -> 3.3%.
- Makoa are not a survey answer: they keep the previous 1.37% out of the survey's 'other'.
- Karana (Indo-Malagasy, about 20,000) stay below the threshold for a leaf; UN DESA migrants (0.09%) via
  `unk.foreign_unspecified`.

Confidence: medium (survey, adult citizens).

## Sources

- Afrobarometer merged data R9 and R10: https://www.afrobarometer.org/data/merged-data/
- UN DESA International Migrant Stock 2024

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| aun.merina | 30.25 | aun.merina | 30.11 |
| aun.betsileo | 14.90 | aun.betsimisaraka | 14.55 |
| aun.betsimisaraka | 13.14 | aun.betsileo | 13.51 |
| aun.tsimihety | 6.02 | aun.tsimihety | 7.70 |
| aun.sakalava | 5.48 | aun.antandroy | 5.35 |
| aun.antaisaka | 4.38 | aun.antaisaka | 4.29 |
| aun.antandroy | 4.38 | aun.sihanaka | 3.78 |
| aun.tanala | 3.29 | aun.antaimoro | 3.36 |
| aun.antaimoro | 3.01 | aun.sakalava | 3.32 |
| aun.bara | 3.01 | aun.bara | 2.64 |
| aun.antanosy | 2.74 | aun.masikoro | 2.52 |
| aun.sihanaka | 2.19 | aun.antanosy | 1.49 |
