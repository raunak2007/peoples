# Micronesia (Federated States of) (FSM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

The homeland map gave Pohnpeian 65%, Chuukese 0 (audit 4 item 19); this error was also exported to Guam, Kiribati, Nauru and Tuvalu through FSM's migrant mix. The 2010 census ethnicity table (universe: the population in the educational-attainment table, 52,776 of 102,843) is used as the national share. Mortlockese (Chuuk outer islands) go to `aun.other_micronesian`, as do Pohnpei's Pingelapese and Mokilese (estimate). UN stock for FSM (China 6,094, Puerto Rico 5,292 …) is implausible, so there is no `unk.foreign_unspecified` row.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- FSM Division of Statistics, 2010 Population and Housing Census, Table 2 'Ethnicity by state and educational attainment' (52,776 persons in the table), https://pacificweb.org/DOCS/fsm/census/html/FSM2010Education_files/sheet003.htm

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.pohnpeian | 64.93 | aun.chuukese | 43.37 |
| aun.kosraean | 12.71 | aun.pohnpeian | 26.20 |
| eas.han.unspecified | 7.55 | aun.other_micronesian | 7.48 |
| mix.puerto_rican | 5.16 | aun.kosraean | 6.74 |
| aun.nauruan | 2.26 | aun.yapese | 6.57 |
| seu.spanish | 1.17 | aun.yap_outer_islander | 5.32 |
| pma.itaukei | 0.83 | aun.outlier_polynesian | 1.49 |
| sas.indo_fijian | 0.53 | aun.filipino_unspecified | 0.91 |
