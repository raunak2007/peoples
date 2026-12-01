# São Tomé and Príncipe (STP) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Replaces the homeland map's 99% 'Fang' (GREG 'Fang' with no STP crosswalk row, resolved by the `_any_country` fallback; audit 4 item 11). No census asks ethnicity. Creole language use (2012 census) is the proxy. Angolares, Tongas and Principenses have no leaf and are put under `mix.forro` (missing leaves listed in the summary).

## Audit 5 (1 Dec 2026)

- **Angolares** get the proposed leaf `mix.angolar` at 5.0% (2012 census: 6.6% speak Angolar; Almeida et al. 2021:
  about 10,000 Angolares, ~4.5%), taken out of Forro (86.5 -> 81.5%).

Confidence: low (split), high (that the map was wrong). Rows marked 'estimate' in `source` are not from a published table.

## Sources

- INE São Tomé e Príncipe, Recenseamento 2012, languages spoken (Forro 36.2%, Cabo-verdiano 8.5%, Angolar 6.6%, Lunguyê 1%), via CIA World Factbook 2023 archive
- UN DESA International Migrant Stock 2024

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| bnt.fang | 99.27 | mix.forro | 86.50 |
| mix.cape_verdean | 0.46 | mix.cape_verdean | 12.00 |
| bnt.ovimbundu | 0.05 | unk.foreign_unspecified | 0.80 |
| seu.portuguese | 0.04 | seu.portuguese | 0.50 |
| bnt.mbundu | 0.03 | eas.han.unspecified | 0.20 |
| bnt.kongo | 0.02 |  |  |
| bnt.ngangela | 0.01 |  |  |
| bnt.makhuwa | 0.01 |  |  |
