# Malta (MLT) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Census 2021 citizenship replaces the homeland map plus UN birthplace stock, which turned 87k UK-, Australia- and Canada-born residents (mostly returning Maltese emigrants and their children) into 11% English/Scottish/Irish (audit 4 item 20). Census: 404,113 Maltese citizens, 10,614 British citizens against 54,739 UK-born (UN DESA 2024). The ten listed citizenships are taken as published. The three residual blocks ('Other EU', 'Other European', 'Other') are split by UN DESA 2024 birthplace stock (estimate). UN stock is old for recent labour migrants (it has only 1,375 India-born against 7,764 Indian citizens), and nationalities missing from it (e.g. Colombians) are not represented in 'Other'. The population grew to about 574k by 2024 mostly by immigration, so the foreign share today is higher than in 2021. No `unk.foreign_unspecified` row.

Confidence: medium. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- NSO Malta, Census of Population and Housing 2021, population by citizenship (519,562

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| seu.maltese | 65.00 | seu.maltese | 77.78 |
| nwe.english | 8.80 | seu.italian_people | 2.66 |
| seu.italian_people | 1.84 | nwe.british_unspecified | 2.04 |
| horn.somali | 1.43 | sas.indian_unspecified | 1.49 |
| nwe.scottish | 1.34 | aun.filipino_unspecified | 1.46 |
| nwe.german_people | 1.29 | horn.somali | 1.27 |
| nwe.irish | 1.10 | eeu.serb | 1.06 |
| mena.libyan_arab | 0.94 | nwe.german_people | 0.88 |
