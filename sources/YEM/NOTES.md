# Yemen (YEM) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces EPR 2021 (Yemeni 100%) + UN DESA migrants (286k Somalis, a 2000s figure).

- Muhamasheen 500,000 (UNHCR 2021: 0.5-3.5 million; low end), proposed new leaf `mena.muhamasheen`. LOW CONFIDENCE.
- Mahri 0.2% (Al Mahrah governorate 88,594 in the 2004 census, not all Mahri) and Soqotri 50,000 (Univ. of Leeds MSAL documentation;
  Socotra 42,842 in 2004), Soqotri proposed as new leaf `mena.soqotri`.
- Somali 45,000 and Ethiopian 70,000: UNHCR registered 61,240 refugees and asylum-seekers (Jan 2025), mainly Somali and Ethiopian;
  IOM DTM: ~55,500 migrants (mostly Ethiopian) in government areas, Feb 2025. LOW CONFIDENCE.
- Yemeni = remainder 98.2%.

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| mena.yemeni | 99.13 | mena.yemeni | 98.19 |
| horn.somali | 0.69 | mena.muhamasheen | 1.21 |
| mena.sudanese_arab | 0.03 | mena.mahri | 0.20 |
| mena.iraqi_arab | 0.02 | horn.ethiopian_unspecified | 0.17 |
| nsa.other_central_sudanic | 0.02 | mena.soqotri | 0.12 |
| mena.egyptian.unspecified | 0.02 | horn.somali | 0.11 |
