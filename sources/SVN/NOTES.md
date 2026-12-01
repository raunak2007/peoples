# Slovenia (SVN) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

The 2002 census (the last with ethnicity) applied to Slovenian citizens, plus foreign citizens in 2025 by citizenship with each country's mix, replaces EPR sizes plus UN birthplace stock. The old model read every Croatia- or Bosnia-born resident as Croat, Serb or Bosniak (Serb 5.3%, Croat 3.8%, Bosniak 4.2%), although the 2002 census shows that many of them declared as Slovenes or did not declare. Kosovo citizens (29,905, nearly all Albanian) were missing. Limitations: naturalisations since 2002 are counted with the 2002 composition; Bosnian citizens take Bosnia's national mix.

Confidence: medium.

## Sources

- SURS Census 2002, table 53, population by ethnic affiliation (1,964,036) (https://www.stat.si/popis2002/en/rezultati_html/SLO-T-53ENG.htm)
- SiStat 05E1008S, population by country of citizenship, 1 January 2025 (2,130,850; foreign citizens 214,931) (pxweb.stat.si API)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| eeu.slovene | 82.26 | eeu.slovene | 74.68 |
| eeu.serb | 5.26 | unk.no_response | 9.00 |
| eeu.bosniak | 4.24 | eeu.serb | 4.41 |
| eeu.croat | 3.78 | eeu.bosniak | 3.55 |
| eeu.macedonian | 0.73 | eeu.croat | 2.89 |
| eeu.hungarian_people | 0.47 | seu.albanian_people | 1.83 |
| nwe.german_people | 0.44 | eeu.macedonian | 0.73 |
| seu.italian_people | 0.41 | eeu.muslim_nationality | 0.48 |
| seu.albanian_people | 0.38 | eeu.ukrainian | 0.41 |
| eeu.russian | 0.24 | eeu.hungarian_people | 0.36 |
