# Laos (LAO) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. A `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock.

Replaces EPR 2021 sizes with the 2025 census (Lao Statistics Bureau, Annex Table 2.05, 50 ethnic groups of citizens). Hmong 11.0% (was 8.0%), Phu Tai 2.6% (was 4.3%), Tai 2.0% (was 4.0%), Akha 1.9% (was 1.0%). Yrou/Laven (40,478) uses the proposed leaf `msea.laven`; Nhaheun and other small groups go to Other Austroasiatic; Makong and Tri to Bru; Yae to Giẻ Triêng; Harak to Alak; Hor (Yunnanese Chinese) to Han. The 79,827 residents without Lao citizenship are `unk.foreign_unspecified` (UN stock).

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Lao Statistics Bureau, 2025 Population and Housing Census report, Table 4.3 and Annex Table 2.05: https://www.lsb.gov.la/phc/wp-content/uploads/2026/10/PHC2025_Report_ENG.pdf

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| msea.lao | 54.67 | msea.lao | 54.14 |
| msea.khmu | 10.93 | msea.hmong | 11.02 |
| msea.hmong | 7.96 | msea.khmu | 10.74 |
| msea.phu_tai | 4.31 | msea.bru | 3.46 |
| msea.tai_dam | 3.99 | msea.phu_tai | 2.60 |
| msea.bru | 3.15 | msea.tai_dam | 2.04 |
| msea.dai.tai_lue | 2.49 | tbu.hani.akha | 1.91 |
| msea.katang | 2.25 | msea.dai.tai_lue | 1.85 |
