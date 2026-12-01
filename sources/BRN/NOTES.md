# Brunei (BRN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Replaces the EPR + homeland model (Malay 43%, Kayan 14%; audit 4 item 16). The 2021 census gives only Malay/Chinese/other; the split of 'Malay' into the seven puak jati and of 'other' into Iban and foreign residents is estimated. Tutong, Belait and Bisaya have no own leaves and go to `aun.other_borneo`.

Confidence: high (Malay/Chinese/other), low (sub-groups). Rows marked 'estimate' in `source` are not from a published table.

## Sources

- Department of Economic Planning and Statistics (DEPS) Brunei, Population and Housing Census 2021 (440,715)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| aun.malay | 42.99 | aun.malay | 52.10 |
| aun.kayan | 14.15 | unk.foreign_unspecified | 19.70 |
| eas.han.unspecified | 11.30 | eas.han.unspecified | 9.60 |
| aun.kedayan | 5.21 | aun.kedayan | 7.00 |
| aun.other_borneo | 4.03 | aun.other_borneo | 5.10 |
| aun.kadazan_dusun | 3.73 | aun.kadazan_dusun | 3.00 |
| aun.iban | 3.25 | aun.iban | 3.00 |
| aun.murut | 1.40 | aun.murut | 0.50 |
