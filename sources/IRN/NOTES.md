# Iran (IRN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

No official ethnic statistics. CIA 2014 estimate (last edition with shares). Persian 61% split Persian/Mazandarani/Gilaki and Lur 6% split Lur/Bakhtiari and 'Turkmen and Turkic tribes' split Turkmen/Qashqai/other Oghuz/Khorasani Turk, all in proportion to the previous model. Armenians 0.1% and Assyrians 0.03% from the 2016 census religion count (130,158 Christians), replacing EPR's 0.58%/0.34%. Afghans 2.5% as `unk.foreign_unspecified` (UN stock mix = Afghanistan's mix, which is more Pashtun than Afghans in Iran probably are).

Confidence: low.

## Sources

- CIA World Factbook, Iran, ethnic groups (2014 est., last edition with shares): Persian 61%, Azeri 16%, Kurd 10%, Lur 6%, Baloch 2%, Arab 2%, Turkmen and Turkic tribes 2%, other 1%
- Afghans in Iran: Census 2016 counted ~1.58M Afghan nationals
- Statistical Centre of Iran, Census 2016: 130,158 Christians in total (Minority Rights Group, https://minorityrights.org/communities/christians/)
- Census 2016 Christians (see Armenian row)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| iac.persian_people | 49.55 | iac.persian_people | 56.19 |
| iac.azerbaijani | 23.06 | iac.azerbaijani | 15.60 |
| iac.kurd | 7.71 | iac.kurd | 9.75 |
| mena.arab_irn | 2.90 | iac.lur | 4.04 |
| iac.lur | 2.24 | unk.foreign_unspecified | 2.50 |
| tms.turkmen | 2.00 | iac.baloch | 1.95 |

## Audit 5 (2026-12-01)

- Gilaki 3.0% and Mazandarani 3.0% (were 1.46% / 1.82%, a homeland-model split of CIA 'Persian 61%'), taken out of Persian. No census
  asks language or ethnicity: Gilan and Mazandaran provinces hold 3.2% and 4.1% of the population (census 2016), the 1991
  mother-tongue survey gave Gilaki+Mazandarani 7.2%, Mirshahidi (2016) Gilaki 3.6%, Mazandarani 3.0%. LOW CONFIDENCE.
- Qashqai 0.5% (GAMAAN online survey Sept 2025, home language), taken from 'Other Oghuz Turkic'.
Not done: naming the 0.85% 'Other Iranian ...' leaf (Talysh, Tat, Georgian ...) - only undated, uncited estimates exist.
Placement (Kurds outside Kurdistan, Afghans on the Caspian) is listed in the proposals notes.

### Before and after (audit 5)

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| iac.persian_people | 56.18 | iac.persian_people | 53.48 |
| iac.azerbaijani | 15.60 | iac.azerbaijani | 15.60 |
| iac.kurd | 9.76 | iac.kurd | 9.75 |
| iac.lur | 4.04 | iac.lur | 4.04 |
| iac.baloch | 2.07 | iac.mazandarani | 3.00 |
| mena.arab_irn | 1.95 | iac.gilaki | 3.00 |
