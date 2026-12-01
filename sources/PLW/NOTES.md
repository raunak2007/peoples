# Palau (PLW) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

The build filled 100% from the migrant mix (Tagalog 18%, Palauan 0%; audit 4 item 15). The 2020 census ethnic shares fix it. The Asian 21.7% is split by UN birthplace stock (mostly Filipino), Filipinos resolve through the Philippines' mix.

Confidence: medium-high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Republic of Palau 2020 Census of Population and Housing, ethnicity (2020 est. as reported by the CIA World Factbook / Wikipedia 'Demographics of Palau')

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.tagalog | 17.52 | aun.palauan | 73.00 |
| aun.bisaya | 8.92 | aun.filipino_unspecified | 17.64 |
| eas.han.unspecified | 8.45 | eas.han.unspecified | 2.84 |
| aun.ilocano | 7.80 | aun.carolinian | 2.00 |
| aun.pohnpeian | 6.89 | aun.other_micronesian | 1.40 |
| aun.cebuano | 6.63 | edn.white_usa | 1.20 |
| aun.hiligaynon | 4.17 | eas.japanese | 0.83 |
| aun.bikol | 4.01 | aun.chamorro | 0.70 |
