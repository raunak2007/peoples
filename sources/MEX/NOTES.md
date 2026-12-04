# Mexico (MEX)

## Source

- **Censo de Población y Vivienda 2020, cuestionario ampliado microdata** (`Censo2020_CA_eum_csv.zip`,
  486 MB):
  - Person file with 15.0M records and expansion factor `FACTOR`; representative by municipality.
  - Variables used: `PERTE_INDIGENA` (self-ascription as indigenous, persons 3+), `AFRODES`
    (Afro-Mexican, all ages), `HLENGUA` and `QDIALECT_INALI` (indigenous language spoken, INALI
    agrupación codes listed in "Clasificaciones del Censo 2020", `clasif_702825198701.pdf`).
  - The zip uses Deflate64, which Python cannot read, so `microdata.py` streams it through `unzip -p`
    and caches a municipal aggregate (`ca2020_personas_mun_agg.parquet`).
- **ITER 2020** (full count): `POBTOT` per municipality, used to scale the sample shares to the census total.
- **Marco Geoestadístico 2020** (`mg_2020_integrado.zip`, `00mun.shp`): 2,469 municipalities. All codes
  match ITER and the microdata.
- Self-ascription by municipality is not in any published tabulado (only states), so the microdata are
  the only municipal source for it.
- The Encuesta Intercensal 2025 (results 2026-09-22) is newer. Its microdata were not located from
  here. It would be a drop-in replacement for the sample aggregate.

## Method and double counting

The categories below use persons aged 3+, weighted.

1. **Indigenous total = self-ascription** (`PERTE_INDIGENA = 1`; MILESTONE_0 R15). The weighted national
   total is 23.23M, matching INEGI's published 23,232,391.
2. **Self-ascribed speakers** are named by their language (`LANG|<INALI code>`, basis `language`).
3. **Self-ascribed non-speakers** (16.1M) are handled in one of two ways:
   - Where self-ascribed speakers of a named language are at least 10% of the municipality's
     self-ascribed population, non-speakers are split by those speakers' language mix
     (`SPLIT|<code>`, basis `modelled`, confidence low).
   - Otherwise they go to `ind.mexican_indigenous_unspecified`. The threshold stops cities and the
     north, where speakers are mostly migrants, from turning local self-ascribed people into Mixtecs
     or Nahuas.
4. **Afro-Mexican:** `AFRODES = 1`.
5. **Double counting.** 1.06M persons say they are both indigenous and Afro-Mexican. Each counts
   **1/2** to the indigenous side (by the rules above) and 1/2 to `afd.afro_mexican`, following the
   brief's multiple-identity rule (section 5). Nobody is counted twice.
6. **Speakers who do not self-ascribe** (0.37M) stay in the residual (R15). People with self-ascription
   not specified who speak a named language are named by that language. Other "not specified" people
   go to `unk.unspecified`.
7. **Everyone else** goes to `mix.mestizo_mex` (basis `residual`).
8. **Children 0-2** were not asked about self-ascription. Those reported Afro-Mexican go to that leaf.
   The rest take the municipality's composition of non-Afro persons aged 3+.

Language mapping notes:
- The Yuman languages (Paipai, Cucapá, Kumiai, Kiliwa) go to `ind.yuman`.
- Sayulteco, Oluteco, Texistepequeño, Popoluca de la Sierra and "Popoluca insuficientemente
  especificado" go to `ind.popoluca`.
- Seri, Tlahuica, Ixcateco, Chocholteco, Qato'k and Ayapaneco go to `ind.other_mesoamerican`.
- "Chontal" and "Tepehuano insuficientemente especificado" go to the Mexican unspecified leaf rather
  than one of the two possible groups (rule 8).
- "Otras lenguas indígenas de América" goes to `ind.other`.

## Leaves wanted

None are blocking. Seri (Comcaac) and Tlahuica would merit leaves (R12: more than 1,000 in Mexico).

## Checks

See "Build result" below.

## Build result (2026-12-01)

- 1,314,102 dots. The grid holds 131.4M people against 126.0M in the 2020 census.
- 2 of 2,469 municipalities differ from the grid by more than 15%. still_unlabelled_pop is 73 people.
- National shares on the map, against INEGI 2020:
  - Indigenous total: 19.08%. INEGI gives 19.4% of persons aged 3+. Two things lower the map figure:
    the 1/2 rule for the 1.06M indigenous Afro-Mexicans, and the under-3 composition.
  - Afro-Mexican: 1.55%. INEGI gives 2.0% (2.58M, basic questionnaire), or 2.48M weighted in the
    sample. The 0.45 percentage-point gap is the 1/2 rule.
  - Mexican mestizo: 79.0%. Not stated: 0.37%.
  - Largest peoples: Nahua 3.25%, Maya 1.65%, Mixtec 0.97%, Zapotec 0.93%, Otomí 0.91%,
    Tseltal 0.70%, Tsotsil 0.63%.
  - "Indigenous, no group specified (Mexico)": 5.34%. These are self-ascribed non-speakers in
    municipalities where speakers are under 10% of the self-ascribed population.
- All differences from the published shares are under 1 percentage point.

## Placement inside municipalities (city detail, 4 Dec 2026)

Counts unchanged (national totals identical to the 3 Dec build). After resolve and overlays,
`pipeline.build.refine_fine` places each municipio's groups on its **AGEBs** (docs/reports/city_detail/impl_e.md
section 4):

- Urban AGEBs (63,982): INEGI CPV 2020 "Resultados sobre AGEB y manzana urbana" (full count): P3YM_HLI,
  PHOG_IND, POB_AFRO, POBTOT (`data/raw/mex/fine/resageburb2020_ethnic.parquet`, not committed). Rural AGEBs
  (17,469): the ITER values of their rural localities (00lpr points carry the AGEB). Polygons: `mg_2020_integrado.zip`
  layer 00a.
- '*' values take the municipio's remainder (ITER municipal value minus the shown values), shared by population.
- Speakers named by language follow P3YM_HLI; self-ascribed non-speakers named by the local language mix follow
  PHOG_IND; Afro-Mexicans POB_AFRO; mestizo and White Mexicans POBTOT − PHOG_IND − POB_AFRO; "Indigenous, no group
  specified" and "not specified" POBTOT (no AGEB table has self-ascription).
- Checks: D across urban AGEBs, named indigenous groups (map) against speakers (source): Mexico City 0.30 / 0.28,
  Guadalajara 0.42 / 0.43, Mérida 0.28 / 0.24, Puebla 0.40 / 0.48 (before: 0 inside each municipio). AGEB shares
  correlate 0.79 with the source in Mexico City and 0.76 in Guadalajara metro (before 0.16 and 0.19).
- Known gap: live-in domestic workers (Lomas de Chapultepec, Puerta de Hierro) are speakers but not in indigenous
  households; where most named-indigenous people are non-speakers who follow PHOG_IND, these areas look less
  indigenous on the map than the speaker table says.
