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

## Audit 5 (2026-12-01): census 'other' split

The census residual 'other' (300,010, 0.77%) is now split: 90% in proportion to the State Statistics Committee counts of 1 January 2023
(Tatar 185,064, Korean 172,934, Ukrainian 67,013, Azerbaijani 41,305, Meskhetian Turk 34,620, Armenian 33,775, Roma/Lyuli 25,606,
Belarusian 18,419; Journal of Central Asian Studies table 2, quoted in audit 5, not re-opened), 10% kept as `unk.no_response`.
Those 2023 counts add up to 578,736, almost twice the 2026 residual, so either they were registration-based and overstated or the
census classified people differently; the shares (e.g. Koreans ~76,000) are LOW CONFIDENCE lower bounds. Reconcile when the census
publishes its full table. Placement (Tajiks at 3% everywhere, none in Samarkand/Bukhara) is a homeland-map issue (proposals notes).

### Before and after (audit 5)

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| tms.uzbek | 89.86 | tms.uzbek | 89.38 |
| iac.tajik | 3.33 | iac.tajik | 3.28 |
| tms.karakalpak | 2.22 | tms.karakalpak | 2.15 |
| tms.kazakh | 1.90 | tms.kazakh | 1.81 |
| eeu.russian | 1.58 | eeu.russian | 1.55 |
| tms.kyrgyz | 0.58 | tms.kyrgyz | 0.56 |
