# Iceland (ISL) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Statistics Iceland's background tables replace the homeland map plus the UN DESA 2024 stock (which has 31,868 Poland-born against 23,055 Polish-born immigrants now, and no post-2022 Ukrainians: map 0.41% against 4,719 Ukraine-born, 1.2%). Immigrants are split by country of birth, each with its origin mix; second-generation immigrants have no published origin and are spread like the immigrants.

Confidence: high.

## Sources

- Statistics Iceland, MAN43000 population by origin and MAN43004 immigrants by country of birth, 1 January 2026 (394,324) (px.hagstofa.is API)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| nwe.icelandic | 75.23 | nwe.icelandic | 78.30 |
| eeu.polish | 7.82 | eeu.polish | 7.10 |
| nwe.danish | 1.36 | eeu.ukrainian | 1.45 |
| eeu.lithuanian | 1.02 | eeu.lithuanian | 1.01 |
| nwe.german_people | 0.89 | eeu.romanian | 1.01 |
| nwe.swedish | 0.79 | eeu.russian | 0.81 |
| nwe.english | 0.71 | seu.spanish | 0.80 |
| eeu.romanian | 0.63 | eeu.latvian | 0.51 |
| eeu.russian | 0.58 | msea.viet | 0.51 |
| seu.spanish | 0.51 | nwe.german_people | 0.50 |
