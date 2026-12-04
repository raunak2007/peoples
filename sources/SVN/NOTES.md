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

## Municipal placement (city detail, 4 Dec 2026)

`adapter.py` replaces the Tier 4 model; the national totals are still `national_targets.csv`.
- SiStat 05E4030S (register census 2021): residents whose first residence was abroad, by
  municipality (212) and origin group (former Yugoslavia 209,770, EU 64,772, other Europe 9,583,
  other 8,699). File in windows-1250.
- IPF municipality x group: rows = GISCO LAU 2024 municipal population (SURS 1 Jan 2024), columns =
  the targets. Seeds: ex-Yugoslav groups <- immigrants from former Yugoslavia; Bulgarians,
  Romanians, Slovaks, Germans <- EU-born; Ukrainians, Russians, Turks, English <- other Europe; Han
  <- other; Slovenes, Roma, no answer, other <- native-born (population - immigrants); Hungarians <-
  native-born of Lendava, Dobrovnik, Hodoš, Moravske Toplice, Šalovci (2% elsewhere); Italians <-
  native-born of Koper, Izola, Piran, Ankaran + EU-born.
- Result (stage): Jesenice 11% Serb / 9% Bosniak, Velenje 10% / 8%, Ljubljana 7% / 6%, Lendava 12%
  Hungarian, Koper and Piran 3% Italian.

### Verification (build 4 Dec 2026)
- Stage counts equal the targets (IPF column error < 1e-9). Final totals vs the model build:
  Slovenes +1.4%, Serbs -0.7%, Bosniaks -0.4%, Croats -5.7%, Albanians +4.3%, Hungarians -5.2%,
  Italians -11.6%, Germans -75% (target 0.076%; the model's homeland classes had given Germans and
  Austrians 0.36% + 0.11% through the spread of the 9% non-answers). The remaining differences come
  from `resolve` spreading the non-answers over municipal mixes instead of homeland classes, and from
  the second-generation overlay, which no longer applies the UN DESA stock as a floor once a country
  has an adapter (23,400 people added in the model build, 400 now; the targets already include
  immigrants).
- Build 22 s (was 6 s), peak RSS 1.4 GB.
