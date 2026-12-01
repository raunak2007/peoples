# Uzbekistan (UZB) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2025/26 preliminary results (Statistics Agency, reported 30 Jun 2026). 'Other nationalities' (0.77%: Koreans, Tatars, Ukrainians…) are not itemised in the release and are `unk.no_response`. Replace when the final ethnic table is published (Koreans ~0.17M are then visible).

Confidence: high.

## Sources

- Uzbekistan Population and Agricultural Census 2025/26 preliminary results (Statistics Agency), via Kun.uz 30 Jun 2026 https://kun.uz/en/news/2026/06/30/census-ethnic-uzbeks-account-for-nearly-90-of-uzbekistans-population-7299d4

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| tms.uzbek | 83.32 | tms.uzbek | 89.38 |
| eeu.russian | 7.94 | iac.tajik | 3.28 |
| iac.tajik | 5.24 | tms.karakalpak | 2.15 |
| tms.karakalpak | 2.60 | tms.kazakh | 1.81 |
| eeu.ukrainian | 0.30 | eeu.russian | 1.55 |
| tms.tatar.unspecified | 0.10 | unk.no_response | 0.77 |
