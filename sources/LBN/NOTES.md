# Lebanon (LBN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

No census since 1932. Citizens (81.5%) split by the Statistics Lebanon 2023 sect estimate cited by the US State Department; 'other Christian' 6.86 split Greek Catholic 4.0 / Armenian 2.0 / other 0.86 (author split). Palestinians 3.5% (2017 LPDC/CAS/PCBS count 174,422 plus those outside camps). Syrians 15% (~0.9M): between UNHCR-registered (~0.75M) and the Government's 1.5M, after 2025 returns; LOW confidence. Migrant domestic workers (~0.2M) are not included.

Confidence: low-medium.

## Sources

- Statistics Lebanon 2023 estimate of the citizen population by sect (cited by the US State Department, 2023 Report on International Religious Freedom: Lebanon
- Syrians: Government of Lebanon estimate 1.5M (2024) vs ~0.75M UNHCR-registered, less 2025 returns after the fall of the Assad government
- LPDC/CAS/PCBS 2017 census of Palestinian camps and gatherings: 174,422 (https://www.pcbs.gov.ps/portals/_pcbs/PressRelease/Press_En_Leb-24-12-2017-en.pdf) plus Palestinians outside camps and from Syria: ~3.5% (audit 3 item 22)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mena.lebanese.shia | 24.55 | mena.lebanese.shia | 26.25 |
| mena.palestinian | 15.57 | mena.lebanese.sunni | 25.44 |
| mena.lebanese.sunni | 15.34 | mena.syrian | 15.00 |
| mena.lebanese.maronite | 12.27 | mena.lebanese.maronite | 13.05 |
| mena.syrian | 11.37 | mena.lebanese.greek_orthodox | 6.20 |
| mena.druze | 5.00 | mena.druze | 4.48 |

## Audit 5 (2026-12-01): migrant workers added

IOM Lebanon, Migrant Presence Monitoring 2023 (data April-June 2023; report opened): 160,738 migrants - Ethiopian 58,772,
Bangladeshi 36,145, Sudanese 14,613, Egyptian 12,630, Filipino 9,252, other 29,326 (84 nationalities). Added as Ethiopian and
Bangladeshi national-origin leaves (resolved with each origin's mix), Sudanese Arab, Egyptian, Filipino; 'other' → `unk.no_response`.
All other rows scaled by 0.972. A 2026 round (audit 5, not opened: 164,490; Ethiopian 43%, Bangladeshi 22%) is similar.
Still open: the confession mix is national, so every district shows the same mix (proposals notes: per-district split from
electoral rolls needs an adapter).

### Before and after (audit 5)

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| mena.lebanese.shia | 26.25 | mena.lebanese.shia | 25.53 |
| mena.lebanese.sunni | 25.44 | mena.lebanese.sunni | 24.74 |
| mena.syrian | 15.00 | mena.syrian | 14.59 |
| mena.lebanese.maronite | 13.04 | mena.lebanese.maronite | 12.69 |
| mena.lebanese.greek_orthodox | 6.20 | mena.lebanese.greek_orthodox | 6.03 |
| mena.druze | 4.48 | mena.druze | 4.36 |
