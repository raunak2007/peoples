# Somalia (SOM) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

No census. CIA 2021 archive: Somali 85%, Bantu and other non-Somali 15% incl. 30,000 Arabs. Arabs -> `mena.yemeni` (0.25%), Bajuni 0.5% (author allocation), the rest -> `bnt.somali_bantu` (includes Benadiri, which has no leaf). The current Factbook dropped the shares.

Confidence: medium.

## Sources

- CIA World Factbook 2021 archive, Somalia: 'Somali 85%, Bantu and other non-Somali 15% (including 30,000 Arabs)' (https://www.cia.gov/the-world-factbook/about/archives/2021/countries/somalia)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| horn.somali | 99.77 | horn.somali | 85.00 |
| mena.yemeni | 0.09 | bnt.somali_bantu | 14.25 |
| horn.oromo_people | 0.06 | bnt.bajuni | 0.50 |
| horn.amhara | 0.04 | mena.yemeni | 0.25 |
| horn.tigrayan | 0.01 |  | 0.00 |
| horn.sidama | 0.01 |  | 0.00 |
