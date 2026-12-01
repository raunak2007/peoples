# Malaysia (MYS) — notes

**Source.** Census 2020 by district and ethnicity from OpenDOSM `population_district` (rows dated
2020-01-01 sum to 32,447.1 thousand, the census count; 2021+ rows are estimates, not used).
Six categories: Bumiputera Malay, other Bumiputera, Chinese, Indian, other citizens, non-citizens.

**Not obtained.** Detailed groups (Iban, Kadazan-Dusun, Bajau, Bidayuh, Melanau, Murut, Orang
Asli; Chinese dialect groups; Indian groups) exist only in DOSM PDF reports; dosm.gov.my pages are
JS-rendered and no table was reachable. So other Bumiputera → `aun.unspecified` (low; wanted leaf:
"Other Bumiputera, unspecified (Malaysia)" under aun.nfs), Chinese → `eas.han.unspecified`, Indian →
`sas.indian_unspecified`, non-citizens → `unk.foreign_unspecified`. This loses the Tier 4 model's
(modelled) Iban/Kadazan pattern but every count is now a census count.

**Check.** Malay 52.12 vs 52.12, Chinese 21.15 vs 21.24, other Bumiputera 11.58 vs 11.51, Indian
6.13 vs 6.16, non-citizens 8.35 vs 8.29. Six data districts (Membakut, Gedong, Lingga, Pantu,
Sebuyau, Siburan) appear only in later years; 2020 has the 160 boundary districts.
