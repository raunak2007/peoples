# North Korea (PRK) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: 2008 census (non-Korean 533) plus about 5,000 resident Chinese; replaces UN stock rows that imputed Brazilians, Filipinos etc.

Confidence: medium. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- DPRK 2008 Population Census (Korean 23,349,326 of 23,349,859), as tabulated in Wikipedia 'Demographics of North Korea'

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| eas.korean_people | 99.84 | eas.korean_people | 99.98 |
| eas.han.unspecified | 0.10 | eas.han.unspecified | 0.02 |
| mix.pardo_bra | 0.01 |  |  |
| aun.tagalog | 0.00 |  |  |
| seu.portuguese | 0.00 |  |  |
| msea.viet | 0.00 |  |  |
| aun.javanese | 0.00 |  |  |
| nwe.english | 0.00 |  |  |
