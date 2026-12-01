# Botswana (BWA) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file (EPR 2021 sizes and a GREG homeland mix before). Botswana's census asks no ethnicity (2011 home
  language: Setswana 77.3, Sekalanga 7.4, Shekgalagadi 3.4, English 2.8, Shona 2.0, Sesarwa 1.7, Sembukushu 1.6,
  Ndebele 1.0); many minority peoples speak Setswana at home, so language under-counts them.
- Natives are set to self-identification in Afrobarometer R9 (2022) and R10 (2024) (computed from the merged
  data with household weights; the two rounds agree within 1-2 points per group). The Tswana merafe (Bakwena,
  Bangwato, Bakgatla, Bangwaketse, Balete, Barolong, Batlokwa, Batawana, Bahurutshe ...) are summed into Tswana:
  they are chiefdoms of one people, not separate ethnic groups, and no census counts them.
- Result: Tswana 71.5 -> 52.6%, Kalanga 10.1 -> 14.1, Kgalagadi 2.5 -> 6.5, Tswapong 0.1 -> 5.8, San 2.5 -> 4.6,
  Mbukushu 1.4 -> 3.2, Birwa 1.0 -> 3.2. The CIA's undated 'Tswana 79%' is not used (references disagree:
  Tswana 52-79% depending on whether Setswana-speaking minorities identify as Tswana).
- Immigrants: UN DESA 2024 (4.3%) via `unk.foreign_unspecified` (Zimbabweans by Zimbabwe's mix).
- Whites: EPR's 1.5% kept but split Afrikaner/English (South African and British origin) instead of the generic
  European mix (Irish, Italian, Dutch, Swedish ...) that audit 5 flagged.

Confidence: medium (survey self-identification, adult citizens).

## Sources

- Afrobarometer merged data R9 and R10: https://www.afrobarometer.org/data/merged-data/
- Statistics Botswana, 2011 census home language (via CIA World Factbook)
- UN DESA International Migrant Stock 2024
- EPR 2021 (white share)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| bnt.tswana | 71.47 | bnt.tswana | 52.61 |
| bnt.kalanga | 10.09 | bnt.kalanga | 14.13 |
| bnt.shona | 2.72 | bnt.kgalagadi | 6.53 |
| ksf.san | 2.51 | bnt.tswapong | 5.79 |
| bnt.kgalagadi | 2.51 | ksf.san | 4.65 |
| bnt.herero | 2.14 | unk.foreign_unspecified | 4.30 |
| bnt.yeyi | 1.38 | bnt.birwa | 3.21 |
| bnt.mbukushu | 1.38 | bnt.mbukushu | 3.19 |
| bnt.birwa | 1.00 | bnt.yeyi | 2.02 |
| nwe.english | 0.58 | bnt.herero | 1.69 |
