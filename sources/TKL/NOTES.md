# Tokelau (TKL) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

The build filled 100% from the migrant mix (Samoan 47%, English 22%; audit 4 item 15).

Confidence: high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Tokelau 2016 Census of Population and Dwellings, ethnicity (as cited by the CIA World Factbook and Wikipedia 'Tokelau')

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.samoan | 47.14 | aun.tokelauan | 84.00 |
| nwe.english | 22.12 | aun.samoan | 6.70 |
| aun.maori | 5.06 | unk.foreign_unspecified | 6.50 |
| nwe.scottish | 4.97 | aun.tuvaluan | 2.80 |
| eas.han.unspecified | 4.43 |  |  |
| nwe.german_people | 4.11 |  |  |
| nwe.dutch_people | 4.10 |  |  |
| afd.afro_puerto_rican | 3.92 |  |  |


## Audit 5 (1 Dec 2026)

Audit 5: replaced the earlier figures (84/6.7/2.8, from Wikipedia) with the 2016 census table published by UNSD: Tokelauan 772, part Tokelauan 160 (proposed leaf `mix.part_tokelauan`), Tuvaluan 90, Samoan 69, other 96, unknown 9 (1,197). No UN stock is added.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Tokelau 2016 census, UNSD Demographic Yearbook table 26: https://data.un.org/Data.aspx?d=POP&f=tableCode%3A26%3BsexCode%3A0%3BareaCode%3A0%3BcountryCode%3A772%3BrefYear%3A2016

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.tokelauan | 84.01 | aun.tokelauan | 64.49 |
| aun.samoan | 9.61 | mix.part_tokelauan | 13.37 |
|  |  | unk.other_unspecified | 8.02 |
|  |  | aun.tuvaluan | 7.52 |
|  |  | aun.samoan | 5.76 |
|  |  | unk.no_response | 0.75 |
|  |  | nwe.english | 0.08 |
