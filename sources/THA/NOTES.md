# Thailand (THA) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: starts from the previous build and sets Isan 24.9%, Northern Thai 9.9%, Southern Thai 7.5%, Northern Khmer 2.3% and Malay 2.3% (was 4.8%) from the Thai government's CERD report (Mahidol ethnolinguistic maps; census Malay-language figure for the upper end); Central Thai is the remainder; other groups and UN-stock migrants keep their previous shares; the Mạ relic from Cambodia's old mix is dropped. Placement (northern polygon labelled Isan, Malays in the upper South) is not fixed here (GREG crosswalk request in the audit 5 notes).

Confidence: medium (national shares), low (placement). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Royal Thai Government report to CERD (CERD/C/THA/1-3, 2011), Mahidol University ethnolinguistic figures, as cited in Wikipedia 'Ethnic groups in Thailand'
- previous build (docs/compositions.csv, 1 Dec 2026) for the unchanged groups

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| msea.thai | 32.07 | msea.thai | 34.69 |
| msea.isan | 25.96 | msea.isan | 24.90 |
| eas.han.unspecified | 11.71 | eas.han.unspecified | 11.71 |
| msea.northern_thai | 9.17 | msea.northern_thai | 9.90 |
| msea.southern_thai | 6.87 | msea.southern_thai | 7.50 |
| aun.malay | 4.80 | msea.khmer | 2.30 |
| msea.khmer | 2.63 | aun.malay | 2.30 |
| tbu.bamar | 1.65 | tbu.bamar | 1.65 |
