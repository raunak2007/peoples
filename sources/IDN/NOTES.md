# Indonesia (IDN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

BPS Population Census 2010, new classification (Ananta et al. 2015, ISEAS/BPS, 145 groups + Others), every row mapped to a leaf. Batak (3.58%) and Dayak (1.36%) are single census categories and are split over their sub-group leaves in proportion to the previous model. Small South Sumatran/Bengkulu Malayic groups (Ogan, Musi, Rawas, Enim, Rambang, Lembak, Daya, Kaur, Pekal, Mukomuko, Aneuk Jamee, Singkil) go to `aun.other_sumatra`; Bangka, Belitung and Tamiang to `aun.malay`; Luwu to `aun.toraja`; Duri to `aun.massenrempulu`; Mbojo and Dompu to `aun.bima`; Arabs to `mena.yemeni` (Hadhrami origin). Javanese includes Tengger and Samin (census). 'Others' (0.93%) is `unk.no_response`. Chinese 1.20% is the census figure (EPR used 2%; an undercount is possible). Lampung and Palembang now get their census sizes (0.58%, 0.53%), so the Javanese transmigrant areas of Lampung/South Sumatra will show as Javanese. Upgrade: an IPUMS-I 2010 adapter (province-level) would supersede this file.

Confidence: high.

## Sources

- BPS Population Census 2010 (SP2010), new classification of 2010 census raw data: Ananta, Arifin, Hasbullah, Handayani & Pramono (2015) Demography of Indonesia's Ethnicity, ISEAS/BPS, pp.119-122

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| aun.javanese | 44.94 | aun.javanese | 40.06 |
| aun.sundanese | 12.98 | aun.sundanese | 15.50 |
| aun.madurese | 4.99 | aun.malay | 4.09 |
| aun.lampung | 3.41 | aun.madurese | 3.03 |
| aun.palembang | 3.17 | aun.betawi | 2.88 |
| aun.malay | 3.03 | aun.minangkabau | 2.73 |
