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
