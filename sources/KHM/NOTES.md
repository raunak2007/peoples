# Cambodia (KHM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: replaces EPR + homeland map (which had Mạ 0.6%, Malay 0.2%, Viet 1.0%, no Jarai) with the 2019 census: Ethnic Minorities report Table 2.3 (Cham 275,217; Bunong 36,585; Tampuan 36,373; Jarai 26,922; Kreung 21,453; Kuy 16,762; Brao 10,086; Kavet 7,569 -> Brao; Kraol 5,630 -> Mnông; Stieng 4,908 ...) and mother tongue (Vietnamese 0.5%, Chinese 0.6%, Lao 0.1%; secondary citation). Chinese by ethnicity may be up to 1.5% (CSES 2019/20). Placement of Viet in the north-east (a GREG Vietnamese polygon) is not fixed here.

Confidence: high (minorities), medium (Vietnamese/Chinese shares). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- National Institute of Statistics, General Population Census 2019, thematic report Ethnic Minorities, Table 2.3: https://nis.gov.kh/nis/Census2019/Ethnic%20Minorities.pdf
- Ministry of Planning, National Report on the Demographic and Socio-Economic Situation of Indigenous Peoples (2024, census-based): https://data.opendevelopmentcambodia.net/dataset/b7834fbc-b9d3-484a-b60a-0f117ca258aa
- Census 2019 mother tongue shares (Vietnamese 0.5%, Chinese 0.6%, Lao 0.1%) as cited by SBS Cultural Atlas and Wikipedia 'Demographics of Cambodia'

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| msea.khmer | 94.58 | msea.khmer | 95.87 |
| aun.cham | 1.97 | aun.cham | 1.77 |
| msea.viet | 1.00 | eas.han.unspecified | 0.60 |
| msea.ma | 0.58 | msea.viet | 0.50 |
| msea.kuy | 0.26 | msea.mnong | 0.27 |
| msea.mnong | 0.26 | msea.tampuan | 0.23 |
| eas.han.unspecified | 0.23 | aun.jarai | 0.17 |
| aun.malay | 0.23 | msea.kreung | 0.14 |
