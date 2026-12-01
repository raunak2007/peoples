# Jersey (JEY) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Census self-described ethnicity replaces the homeland map, which made Jersey 99.8% 'Jersey people'. Jersey 44.4% and British 30.5% are confirmed by the parish profiles; the smaller categories are as reported by the auditor from table 3.4 (the States Assembly site blocks automated access). White South Africans take the settler rule for `edn.white_zaf`.

Confidence: medium.

## Sources

- Statistics Jersey, 2021 Census report (R.45/2023), table 3.4, ethnicity of residents (https://www.statesassembly.je/assemblyreports/2023/r.45-2023.pdf)
- Government of Jersey parish profiles 2021 (gov.je) for the main shares

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| nwe.jersey | 99.81 | nwe.jersey | 44.44 |
| mena.ashkenazi | 0.17 | nwe.english | 25.39 |
| mena.sephardi | 0.01 | seu.portuguese | 9.41 |
| mena.mizrahi | 0.01 | nwe.european_unspecified | 3.60 |
|  |  | eeu.polish | 3.00 |
|  |  | nwe.scottish | 2.71 |
|  |  | nwe.irish | 2.10 |
|  |  | nwe.welsh | 1.65 |
|  |  | eeu.romanian | 1.40 |
|  |  | mix.unspecified | 1.30 |
