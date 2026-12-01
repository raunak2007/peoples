# Jordan (JOR) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Census 2015 nationality replaces the EPR + homeland model, which had 1.26% 'Emirati' from the `_any_country` fallback for GREG 'Arabs of Saudi Arabia' (audit 4 item 12). The census does not record origin among Jordanian citizens. Palestinian-origin citizens are set to 55% of citizens (sources range from 'about half' to two-thirds); with non-citizen Palestinians this gives Palestinians 44.8% of residents. Circassians, Chechens, Armenians, Dom and Kurds are taken from published estimates and subtracted from East Bank Jordanians. The census is from 2015: Syrians have partly returned since December 2024 and the population is now about 11.5M. No `unk.foreign_unspecified` row.

Confidence: medium (nationality) / low (Palestinian-origin split). Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Department of Statistics Jordan, Population and Housing Census 2015, population by nationality (9,531,712), via Fanack 'Population of Jordan' (https://fanack.com/jordan/population-of-jordan/) and Wikipedia 'Demographics of Jordan'
- Circassians 100,000-170,000 (Wikipedia 'Demographics of Jordan'
- Chechens about 10,000 (Wikipedia 'Demographics of Jordan')
- Armenians about 5,000 (2009 estimate, Wikipedia 'Demographics of Jordan')
- Dom about 70,000 (Wikipedia 'Demographics of Jordan')
- Kurds of Jordanian citizenship

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| mena.palestinian | 48.07 | mena.palestinian | 44.82 |
| mena.jordanian | 26.76 | mena.jordanian | 28.65 |
| mena.syrian | 11.90 | mena.syrian | 13.28 |
| mena.egyptian.unspecified | 6.32 | mena.egyptian.unspecified | 6.68 |
| mena.iraqi_arab | 1.72 | mena.iraqi_arab | 1.37 |
| iac.kurd | 1.43 | iac.circassian | 1.36 |
| mena.emirati | 1.26 | eeu.dom | 0.73 |
| mena.egyptian.copt | 0.61 | sas.bangladeshi_unspecified | 0.62 |
