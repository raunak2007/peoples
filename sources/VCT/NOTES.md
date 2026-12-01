# Saint Vincent and the Grenadines (VCT) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the homeland-map / EPR composition used by the Tier 4 model. Shares are of the total population and sum to 1, so groups not listed get no one. `unk.foreign_unspecified`, where present, is filled by the build from UN DESA 2024 migrant stock (each origin's mix, with taxonomy/diaspora_overrides.csv); `unk.no_response` is spread over the area's mix.

## Audit 5 (americas, 1 Dec 2026)

Census 2023: African 79.3% (86,222), mixed 12.9%, Indigenous 5.1% (5,587), Indian 1.1%, white/Portuguese 1,075 (1.0%), other 0.6%. Indigenous ("Carib", Kalinago and Garifuna heritage, Sandy Bay and Greiggs) -> `ind.kalinago`. 2012 census for comparison: African 71.2, mixed 23.0, Indigenous 3.0. Black split into immigrants (UN DESA 2024) and Vincentian.

Confidence: medium.

### Sources

- Statistical Office of Saint Vincent and the Grenadines, 2023 Population and Housing Census, figure 2.2 (counts as tabulated by citypopulation.de: African descent 86,222, Indigenous 5,587, White/Portuguese 1,075)
- Statistical Office SVG, 2012 census (CIA World Factbook)
- UN DESA International Migrant Stock 2024

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| afd.vincentian | 95.55 | afd.vincentian | 77.62 |
| nwe.english | 0.65 | mix.mixed_caribbean | 12.90 |
| sas.indo_caribbean | 0.47 | ind.kalinago | 5.10 |
| afd.grenadian | 0.45 | sas.indo_caribbean | 1.10 |
| afd.afro_trinidadian | 0.34 | edn.white_west_indian | 0.99 |
| afd.barbadian | 0.32 | unk.no_response | 0.61 |
| afd.curacaoan | 0.31 | afd.grenadian | 0.39 |
| mix.mixed_tto | 0.30 | afd.afro_trinidadian | 0.35 |
