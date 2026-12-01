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


## Audit 5 (1 Dec 2026)

Audit 5: census groups of 50,000 or more that were folded into catch-alls get their own (proposed) leaves: Ogan, Rawas, Enim, Lembak, Rambang, Daya, Aneuk Jamee, Singkil (from Other Sumatran), Bangka, Belitung, Tamiang (from Malay), Luwu (from Toraja), Buol, Mamuju (from Other Sulawesi), Paser (from Other Bornean), Makian, Saparua (from Other Nusa Tenggara and Maluku). Musi goes to `aun.palembang` and Lauje to `aun.tomini` (existing alt names). Groups under 50,000 stay in the catch-alls. Indian diaspora (134,817, MEA 2025) taken from 'Others' (Tamil/Sindhi estimate). Placement problems (Betawi, Bantenese, Cirebonese, Papuans spread nationwide) need a province-level source; see the audit 5 notes.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Ananta et al. (2015) Demography of Indonesia's Ethnicity, ISEAS/BPS, pp. 119-122 (as before)
- India Ministry of External Affairs, Data on Indian Diaspora Abroad, January 2025: https://www.mea.gov.in/Images/CPV/1508-12-02-2026-en.pdf

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.javanese | 40.26 | aun.javanese | 40.06 |
| aun.sundanese | 15.60 | aun.sundanese | 15.50 |
| aun.malay | 4.14 | aun.malay | 3.70 |
| aun.madurese | 3.07 | aun.madurese | 3.03 |
| aun.betawi | 2.91 | aun.betawi | 2.88 |
| aun.minangkabau | 2.76 | aun.minangkabau | 2.73 |
| aun.bugis | 2.74 | aun.bugis | 2.71 |
| aun.bantenese | 1.99 | aun.bantenese | 1.96 |
