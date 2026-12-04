# Ecuador (ECU) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2022 (INEC). White -> `edn.blanco_ecu` (census category; overlay adds nothing). Afro 4.8% split Afro/mulato by the 2010 census ratio. Indigenous 7.7% split over Kichwa pueblos and Amazonian nationalities by the previous model (the census nationality/pueblo table was not used). Census counts resident Venezuelans and Colombians inside these categories, so no migrants are added.

Confidence: high.

## Sources

- INEC Ecuador, Censo de Poblacion y Vivienda 2022, autoidentificacion: mestizo 77.5, montubio 7.7, indigena 7.7, afroecuatoriano (incl. negro, mulato) 4.8, blanco 2.2, otro 0.1 (https://www.censoecuador.gob.ec/wp-content/uploads/2023/09/Presentacio%CC%81n_ResultadosClave_Censo_2022.pdf

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_ecu | 66.83 | mix.mestizo_ecu | 77.50 |
| mix.montubio | 6.99 | mix.montubio | 7.70 |
| afd.afro_ecuadorian | 4.80 | afd.afro_ecuadorian | 3.53 |
| ind.kichwa.unspecified | 4.49 | ind.kichwa.unspecified | 2.57 |
| seu.spanish | 3.94 | edn.blanco_ecu | 2.20 |
| ind.kichwa.kayambi | 1.61 | mix.mulato_ecu | 1.27 |

## Audit 5 (americas, 1 Dec 2026)

Adds the foreign-born (2.5% in the 2022 census: Venezuelans and Colombians, origins from UN DESA 2024); census shares scaled to the native-born. Kichwa pueblo split unchanged (needs the 2022 pueblo table; deferred).

Confidence: medium.

### Sources

- INEC, Censo Ecuador 2022, poblacion nacida en el extranjero (via Primicias / UNHCR summaries)
- UN DESA International Migrant Stock 2024 (composition)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_ecu | 77.53 | mix.mestizo_ecu | 75.56 |
| mix.montubio | 7.72 | mix.montubio | 7.51 |
| afd.afro_ecuadorian | 3.54 | afd.afro_ecuadorian | 3.44 |
| ind.kichwa.unspecified | 2.59 | unk.foreign_unspecified | 2.51 |
| seu.spanish | 2.20 | ind.kichwa.unspecified | 2.51 |
| mix.mulato_ecu | 1.27 | edn.blanco_ecu | 2.14 |
| ind.kichwa.puruha | 0.93 | mix.mulato_ecu | 1.23 |
| ind.kichwa.kayambi | 0.93 | ind.kichwa.kayambi | 0.90 |

## City detail (impl F, 4 Dec 2026): census adapter by sector

Ecuador now has an adapter (`adapter.py`); the Tier 4 model is no longer used. See
`docs/reports/city_detail/impl_f.md`.

- Units: INEC's 2022 anonymised census sectors (52,946, with 2022 population), parroquia as rescale group.
- Composition: census 2010 person records aggregated by sector (P16 self-identification; P17
  nationality/pueblo, codes from the INEC 2010 dictionary, IHSN catalog 4403). 2022 sectors without a
  2010 namesake take their zona's unmatched 2010 sectors, else the zona, the parroquia's unmatched 2010
  sectors, the parroquia, the canton (50+ people).
- Totals: raked by parroquia to `national_targets.csv` (2022 census) with grid population as row total;
  indigenous leaves now come from the 2010 pueblo table instead of the model's proportional split
  (e.g. Kayambi -69%, Shuar +49%, Kichwa of the Amazon x3).
- Code 14 (Kichwa) covers both Kichwa nationalities in the public file: Amazon provinces ->
  `ind.kichwa.amazonian`, elsewhere `ind.kichwa.unspecified`. Épera -> `ind.embera`; Shiwiar, Zápara,
  Andoa -> `ind.other_amazonian`; Manta and Huancavilca pueblos -> `ind.other_andean`; other -> `ind.other`.
- Immigrants: Venezuelans by the second-generation overlay (UN DESA 2024); other origins (Colombia etc.)
  placed like the 2010 foreign-born.
