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
