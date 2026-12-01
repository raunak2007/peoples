# Åland (ALA) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Registered language with country of birth (ÅSUB BE036) replaces the homeland map, which made Åland 100% 'Swedish'. Swedish-speakers born outside Sweden are shown as Finland Swedes (`nwe.finland_swede`, alt name Ålanders); Swedish-speakers born in Sweden (3,186; some are Ålanders born in Swedish hospitals or during a stay in Sweden) as Swedish. Each other language counts as its people (Finnish, Romanian, Latvian, Ukrainian, Russian, Estonian, Thai, Arabic, German, Tagalog); languages under 100 speakers and English go to `unk.other_unspecified`. Åland has no UN DESA migrant row, so nothing else is added.

Confidence: high (language as a proxy for ethnicity).

## Sources

- ÅSUB (Statistics and Research Åland), table BE036, population by language and country of birth, 31 Dec 2025 (30,836) (pxweb.asub.ax API, fetched 1 Dec 2026)
- ÅSUB, Åland i siffror 2026: born in Åland 60.6%, Finland 17.5%, Sweden 10.7% (2025)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| nwe.swedish | 100.00 | nwe.finland_swede | 74.06 |
|  |  | nwe.swedish | 10.33 |
|  |  | nwe.finnish | 4.47 |
|  |  | unk.other_unspecified | 3.68 |
|  |  | eeu.romanian | 1.68 |
|  |  | eeu.latvian | 1.62 |
|  |  | eeu.ukrainian | 1.15 |
|  |  | eeu.russian | 0.63 |
|  |  | nwe.estonian | 0.60 |
|  |  | msea.thai | 0.57 |
