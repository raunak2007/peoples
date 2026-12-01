# Saint Helena (SHN) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file. The EPR/homeland model drew St Helena as 69.5% English plus about 100 people each of Xhosa, Zulu,
  Pedi, Bengali, Marathi ... from origin mixes. The 2021 census gives country of birth: St Helena 82.1%,
  UK 7.6%, South Africa 3.6%, Ascension 2.8%, other 3.9%.
- St Helena- and Ascension-born -> proposed leaf `mix.saint_helenian` (Saints: mixed African, European and
  Asian descent; taxonomy/proposed/africa_new_leaves.csv). UK-born -> English; South Africa-born split
  Afrikaner/English (judgement); other -> `unk.no_response`.
- `mix.saint_helenian` must be added to groups.yaml before the next build.

Confidence: medium (birthplace, not ancestry).

## Sources

- St Helena Government, 2021 census, country of birth (via CIA World Factbook final edition)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| nwe.english | 69.47 | mix.saint_helenian | 84.90 |
| bnt.xhosa | 4.09 | nwe.english | 9.40 |
| nwe.white_nir | 4.02 | unk.no_response | 3.90 |
| nwe.scottish | 2.36 | edn.afrikaner | 1.80 |
| bnt.zulu | 2.29 |  |  |
