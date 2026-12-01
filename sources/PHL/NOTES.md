# Philippines (PHL) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. A `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock.

Replaces the EPR 2021 sizes (which had 'Filipino, unspecified' 4.3%, Han 1.5% and equal synthetic splits for many indigenous peoples) with the PSA 2020 census ethnicity table. PSA blocks scripts, so counts come from the World Bank (2024) report 'No Data No Story: Indigenous Peoples in the Philippines', Appendix A, which lists every census ethnicity as a percent of four categories (IP 8.21M, IP-and-Muslim 1.25M, Muslim 5.87M, other 93.09M); category totals are derived from the counts the same report and the PSA release quote (Kankanaey 466,961; Sama Bangingi 124,635; Maguindanao 2,021,099; Tagalog 28,273,666). Sub-groups are folded into their existing leaf (Kalinga-*, Manobo-*, Itneg-*, Mangyan groups, Ayangan/Tuwali -> Ifugao, Applai -> Kankanaey, Agta/Dumagat -> Aeta, Sama groups, Kolibugan -> Subanen, Tagakaulo -> B'laan, Caviteño -> Tagalog, Chavacano variants -> Zamboangueño). Itawes, Bago, Bantoanon, Cagayanen, Davaweño and Panay Bukidnon use proposed leaves (taxonomy/proposed/east_se_asia_pacific_new_leaves.csv). 'Other local ethnicity' (0.77%, includes Aklanon, which the census does not list separately) and not reported go to `unk.no_response`. Foreign ethnicities 230,917: Chinese 102,577 to Han, the rest `unk.foreign_unspecified` (filled from UN stock). Chinese Filipinos who report a Philippine ethnicity are not shown as Han (EPR had 1.5%). Placement inside the country is unchanged (homeland map; see the audit 5 notes for the province-table request). The Philippine mix exported to Guam, Hong Kong etc. changes with this build.

Confidence: high (census counts), medium (sub-group folding). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Philippine Statistics Authority (PSA), 2020 Census of Population and Housing, ethnicity (household population 108,667,043): https://psa.gov.ph/content/ethnicity-philippines-2020-census-population-and-housing (blocked to scripts)
- World Bank (2024), No Data No Story: Indigenous Peoples in the Philippines, Figures 5-6 and Appendix A Tables A1-A4 (based on PSA CPH 2020): https://thedocs.worldbank.org/en/doc/baa43cc91ec55266a538e9023c528bd7-0070062024/original/No-Data-No-Story-Indigenous-Peoples-in-the-Philippines.pdf
- PSA 2020 CPH, top ten foreign ethnicities (Chinese 102,577 of 230,917), via search extract of the PSA release

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.tagalog | 25.75 | aun.tagalog | 26.48 |
| aun.bisaya | 13.74 | aun.bisaya | 14.28 |
| aun.cebuano | 7.73 | aun.ilocano | 8.05 |
| aun.ilocano | 7.73 | aun.cebuano | 7.99 |
| aun.hiligaynon | 6.87 | aun.hiligaynon | 7.92 |
| aun.bikol | 6.01 | aun.bikol | 6.51 |
| aun.filipino_unspecified | 4.29 | aun.waray | 3.78 |
| aun.waray | 3.43 | aun.kapampangan | 2.95 |
