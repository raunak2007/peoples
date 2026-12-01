# Myanmar (MMR) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: Myanmar has released no census ethnicity. Starts from the previous build and sets the major groups to the official estimates quoted in the 2015 National Electrification Project ESMF (Shan 9% less Pa'O and Wa, Kayin 7%, Rakhine 4.5% (was 2.0%), Chin 2%, Mon 2%, Kachin 1.4%, Kayah 1%), Rohingya 550,000 (WHO 2025), Moken about 3,000 (HRW; was 63k), Wa 0.85% and Pa'O 0.8% (estimates); homeland relics Lao and Tày removed; Bamar is the remainder (64.8%). Indians use India's mix (known issue). Placement of Rakhine in Rakhine State still needs a GREG crosswalk fix.

Confidence: low. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Myanmar Ministry of Electric Power, National Electrification Project, draft ESMF (World Bank, April 2015), official ethnic population estimates: https://www.worldbank.org/content/dam/Worldbank/document/EAP/Myanmar/Myanmar_NEP-DRAFT_ESMF-English-April_8_2015.pdf
- WHO Myanmar Public Health Situation Analysis, March 2026 (Rohingya June 2025): https://cdn.who.int/media/docs/default-source/searo/whe/saa/2026-03-phsa-mmr.pdf
- Human Rights Watch (2015) Stateless at Sea (Moken): https://www.hrw.org/report/2015/06/25/stateless-sea/moken-burma-and-thailand
- previous build (docs/compositions.csv, 1 Dec 2026) for the unchanged groups

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| tbu.bamar | 67.91 | tbu.bamar | 64.76 |
| msea.shan | 8.49 | msea.shan | 7.35 |
| tbu.karen | 6.99 | tbu.karen | 7.00 |
| eas.han.unspecified | 3.06 | tbu.rakhine | 4.50 |
| tbu.chin | 2.10 | eas.han.unspecified | 3.06 |
| msea.mon | 2.00 | tbu.chin | 2.00 |
| tbu.rakhine | 2.00 | msea.mon | 2.00 |
| tbu.kachin | 1.50 | sas.indian_unspecified | 1.94 |
