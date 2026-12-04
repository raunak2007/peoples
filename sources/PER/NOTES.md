# Peru (PER) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2017, ethnic self-identification of people 12+, applied to all ages. White -> `edn.blanco_per`. 'Native Amazonian' + 'other Indigenous' -> `ind.other_amazonian` (Matsés, Murui, Bora fall to 0 from 2.1/1.2/0.7%). Other and don't know (4.4%) -> `unk.no_response`. Post-census immigrants (Venezuelans, ~5%) as `unk.foreign_unspecified`, with the census shares scaled to 95%.

Confidence: high.

## Sources

- INEI, Censos Nacionales 2017, autoidentificacion etnica (population 12+, 23,196,391
- Post-census immigrants: UN DESA International Migrant Stock 2024, 1.60M Venezuela-born (1.74M Latin America-born) in Peru, ~5% of residents, nearly all arrived after the 2017 census

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_per | 56.95 | mix.mestizo_per | 57.19 |
| ind.quechua | 21.07 | ind.quechua | 21.20 |
| seu.spanish | 7.84 | edn.blanco_per | 5.60 |
| afd.afro_peruvian | 3.41 | unk.foreign_unspecified | 5.00 |
| ind.aymara | 2.36 | unk.no_response | 4.20 |
| ind.matses | 2.13 | afd.afro_peruvian | 3.39 |

## Audit 5 (americas, 1 Dec 2026)

The 2025 census (all ages: mestizo 61.8, Quechua 17.2, white 9.0, Afro-Peruvian 6.0, Aymara 2.0, other Indigenous 1.6, other 2.1, unknown 0.4) replaces the 2017 census of people 12+. Quechua falls from 22.3% to 17.2% and Afro-Peruvian rises from 3.6% to 6.0%. Immigrants kept at 5% as before.

Confidence: high.

### Sources

- Ministerio de Cultura / INEI, Censos Nacionales 2025 (XIII de Poblacion), Identificacion etnica en el Peru, p. 2 (https://infocultura.cultura.pe/sites/default/files/item/item1_1/file/2026-11/Identificacion%20etnica%20en%20el%20Per%C3%BA.pdf)

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_per | 59.16 | mix.mestizo_per | 58.71 |
| ind.quechua | 22.72 | ind.quechua | 16.30 |
| seu.spanish | 7.76 | edn.blanco_per | 8.50 |
| afd.afro_peruvian | 3.58 | afd.afro_peruvian | 5.74 |
| ind.aymara | 2.45 | unk.foreign_unspecified | 5.00 |
| mix.moreno_ven | 1.85 | unk.no_response | 2.19 |
| ind.other_amazonian | 0.62 | ind.aymara | 1.90 |
| afd.afro_venezuelan | 0.56 | ind.other_amazonian | 0.78 |

## City detail (impl F, 4 Dec 2026): census adapter by district

Peru now has an adapter (`adapter.py`); the Tier 4 model is no longer used. See
`docs/reports/city_detail/impl_f.md`.

- Counts: INEI Censos Nacionales 2017, P25 ethnic self-identification (12+) by district (1,874), applied
  to all ages. Amazonian natives and "other indigenous peoples" are split by the district's Amazonian
  mother tongues (P11): Asháninka, Awajún, Shipibo-Konibo, Shawi, Matsigenka, Kichwa, Achuar, Kukama,
  Tikuna, Wampis, Yine, Yanesha ...; districts without Amazonian speakers: Amazonian natives ->
  `ind.other_amazonian`, other peoples -> `ind.other_andean`. Other / don't know -> `unk.no_response`.
- Totals: the district table is raked (IPF) to `national_targets.csv` (2025 census) with each district's
  grid population as row total, and to the 2025 census's departmental shares (indigenous: Puno 16.2%,
  Lima 13.7%, Cusco 13.6%, Ayacucho 8.6%, Arequipa 6.3%; Afro-Peruvian: Piura 21.6%, La Libertad 15.3%,
  Lima 13.3%, Cajamarca 12.1%, Lambayeque 10.4%; same PDF). The rake anticipates the Venezuelans the
  second-generation overlay adds (`pipeline.rake.rake_to_final`).
- Immigrants: Venezuelans (1.60 M) by the overlay (urban cells); other origins (UN DESA 2024, 208k)
  placed like 2017 speakers of a foreign mother tongue.
- Overlays: the four PER rows of `relocate_cities.csv` (Quechua and Aimara in Lima and Arequipa, 2017
  department estimates) were removed: the district census supersedes them. The Afro-Peruvian rows of
  `relocate_rest2.csv` (2025 departmental shares) stay; they now move only ~300 people because the rake
  already meets them.
- Boundaries: OCHA COD-AB ADM3 (IGN 2020), names matched to the census (Mazamari and Pangoa share one
  polygon; Hualla = Huaya; San Pedro de Laraos = Laraos).
