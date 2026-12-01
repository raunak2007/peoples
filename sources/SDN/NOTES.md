# Sudan (SDN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

No census with ethnicity since 1956. Sudanese Arab 70% (CIA); EPR 2021 sizes for Beja, Nuba, Fur, Masalit, Zaghawa, Rashaida; Nubian 2% from a language proxy; the remaining ~7% (Fula/Fallata, Hausa, Berti, Daju, Tama, Ingessana, Maba, Uduk, Central Sudanic) is an author allocation with no cited size. Foreign-born 2.5% (`unk.foreign_unspecified`): UN DESA 2024 lists 2.3M (4.5%), halved for the 2023-26 war displacement; filled with UN origin mixes (mostly South Sudanese). Fixes audit 3 item 3 (Other Central Sudanic 26.4%).

Confidence: low-medium.

## Sources

- CIA World Factbook, Sudan, ethnic groups: 'Sudanese Arab (approximately 70%), Fur, Beja, Nuba, Ingessana, Uduk, Fallata, Masalit, Dajo, Gimir, Tunjur, Berti' (https://www.cia.gov/the-world-factbook/countries/sudan/)
- EPR Core 2021 group size for Sudan (Vogt et al. 2015, ETH Zurich), used for groups the CIA names without a share: Beja 0.09 (audit 3 range 0.06-0.09)
- EPR Core 2021 group size for Sudan (Vogt et al. 2015, ETH Zurich), used for groups the CIA names without a share: Nuba 0.07
- EPR Core 2021 group size for Sudan (Vogt et al. 2015, ETH Zurich), used for groups the CIA names without a share: Fur 0.03
- UN DESA International Migrant Stock 2024: 2.30M foreign-born in Sudan (4.5%
- Language proxy: Nobiin and Andaandi (Dongolawi) speakers in Sudan ~1M (Ethnologue, https://www.ethnologue.com/language/fia/ , /dgl/), ~2% (audit 3 item 3)
- EPR Core 2021 group size for Sudan (Vogt et al. 2015, ETH Zurich), used for groups the CIA names without a share: Masalit 0.015
- LOW CONFIDENCE author allocation of the residual ~7% to smaller groups the CIA names (no cited size)
- EPR Core 2021 group size for Sudan (Vogt et al. 2015, ETH Zurich), used for groups the CIA names without a share: Zaghawa 0.005
- EPR Core 2021 group size for Sudan (Vogt et al. 2015, ETH Zurich), used for groups the CIA names without a share: Rashaida 0.003

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mena.sudanese_arab | 48.73 | mena.sudanese_arab | 69.70 |
| nsa.other_central_sudanic | 26.42 | horn.beja | 9.00 |
| horn.beja | 8.62 | nsa.nuba | 7.00 |
| nsa.nuba | 6.69 | nsa.fur | 3.00 |
| nsa.fur | 2.86 | unk.foreign_unspecified | 2.50 |
| nsa.masalit | 1.44 | mena.nubian | 2.00 |
