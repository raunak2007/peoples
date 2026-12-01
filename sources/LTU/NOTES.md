# Lithuania (LTU) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

The register's ethnicity series replaces EPR sizes plus UN stock (Russian 7.8% on the map). Census 2021 for comparison: Lithuanian 84.6, Polish 6.5, Russian 5.0, Belarusian 1.0, Ukrainian 0.5, other/not stated 2.3; the 2025 register includes Ukrainian refugees and recent Belarusian arrivals. Two auditors quoted the same register figures (2025 and 2026); osp.stat.gov.lt blocks automated access, so they were not re-opened. Small groups (Latvians, Tatars, Roma, Germans …) are inside 'other' (2.18%) and spread to the area's mix; Jews are set by the Jewish overlay.

Confidence: high.

## Sources

- State Data Agency (Statistics Lithuania), resident population by ethnicity, 1 January 2025, as reproduced by the Department of National Minorities
- Statistics Lithuania, Population and Housing Census 2021 (range)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| eeu.lithuanian | 81.58 | eeu.lithuanian | 82.26 |
| eeu.russian | 7.77 | eeu.polish | 6.24 |
| eeu.polish | 6.53 | eeu.russian | 4.99 |
| eeu.ukrainian | 1.31 | eeu.ukrainian | 2.21 |
| eeu.belarusian | 1.14 | unk.no_response | 2.18 |
| nwe.english | 0.17 | eeu.belarusian | 2.12 |
| eeu.latvian | 0.14 |  |  |
| tms.kazakh | 0.13 |  |  |
| nwe.norwegian | 0.09 |  |  |
| tms.tatar.unspecified | 0.07 |  |  |
