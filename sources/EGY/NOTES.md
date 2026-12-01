# Egypt (EGY) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces EPR 2021 (Egyptian 91, Copt 9) and the UN DESA migrant addition.

- Copt 5.5%: no published religion data from the 2006 census; censuses 1986/1996 gave 5.7-5.9% Christian (CAPMAS); Pew Research (2011)
  puts Christians at ~5% from the 2006 census and 2008 DHS. Church/survey figures run to 10%+ (range 4.8-10.3%). LOW-MEDIUM confidence.
- Egyptian Bedouin ~1,000,000 (Australian DFAT, Country Information Report Egypt 2025, para 3.2).
- Nubian 300,000 (DFAT 2025 para 3.8: 300,000 to several million; low end used).
- Sudanese 1,000,000 (UNHCR registered 851,947 on 30 June 2026; Government of Egypt ~1.5 million arrivals since April 2023), split by
  Sudan's national targets (this removes the 134,500 'Other Central Sudanic' relic of the old Sudan mix).
- Other refugees/migrants: UNHCR 30 June 2026 (South Sudanese 56,789, Eritreans 45,518, Ethiopians 19,001) and UN DESA 2024 (Syria-born
  156,146, Palestine 89,239, Somalia 50,036, China 34,659, Russia 26,357, Iraq 20,517, UK 15,793, Germany 11,205, Yemen 10,716).
  Because immigrants are listed, there is no `unk.foreign_unspecified`; smaller origins are dropped.
- Egyptian (Muslim) = remainder 92.1%.
Placement: Copts are still spread at one national rate (homeland map has no Coptic area); see proposals notes.

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| mena.egyptian.unspecified | 90.18 | mena.egyptian.unspecified | 92.09 |
| mena.egyptian.copt | 8.92 | mena.egyptian.copt | 5.50 |
| mena.sudanese_arab | 0.21 | mena.egyptian.bedouin | 0.85 |
| nsa.other_central_sudanic | 0.11 | mena.sudanese_arab | 0.61 |
| mena.syrian | 0.11 | mena.nubian | 0.27 |
| mena.palestinian | 0.07 | mena.syrian | 0.13 |
