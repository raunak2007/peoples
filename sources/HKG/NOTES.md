# Hong Kong (HKG) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: replaces the homeland map plus UN stock (which gave Han 93.9% and too few Filipinos, Indonesians and South Asians) with the 2021 census ethnicity counts (Thematic Report on Ethnic Minorities, Table 3.1). Chinese are not split into Cantonese etc.: the census counts usual language, not Chinese sub-groups. Whites are split by estimate (mostly British). Mixed 66,732 -> `mix.unspecified`. Hong Kong Indians and Nepalese are resolved with India's and Nepal's mixes (no Hong Kong split is published; Hong Kong Nepalese are largely ex-Gurkha Gurung/Rai/Limbu/Magar families).

Confidence: high (census groups), low (White split). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Census and Statistics Department, 2021 Population Census, Thematic Report: Ethnic Minorities, Table 3.1: https://www.census2021.gov.hk/doc/pub/21c-ethnic-minorities.pdf

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| eas.han.unspecified | 93.88 | eas.han.unspecified | 91.64 |
| aun.javanese | 0.93 | aun.filipino_unspecified | 2.72 |
| aun.tagalog | 0.49 | aun.indonesian_unspecified | 1.92 |
| nwe.english | 0.29 | mix.unspecified | 0.90 |
| aun.sundanese | 0.27 | sas.indian_unspecified | 0.57 |
| aun.bisaya | 0.26 | nwe.english | 0.42 |
| aun.malay | 0.21 | sas.nepalese_unspecified | 0.40 |
| eas.japanese | 0.20 | sas.pakistani_unspecified | 0.33 |
