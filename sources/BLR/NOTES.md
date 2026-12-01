# Belarus (BLR) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2019 (Belstat). Jews (0.15%) are written as `mena.ashkenazi`; the Jewish overlay then sets the cited DellaPergola total. 'Others' incl. not stated (2.3%) -> `unk.no_response`.

Confidence: high.

## Sources

- Belstat, Population Census 2019, nationality (https://belstat.gov.by/en/ofitsialnaya-statistika/publications/catalogues-of-statistical-publications/results-of-the-2019-population-census-in-the-republic-of-belarus), as tabulated in Wikipedia 'Demographics of Belarus'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| eeu.belarusian | 77.25 | eeu.belarusian | 84.89 |
| eeu.russian | 14.80 | eeu.russian | 7.51 |
| eeu.polish | 2.89 | eeu.polish | 3.06 |
| eeu.ukrainian | 2.08 | unk.no_response | 2.32 |
| tms.kazakh | 0.60 | eeu.ukrainian | 1.70 |
| tms.tatar.unspecified | 0.30 | mena.ashkenazi | 0.15 |
