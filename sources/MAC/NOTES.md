# Macao (MAC) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: 2021 census ethnicity (Table 3): Chinese 89.4%, Chinese-Portuguese and Portuguese-other 7,859 -> `mix.macanese`, Portuguese 5,162, Chinese and non-Portuguese 1,498 -> `mix.unspecified`, others 57,688 split by nationality (Filipino 33,896, Vietnamese about 1.8%) and an estimate for the remaining 11,515 (Indonesian, Thai, Nepalese, Burmese, Western).

Confidence: high (main groups), low (other workers). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- DSEC, Detailed Results of 2021 Population Census, section 1.4, Tables 3, 6, 7: https://www.dsec.gov.mo/getAttachment/6cb29f2f-524a-488f-aed3-4d7207bb109e/E_CEN_PUB_2021_Y.aspx

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| eas.han.unspecified | 94.96 | eas.han.unspecified | 89.41 |
| aun.tagalog | 1.24 | aun.filipino_unspecified | 4.97 |
| aun.bisaya | 0.66 | msea.viet | 1.80 |
| aun.ilocano | 0.38 | mix.macanese | 1.15 |
| aun.cebuano | 0.35 | seu.portuguese | 0.76 |
| aun.hiligaynon | 0.31 | aun.indonesian_unspecified | 0.68 |
| aun.bikol | 0.30 | msea.thai | 0.25 |
| seu.portuguese | 0.29 | sas.nepalese_unspecified | 0.25 |
