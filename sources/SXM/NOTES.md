# Sint Maarten (SXM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

The build had no native targets, so 100% came from the migrant mix and native Sint Maarteners were absent (audit 4 item 15).

Confidence: medium. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- CIA World Factbook (2011 est.), Sint Maarten population by nationality

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| afd.haitian | 14.10 | unk.foreign_unspecified | 68.00 |
| afd.jamaican | 9.28 | afd.sint_maartener | 32.00 |
| mix.mestizo_dom | 7.10 |  |  |
| seu.spanish | 6.76 |  |  |
| afd.dominica | 6.29 |  |  |
| afd.guadeloupean | 5.99 |  |  |
| sas.indo_caribbean | 5.49 |  |  |
| afd.curacaoan | 4.39 |  |  |
