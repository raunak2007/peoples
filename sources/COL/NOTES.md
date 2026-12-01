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
  - `ind.other_andean`: U'wa, Quillacinga, Kizgó, Ambaló, Cañamomo Lomaprieta, Dujos, Guane, Nutabe,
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

- `ind.uwa` (U'wa, 10,649) and `ind.quillacinga` (Quillacinga, 7,333) are staged in `new_groups.yaml`.
  The crosswalk uses `ind.other_andean` until they are merged.
- Other pueblos with more than 1,000 persons and no leaf (R12): Sáliva 4,783, Kizgó 3,974,
  Wanano 3,312, Ambaló 3,278, Guayabero/Jiw 2,960, Cañamomo Lomaprieta 2,225, Amorúa 2,211,
  Muinane 2,113, Makuna 1,962, Macahuan 1,764, Siriano 1,658, Tuyuca 1,467, Piratapuyo 1,106,
  Tatuyo 1,091, Carapana 1,040, Bara 1,004.
- A white/mestizo split of "Ningún" is impossible from this source.

## Checks

See "Build result" below.

## Build result (2026-12-01)

- 530,923 dots. The grid holds 53.09M people against 48.26M in the adjusted 2018 figures (+10%).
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
