# Bhutan (BTN) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Replaces the EPR + homeland model, which put 18% of Bhutan in Arunachal Pradesh peoples (Nyishi, Adi, Galo, Tagin, Mishmi, Apatani; audit 4 item 13). No census counts ethnicity; shares are estimates within the CIA frame. Kheng and Bumthap (Central Bhutanese) have no leaf and are put with Ngalop.

Confidence: low-medium. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- No ethnic census (PHCB 2017 has none). CIA World Factbook (2021-2023 archives)
- UN DESA International Migrant Stock 2024

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| tbu.sharchop | 37.41 | tbu.ngalop | 36.00 |
| sas.nepali | 18.76 | sas.nepali | 29.20 |
| tbu.ngalop | 18.70 | tbu.sharchop | 27.00 |
| tbu.nyishi | 6.68 | unk.foreign_unspecified | 6.50 |
| tbu.adi | 5.38 | tbu.other_tibetic | 1.00 |
| tbu.galo | 2.23 | tbu.lepcha | 0.30 |
| sas.hindi | 1.70 |  |  |
| tbu.tagin | 1.48 |  |  |
