# Monaco (MCO) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Census nationality replaces the homeland map, which drew Monaco 77% Italian and had no Monégasques. Nationality is the only published origin variable (proxy).

Confidence: medium.

## Sources

- IMSEE (Monaco Statistics), 2023 population census report, table 3, nationality of residents (38,367) (https://en.gouv.mc/content/download/526542/6040204/file/2023%20Census%20Report.pdf#page=11); main shares confirmed by Monaco Tribune, April 2024

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| seu.italian_people | 77.34 | nwe.monegasque | 23.90 |
| nwe.french_people | 17.65 | nwe.french_people | 22.10 |
| mena.sephardi | 1.09 | seu.italian_people | 19.60 |
| mena.ashkenazi | 0.73 | unk.other_unspecified | 10.60 |
| mena.algerian_arab | 0.68 | nwe.english | 6.24 |
| mena.moroccan_arab | 0.45 | eeu.russian | 3.10 |
| seu.portuguese | 0.44 | nwe.swiss | 3.10 |
| mena.tunisian_arab | 0.29 | nwe.belgian | 2.70 |
| eeu.romanian | 0.27 | nwe.german_people | 2.40 |
| mena.amazigh_unspecified | 0.16 | seu.portuguese | 1.30 |
