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
