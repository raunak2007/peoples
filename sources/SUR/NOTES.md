# Suriname (SUR) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 4, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. The `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with `taxonomy/diaspora_overrides.csv`).

Census 2012 replaces EPR shares (Creole 27.7%, Mixed 2.3%; audit 4 item 17).

Confidence: high. Rows marked 'estimate' in `source` are not from a published table.

## Sources

- ABS Suriname, 8th Census 2012 (541,638), ethnic group, as tabulated in Wikipedia 'Demographics of Suriname'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| afd.surinamese_creole | 27.66 | sas.indo_caribbean | 27.61 |
| sas.indo_caribbean | 26.97 | afd.maroon_unspecified | 21.86 |
| afd.maroon_unspecified | 20.67 | afd.surinamese_creole | 15.80 |
| aun.javanese | 13.05 | aun.javanese | 13.76 |
| ind.inheemsen_sur | 3.62 | mix.mixed_sur | 13.45 |
| mix.mixed_sur | 2.34 | ind.inheemsen_sur | 3.78 |
| eas.han.unspecified | 2.29 | eas.han.unspecified | 1.47 |
| afd.afro_guyanese | 0.64 | unk.foreign_unspecified | 1.33 |

## Audit 5 (americas, 1 Dec 2026)

The census Maroon total (21.86%) is split into Saamaka, Ndyuka and Matawai by Richard Price's 2018 counts for Suriname (Paamaka and Aluku in Suriname not given there; they stay inside these shares).

Confidence: medium.

### Sources

- Richard Price, "Maroons in Guyane: Getting the Numbers Right", New West Indian Guide 92 (2018), table 1

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| sas.indo_caribbean | 27.98 | sas.indo_caribbean | 27.61 |
| afd.maroon_unspecified | 21.96 | afd.surinamese_creole | 15.80 |
| afd.surinamese_creole | 15.91 | aun.javanese | 13.76 |
| aun.javanese | 13.85 | mix.mixed_sur | 13.45 |
| mix.mixed_sur | 13.61 | afd.saamaka | 11.25 |
| ind.inheemsen_sur | 3.80 | afd.ndyuka | 9.32 |
| eas.han.unspecified | 1.72 | ind.inheemsen_sur | 3.78 |
| nwe.dutch_people | 0.43 | eas.han.unspecified | 1.47 |
