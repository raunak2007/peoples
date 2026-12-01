# Tonga (TON) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

New: 2021 census ethnic responses (UNSD DYB; responses overlap, normalised): Tongan 94.3%, part-Tongan and part-European 2.2% (proposed leaf `mix.part_tongan`), Fijian, European, Chinese, Samoan, Indian. European split by estimate.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Tonga 2021 census, UNSD Demographic Yearbook table 26: https://data.un.org/Data.aspx?d=POP&f=tableCode%3A26%3BsexCode%3A0%3BareaCode%3A0%3BcountryCode%3A776%3BrefYear%3A2021

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.tongan | 99.04 | aun.tongan | 94.33 |
| pma.itaukei | 0.27 | mix.part_tongan | 2.21 |
| aun.samoan | 0.20 | pma.itaukei | 0.80 |
| sas.indo_fijian | 0.16 | eas.han.unspecified | 0.61 |
| eas.han.unspecified | 0.10 | aun.samoan | 0.51 |
|  |  | nwe.english | 0.42 |
|  |  | aun.other_polynesian | 0.30 |
|  |  | edn.nz_european | 0.25 |
