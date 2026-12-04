# Colombia (COL)

## Source

- DANE, CNPV 2018 ethnic self-recognition by municipality: `pertenencia-etnica-anexos-junio-2021.xlsx`,
  sheet "Municipios". It has three blocks: the 2005 census, the 2018 census and DANE's adjusted figures
  ("Ajuste FASE I-II-III-IV", June 2021). **The adjusted block is used.** The raw 2018 census counted
  2.95M NMAA against 4.27M in 2005, a 30.8% fall that DANE itself judged implausible. The adjusted
  figures give 4.40M NMAA, 2.13M Indígena and a 48.26M total.
- DANE, visor pueblos indígenas CNPV 2018 (`visor-pueblos-indigenas-06-2021.xlsx`, sheet "3"):
  indigenous persons by pueblo by municipality, about 115 pueblos.
- Boundaries: DANE MGN 2023 municipalities (`MGN2023_MPIO_POLITICO.zip`; the 2018 MGN is offered only as
  `.rar`, and this machine has no rar extractor). There are 1,121 polygons against 1,122 units in the
  table. Mapiripana (ANM, 94663) became part of Barrancominas (94343), so their counts are added together.
  Every other code matches. geoBoundaries ADM2 has no DIVIPOLA codes, so it was not used.

## Method

| Category (adjusted) | Leaf | basis |
|---|---|---|
| Indígena | split by the municipality's 2018 pueblo mix (crosswalk `PUEBLO|<code>`) | self_id |
| Rrom | `eeu.roma` | self_id |
| Raizal | `afd.raizal` | self_id |
| Palenquero | `afd.palenquero` | self_id |
| NMAA | `afd.afro_colombian` | self_id |
| Ningún grupo étnico | `mix.mestizo_col` (brief section 5) | residual |
| Sin información | `unk.unspecified` | self_id |

- The pueblo shares come from the raw 2018 census. They are applied to the adjusted indigenous total of
  the same municipality, which changes the total and not the pueblo mix (rule 8 is respected).
  If a municipality has an adjusted indigenous total but no pueblo rows, its indigenous people go to
  `ind.south_american_indigenous_unspecified`.
- Problems in the visor workbook:
  - Sheet "3" lists every row twice. The second half has the pueblo code overwritten as 1, so it is dropped.
  - Sheet "1" (the pueblo list) has the same fault, and in its second half the names are misaligned
    with the counts.
  - Fourteen municipality names differ from the annex, for example "San José de Cúcuta" for "Cúcuta"
    and "Papunahua" for "Papunaua". They are matched through `ALIASES`.
- Pueblos without a leaf are pooled:
  - `ind.other_andean`: Kizgó, Ambaló, Cañamomo Lomaprieta, Dujos, Guane, Nutabe,
    Calima, Quimbaya, Panches, Guanaca, Chitarero.
  - `ind.other_amazonian`: the Vaupés, Amazonas and Orinoquía peoples (Desano, Wanano, Siriano,
    Makuna, Tuyuca, Piratapuyo, Tatuyo, Carapana, Bara, Barasano, Tanimuka, Yurutí, Andoke, Ocaina,
    Nonuya, Muinane, Nukak, Jiw/Guayabero, Sáliva, Amorúa, Cuiba and others).
- Other mappings:
  - Emberá Chamí, Katío, Dobida and Eperara Siapidara all go to `ind.embera`.
  - Muruí goes to `ind.uitoto`, Coreguaje to `ind.korebaju`, Polindara to `ind.totoro`.
  - Kichwa goes to `ind.kichwa.unspecified`, because Colombian Kichwa are Putumayo Kichwa plus
    Ecuadorian migrants.
  - "Indígenas de Ecuador / Perú / Venezuela / Brasil / Bolivia" go to
    `ind.south_american_indigenous_unspecified`. Panamá and Guatemala go to the Central American
    unspecified leaf, and México to the Mexican one.

## Leaves wanted

