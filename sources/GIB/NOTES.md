# Gibraltar (GIB) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Census nationality replaces EPR sizes plus UN stock (Spanish 4.9% against 2.1%; Afro-Caribbean and 'White, Northern Ireland' came from the UK mix). Hindu Sindhi and Jewish Gibraltarians are inside 'Gibraltarian' (no census split; Jews are set by the Jewish overlay).

Confidence: medium.

## Sources

- HM Government of Gibraltar, Census of Gibraltar 2012 (32,194 residents), nationality (as tabulated in Wikipedia 'Demographics of Gibraltar', which cites the census)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| seu.gibraltarian | 75.99 | seu.gibraltarian | 79.03 |
| nwe.english | 9.50 | nwe.english | 10.98 |
| seu.spanish | 4.86 | nwe.european_unspecified | 2.44 |
| mena.sephardi | 2.01 | seu.spanish | 2.10 |
| mena.moroccan_arab | 1.57 | unk.other_unspecified | 1.61 |
| nwe.scottish | 1.00 | nwe.scottish | 1.17 |
| nwe.welsh | 0.62 | mena.moroccan_arab | 0.96 |
| afd.afro_caribbean | 0.43 | nwe.welsh | 0.71 |
| nwe.white_nir | 0.42 | nwe.british_unspecified | 0.34 |
| mena.shilha | 0.37 | mena.shilha | 0.23 |
