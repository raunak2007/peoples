# American Samoa (ASM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

2020 census replaces the homeland map plus UN stock. The US-born (2,565) no longer bring English/German/Irish/Mexican ancestries.

Confidence: high (Samoan, Filipino), low (small groups). Rows marked 'estimate' in `source` are not from a published table.

## Sources

- US Census Bureau, 2020 Census for American Samoa (49,710), 2020 Island Areas press release (https://www.census.gov/newsroom/press-releases/2022/2020-island-areas-american-samoa.html)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.samoan | 84.77 | aun.samoan | 86.33 |
| aun.tongan | 2.82 | aun.filipino_unspecified | 4.08 |
| eas.han.unspecified | 1.44 | aun.tongan | 3.81 |
| nwe.english | 1.43 | eas.han.unspecified | 1.41 |
| nwe.german_people | 0.78 | edn.white_usa | 1.33 |
| nwe.irish | 0.76 | pma.itaukei | 0.82 |
| eas.korean_people | 0.67 | unk.other_unspecified | 0.77 |
| mix.mestizo_mex | 0.67 | eas.korean_people | 0.64 |


## Audit 5 (1 Dec 2026)

Audit 5: 'Two or more races' 2,192 is kept as `mix.unspecified` (census mixed categories are kept, and the US adapter maps Multiracial to `mix.unspecified`) instead of the estimated split.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- US Census Bureau, 2020 Island Areas press release, American Samoa: https://www.census.gov/newsroom/press-releases/2022/2020-island-areas-american-samoa.html

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.samoan | 87.18 | aun.samoan | 83.25 |
| aun.tongan | 3.82 | mix.unspecified | 4.41 |
| eas.han.unspecified | 1.63 | aun.tongan | 3.81 |
| aun.tagalog | 1.51 | aun.filipino_unspecified | 3.42 |
| pma.itaukei | 0.82 | eas.han.unspecified | 1.19 |
| aun.cebuano | 0.65 | edn.white_usa | 0.89 |
| aun.hiligaynon | 0.65 | pma.itaukei | 0.82 |
| eas.korean_people | 0.64 | unk.other_unspecified | 0.77 |
