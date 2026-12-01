# Iraq (IRQ) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces EPR 2021 (Arab 81, Kurd 16, Turkmen 1, Yazidi 1, Assyrian 0.1) and the UN
DESA migrant addition.

No census by ethnicity since 1957. Frame: CIA World Factbook (current edition) Arab 75-80%, Kurdish 15-20%, other 5%. Shares:
Kurd 17% (incl. Kaka'i/Yarsan and Feyli), Iraqi Turkmen 3% (references 2.7% 1997 census - 9% 1957 census/Ministry of Planning 2013;
LOW CONFIDENCE), Yazidi 1%, Shabak 300,000 (DFAT 2023: 250,000; US State Dept IRF 2023: 350,000-400,000), Christians 150,000
(Iraqi government estimate in USCIRF 2026: Assyrian/Chaldean/Syriac 140,000, Armenian 10,000), Sabean-Mandaean 12,500 (US State
Dept IRF 2023: 10,000-15,000), Afro-Iraqi 0.5% (~230,000; DFAT 2023: 0.2-2 million; proposed new leaf `mena.afro_iraqi`, LOW CONFIDENCE).
Immigrants listed from UN DESA 2024 (so no `unk.foreign_unspecified`): Syria-born 258,068 as 90% Kurd / 10% Syrian Arab (UNHCR:
~90% of Syrian refugees in Iraq live in the Kurdistan Region and are mostly Syrian Kurds), Turkey 20,972, Iran 14,747, Egypt 14,705,
Palestine 12,337, Jordan 10,581, Sudan 3,881, Yemen 2,049. Iraqi Arab = remainder (76.8%).

Kaka'i are not split from Kurds (religious community whose members mostly identify as Kurds). Placement still follows the
homeland map, which puts the Erbil plain and Sinjar in the Arab area (see taxonomy/proposed/mena_central_asia_notes.md).

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| mena.iraqi_arab | 81.13 | mena.iraqi_arab | 76.78 |
| iac.kurd | 16.08 | iac.kurd | 17.50 |
| iac.iraqi_turkmen | 1.00 | iac.iraqi_turkmen | 3.00 |
| iac.yazidi | 1.00 | iac.yazidi | 1.00 |
| mena.syrian | 0.47 | iac.shabak | 0.64 |
| mena.assyrian | 0.11 | mena.afro_iraqi | 0.50 |
