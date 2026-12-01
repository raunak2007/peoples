# Fiji (FJI) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: 2017 census (iTaukei 62.8%, Indo-Fijian 32.7%, others 4.5%); the 'others' are split by the 2007 census composition of others (UNSD Demographic Yearbook): Rotuman, Part European (`mix.part_european_fji`), Chinese, European, Other Pacific Islander (Banabans of Rabi, Kioa Tuvaluans, Solomon descendants by estimate). No UN stock is added, so the stale Kiribati-export relics (Pohnpeian, Nauruan) disappear.

Confidence: high (main groups), low (Other Pacific split). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Fiji Bureau of Statistics, 2017 Census (iTaukei 555,499; Indo-Fijian 289,237; others 40,151), as tabulated in Wikipedia 'Demographics of Fiji' (citing the Statistics Fiji census dashboard)
- Fiji 2007 census by ethnic group, UNSD Demographic Yearbook table 26: https://data.un.org/Data.aspx?d=POP&f=tableCode%3A26%3BsexCode%3A0%3BareaCode%3A0%3BcountryCode%3A242%3BrefYear%3A2007

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| pma.itaukei | 61.02 | pma.itaukei | 62.78 |
| sas.indo_fijian | 36.25 | sas.indo_fijian | 32.69 |
| aun.rotuman | 1.25 | unk.other_unspecified | 1.17 |
| sas.bengali | 0.18 | mix.part_european_fji | 1.02 |
| aun.tongan | 0.16 | aun.rotuman | 0.98 |
| nwe.english | 0.14 | eas.han.unspecified | 0.45 |
| eas.han.unspecified | 0.13 | aun.i_kiribati | 0.32 |
| aun.pohnpeian | 0.11 | nwe.english | 0.17 |
