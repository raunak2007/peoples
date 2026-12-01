# Maldives (MDV) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5, 1 Dec 2026) replaces the EPR/homeland model and its UN DESA
migrant fill. Shares sum to 1.

Census 2022 resident population 515,132 (Table P1): Maldivians 382,639 (74.3%, taken as Dhivehi) and
132,493 foreigners (25.7%). The model had Dhivehi at 86.4% because the UN stock undercounts the
foreign workforce. Foreigners by nationality (Migration Report, Table 6.1): Bangladesh 74,815
(`sas.bengali`), India 32,971, Sri Lanka 11,338, Nepal 4,222, Indonesia 2,301, Philippines 1,723,
other 5,123. Nationalities other than Bangladeshi use the national-origin leaves, which the build
resolves to each origin country's mix (D-024); "other" is spread to the area's mix.

Limitation: Indians take India's national language mix (Hindi, Marathi, Telugu ...); Indians in the
Maldives are said to be mostly teachers, health workers and resort staff from Kerala and Tamil Nadu,
but no official split was found (same pending issue as Indians in Myanmar and Kenya).

Confidence: high (census), citizenship used as a proxy for Dhivehi ancestry.

## Sources

- Maldives Bureau of Statistics, Census 2022 Table P1, https://statisticsmaldives.gov.mv/mbs/wp-content/uploads/2023/07/P1.pdf
- Maldives Bureau of Statistics, Census 2022 Migration Report, Table 6.1, https://statisticsmaldives.gov.mv/mbs/wp-content/uploads/2024/02/Migration-Report-Census-2022.pdf

## Before (data/stats, 1 Dec 2026 build) and after (targets, before resolution of national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| sas.dhivehi | 86.36 | sas.dhivehi | 74.28 |
| sas.bengali | 8.60 | sas.bengali | 14.52 |
| sas.sinhalese | 1.16 | sas.indian_unspecified | 6.40 |
| sas.hindi | 0.82 | sas.sri_lankan_unspecified | 2.20 |
| sas.marathi | 0.21 | unk.no_response | 0.99 |
| dsa.telugu | 0.19 | sas.nepalese_unspecified | 0.82 |
| dsa.tamil | 0.17 | aun.indonesian_unspecified | 0.45 |
| dsa.sri_lankan_tamil | 0.16 | aun.filipino_unspecified | 0.33 |
| dsa.sri_lankan_moor | 0.15 |  |  |
| sas.bhojpuri | 0.13 |  |  |
