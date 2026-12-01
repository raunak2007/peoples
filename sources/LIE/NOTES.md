# Liechtenstein (LIE) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Nationality replaces the homeland map plus UN birthplace stock, which read Liechtensteiners born in Swiss hospitals (Grabs, St Gallen) as Swiss: the map had Liechtensteiner 29.8%, Swiss 28.9%. The 2020 census gives a similar picture by residence at birth (Liechtenstein 58.1%, Switzerland 13.3%, other EEA 20.3%, other 8.3%); citizens include naturalised people, so 65.7% is an upper bound for Liechtensteiners (range 58–66%).

Confidence: medium.

## Sources

- Amt für Statistik Liechtenstein, Bevölkerungsstatistik 31 Dec 2023 (40,015 residents; foreigners 34.3%), nationality (statistikportal.li; foreigner share 34.3% confirmed; nationality shares as reported by the auditor)
- Amt für Statistik, Volkszählung 2020, Wohnsitz bei Geburt (range)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| nwe.liechtensteiner | 29.85 | nwe.liechtensteiner | 65.71 |
| nwe.swiss | 28.90 | nwe.swiss | 9.30 |
| nwe.austrian | 9.07 | nwe.austrian | 5.70 |
| nwe.german_people | 6.28 | nwe.german_people | 4.68 |
| seu.italian_people | 3.74 | seu.italian_people | 3.00 |
| seu.portuguese | 2.21 | seu.portuguese | 1.96 |
| eeu.serb | 2.00 | eeu.serb | 1.31 |
| iac.turkish | 1.82 | iac.turkish | 1.17 |
| seu.spanish | 1.44 | seu.spanish | 0.82 |
| nwe.french_people | 1.21 | eeu.bosniak | 0.46 |
