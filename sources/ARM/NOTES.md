# Armenia (ARM) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces EPR 2021 + homeland map, which gave 19,200 Pontic Greeks (census: 365 Greeks).

Source: Statistical Committee of Armenia, 2022 census, de jure population by ethnicity (2,932,731): Armenian 98.055, Yazidi 1.060,
Russian 0.480, Assyrian 0.094, Kurd 0.057, Ukrainian 0.034, Greek 0.012, other 0.189, refused 0.019 (UN Demographic Yearbook shares
quoted in audit 5; counts confirmed by Wikipedia 'Ethnic minorities in Armenia': Yazidis 31,077, Russians 14,074, Assyrians 2,754).
Other and refused → `unk.no_response`. Confidence: high.

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| iac.armenian_people | 96.86 | iac.armenian_people | 98.06 |
| iac.yazidi | 1.14 | iac.yazidi | 1.06 |
| seu.pontic_greek | 0.65 | eeu.russian | 0.48 |
| eeu.russian | 0.61 | unk.no_response | 0.21 |
| iac.persian_people | 0.11 | mena.assyrian | 0.09 |
| iac.kurd | 0.10 | iac.kurd | 0.06 |
