# Northern Mariana Islands (MNP) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

2020 census main groups replace the homeland map plus UN stock (Chamorro 52.6%, Filipino ~16%). 'Other Pacific Islanders', 'Other Asians' and the multiracial 'Others' are split by estimate.

Confidence: high (main groups), low (sub-splits). Rows marked 'estimate' in `source` are not from a published table.

## Sources

- US Census Bureau, 2020 Census for the CNMI, population by ethnicity (47,329), as tabulated in the CNMI Title V MCH narrative 2022, Table 3 (HRSA TVIS, https://mchb.tvisdata.hrsa.gov/Narratives/Overview/726aa275-170d-4d3d-83ce-0a7d432e7602)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.chamorro | 52.78 | aun.filipino_unspecified | 34.56 |
| aun.tagalog | 7.55 | aun.chamorro | 29.53 |
| eas.han.unspecified | 6.42 | eas.han.unspecified | 6.91 |
| aun.bisaya | 4.00 | aun.carolinian | 5.56 |
| eas.korean_people | 3.34 | aun.chuukese | 5.40 |
| aun.ilocano | 2.18 | aun.palauan | 3.78 |
| aun.cebuano | 2.14 | eas.korean_people | 3.16 |
| aun.hiligaynon | 2.10 | edn.white_usa | 2.52 |
