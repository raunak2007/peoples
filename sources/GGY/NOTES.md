# Guernsey (GGY) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Country of birth (shares of the 57,379 with a known birthplace) replaces the homeland map, which made Guernsey 100% English. Guernsey-born residents get the proposed leaf `nwe.guernsey` (taxonomy/proposed/europe_new_leaves.csv), as Jersey and the Isle of Man have their own. UK- and Ireland-born residents take the white UK groups' proportions (English, Scottish, Welsh, British). Birthplace is a proxy: UK-born children of Guernsey families count as British.

Confidence: medium (birthplace as a proxy).

## Sources

- States of Guernsey, Annual Electronic Census Report 2023, table 5.2.1 (country of birth, 31 March 2023; 64,091 residents, birthplace known for 57,379) (https://www.gov.gg/CHttpHandler.ashx?id=174892&p=0)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| nwe.english | 100.00 | nwe.guernsey | 59.19 |
|  |  | nwe.english | 21.90 |
|  |  | unk.other_unspecified | 5.63 |
|  |  | nwe.european_unspecified | 2.96 |
|  |  | nwe.scottish | 2.34 |
|  |  | seu.portuguese | 2.31 |
|  |  | eeu.latvian | 1.55 |
|  |  | nwe.welsh | 1.42 |
|  |  | nwe.jersey | 0.73 |
|  |  | nwe.british_unspecified | 0.67 |
