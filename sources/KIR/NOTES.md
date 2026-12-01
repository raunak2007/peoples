# Kiribati (KIR) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

No homeland polygon or EPR target covers Kiribati, so the build filled 100% of the population from the migrant mix (Nauruan 32%, Pohnpeian 31%, I-Kiribati 0%; audit 4 item 15). Census 2015 ethnicity fixes it.

Confidence: high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Kiribati National Statistics Office, 2015 Population and Housing Census (110,136), ethnicity, as tabulated in Wikipedia 'Demographics of Kiribati'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.nauruan | 32.23 | aun.i_kiribati | 96.20 |
| aun.pohnpeian | 30.88 | mix.part_i_kiribati | 1.80 |
| pma.itaukei | 8.84 | unk.foreign_unspecified | 1.80 |
| sas.indo_fijian | 6.59 | aun.tuvaluan | 0.20 |
| aun.kosraean | 5.71 |  |  |
| eas.han.unspecified | 4.23 |  |  |
| nwe.english | 2.10 |  |  |
| mix.puerto_rican | 1.81 |  |  |