- `ind.uwa` (U'wa, 10,649) and `ind.quillacinga` (Quillacinga, 7,333) are merged from `new_groups.yaml`
  and used in the crosswalk.
- Other pueblos with more than 1,000 persons and no leaf (R12): Sáliva 4,783, Kizgó 3,974,
  Wanano 3,312, Ambaló 3,278, Guayabero/Jiw 2,960, Cañamomo Lomaprieta 2,225, Amorúa 2,211,
  Muinane 2,113, Makuna 1,962, Macahuan 1,764, Siriano 1,658, Tuyuca 1,467, Piratapuyo 1,106,
  Tatuyo 1,091, Carapana 1,040, Bara 1,004.
- A white/mestizo split of "Ningún" is impossible from this source.

## Checks

See "Build result" below.

## Build result (2026-12-01)

- 530,917 dots (rebuilt with the merged leaves). The grid holds 53.09M people against 48.26M in the adjusted 2018 figures (+10%).
- 292 of 1,121 municipalities differ from the grid by more than 15%, mostly fast-growing urban and
  border municipalities. still_unlabelled_pop is 135 people.
- National shares after scaling to the 2025 grid, against the adjusted source:

| Group | Map | Source (adjusted) |
|---|---|---|
| mestizo (Ningún) | 86.72% | 86.01% |
| Afro-Colombian (NMAA) | 8.62% | 9.11% |
| Indigenous, all pueblos | 4.19% | 4.42% |
| Raizal | 0.047% | 0.053% |
| Palenquero | 0.023% | 0.023% |
| Sin información | 0.40% | 0.38% |

All differences are under 1 percentage point. They come from rescaling each municipality to the 2025
grid: growth since 2018, including about 2.8M Venezuelan arrivals, was largest in mestizo-majority
cities. That is also why `stale: true` is set.

## Placement inside municipalities (city detail, 4 Dec 2026)

The municipal counts above are unchanged (national totals identical to the 1 Dec build). After resolve and
overlays, `pipeline.build.refine_fine` places each group on the municipality's census **secciones**
(docs/reports/city_detail/impl_e.md):

- **Source.** DANE CNPV 2018 anonymised person microdata (catalogue 643, full count), joined to the
  "marco de georreferenciación" file and aggregated to the anonymised MGN unit (22-digit code) × self-recognition
  (`PA1_GRP_ETNIC`), pueblo (`PA11_COD_ETNIA`) and born abroad (`PA_LUG_NAC = 3`): 431,131 units, 44.16M persons
  (`data/raw/col/fine/cnpv2018_anm/`, not committed). DANE's terms forbid redistributing the microdata: only this
  aggregate (kept out of git) and the derived dots are used; neither the microdata nor the block tables are
  published.
- **Polygons.** MGN 2018 integrado con CNPV: anonymised manzanas (505k; urban sección = first 20 digits of the
  code, 28k secciones) and rural secciones (46k, `MGN_ANM_SECCION_RURAL`, simplified to 30 m). 43.80M of the
  44.16M persons fall in units with a polygon; units DANE anonymised to clase level (0.26M) and a few rural
  codes without a polygon (0.10M) do not inform placement.
- **Chains.** NMAA → `E5`; raizal `E3`; palenquero `E4`; Rrom `E2`; "ningún grupo" (mestizo, and the White
  Colombians the overlay takes from it) `E6`; not stated `E9`; each pueblo its own code `P<code>`, else all
  indigenous `E1`; the Venezuelan groups the second-generation overlay adds (2026 stock: moreno, blanco,
  Afro-Venezuelan, Warao and the Venezuelan European origins) follow the 2018 born-abroad pattern. Small
  (municipality, group) rows are placed in chunks of 25 people (`pipeline.polyfine`).
- **Raw vs adjusted.** Only the within-municipality shares come from the raw census; NMAA were undercounted by
  about 30% in the raw census, so Afro shares on the map are higher than the raw sección shares, as intended.

Checks (map counts after overlays, from `refine_fine`; "before" = each municipality uniform):

| City | Secciones | D Afro-Colombian (source / map / before) | D born abroad vs Venezuelan groups |
|---|---:|---|---|
| Cali | 945 | 0.37 / 0.37 / 0 | 0.21 / 0.21 / 0 |
| Cartagena | 561 | 0.39 / 0.39 / 0 | 0.24 / 0.23 / 0 |
| Barranquilla | 574 | 0.65 / 0.64 / 0 | 0.23 / 0.21 / 0 |
| Bogotá | 2,780 | 0.24 / 0.24 / 0 | 0.27 / 0.26 / 0 |
| Medellín | 1,021 | 0.38 / 0.38 / 0 | 0.25 / 0.24 / 0 |

- Cali (city 19% Afro-Colombian on the map): Aguablanca comunas 13, 14, 15 and 21 are 24%, 39%, 41% and 43%;
  comunas 1-3, 19 and 22 (west and south hills) 4-7%.
- Areas (urban secciones by centroid; map | raw 2018 NARP): Cali's Aguablanca (east of 76.50°W, 3.38-3.45°N,
  525k people) 35.7% | 28.2% against 10.6% | 7.8% in the south (Ciudad Jardín, Pance) and 5.9% | 4.2% in the
  western hills; Cartagena's south-east (east of 75.50°W, south of 10.42°N, 600k) 22.3% | 18.5% against 13.4% | 10.7%
  in the north (Crespo, Zona Norte) and 7.9% | 6.7% in Bocagrande and Castillogrande. Before, every sección had the
  city share (Cali 19.2%, Cartagena urban 20.5%).
- Cartagena (24% with the corregimientos): by `UA1_LOCALIDAD` unit, 14 and 15 are 27-29% and 6, 8 and 12 are 23-24%, against 10% in
  1 and 2 (centre and north); the rural corregimientos and islands (codes 16, 21, 23, 99) 49-64%. The unit
  numbers are DANE's `UA1_LOCALIDAD` codes; matching them to Cartagena's unidades comuneras by name was not done.
