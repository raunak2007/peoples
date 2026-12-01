# Isle of Man (IMN) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Census self-identified ethnicity replaces the homeland map plus UN stock (Manx 55.2%; Afro-Caribbean 1.2% was twice the Island's whole Black population and came from the UK mix, as did 'White, Northern Ireland' and Zulu/Xhosa). Asian and Black residents have no published country split here, so they stay as continent-only answers.

Confidence: high for Manx/British/Irish, low for the small groups.

## Sources

- Isle of Man Government, Census 2021 (84,069 residents), ethnicity (counts as quoted by populationdata.org.uk and iomtoday.co.im; official CD23 reports at nwinquiry.gov.im)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| nwe.manx | 55.18 | nwe.manx | 48.25 |
| nwe.english | 27.75 | nwe.english | 31.98 |
| nwe.scottish | 2.97 | nwe.european_unspecified | 5.30 |
| nwe.irish | 2.05 | nwe.scottish | 3.42 |
| nwe.welsh | 1.79 | unk.asian_unspecified | 3.10 |
| afd.afro_caribbean | 1.22 | nwe.irish | 2.70 |
| nwe.white_nir | 1.21 | nwe.welsh | 2.07 |
| nwe.british_unspecified | 0.87 | mix.unspecified | 1.00 |
| nwe.european_unspecified | 0.83 | nwe.british_unspecified | 0.98 |
| sas.bengali | 0.55 | unk.black_unspecified | 0.60 |
