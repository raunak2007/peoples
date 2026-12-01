# Brunei (BRN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Replaces the EPR + homeland model (Malay 43%, Kayan 14%; audit 4 item 16). The 2021 census gives only Malay/Chinese/other; the split of 'Malay' into the seven puak jati and of 'other' into Iban and foreign residents is estimated. Tutong, Belait and Bisaya have no own leaves and go to `aun.other_borneo`.

Confidence: high (Malay/Chinese/other), low (sub-groups). Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Department of Economic Planning and Statistics (DEPS) Brunei, Population and Housing Census 2021 (440,715)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.malay | 42.99 | aun.malay | 52.10 |
| aun.kayan | 14.15 | unk.foreign_unspecified | 19.70 |
| eas.han.unspecified | 11.30 | eas.han.unspecified | 9.60 |
| aun.kedayan | 5.21 | aun.kedayan | 7.00 |
| aun.other_borneo | 4.03 | aun.other_borneo | 5.10 |
| aun.kadazan_dusun | 3.73 | aun.kadazan_dusun | 3.00 |
| aun.iban | 3.25 | aun.iban | 3.00 |
| aun.murut | 1.40 | aun.murut | 0.50 |


## Audit 5 (1 Dec 2026)

Audit 5: Chinese are 9.6% of all residents in the census (any citizenship), so the 'others' are no longer filled from UN stock, which added Malaysian Chinese on top (map 12.6%). The report's Brunei Malay sub-groups are used (Brunei 243,782, Tutong 17,563, Kedayan 16,617; Kedayan was 7%, now 3.8%); Dusun/Belait/Murut/Bisaya (19,054 together) split by estimate. 'Others' 101,567 = foreign-born temporary residents by nationality (Indonesian 21,403, South Asian 21,102 split by UN stock, Filipino 13,380) plus estimates for Malaysian/Indonesian Malays, Thai, Iban, Penan and Westerners.

Confidence: high (main groups), low (sub-splits). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- DEPS Brunei, Population and Housing Census 2021, Demographic, Household and Housing Characteristics report, sections 1.5 (race) and 1.8 (country of birth): https://www.deps.gov.bn/wp-content/uploads/2025/11/RPT-2.pdf
- UN DESA International Migrant Stock 2024 (South Asian split)

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.malay | 57.43 | aun.malay | 59.85 |
| eas.han.unspecified | 12.57 | eas.han.unspecified | 9.56 |
| aun.kedayan | 7.09 | aun.other_borneo | 5.58 |
| aun.other_borneo | 5.10 | aun.indonesian_unspecified | 4.86 |
| aun.kadazan_dusun | 3.28 | aun.kedayan | 3.77 |
| aun.iban | 3.21 | aun.filipino_unspecified | 3.04 |
| msea.thai | 0.91 | aun.iban | 2.95 |
| aun.tagalog | 0.75 | aun.kadazan_dusun | 2.38 |
