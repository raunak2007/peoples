# Chile (CHL)

Census adapter since 4 Dec 2026 (`adapter.py`; docs/reports/city_detail/impl_e.md). Before that Chile was a
Tier 4 country: `national_targets.csv` (kept for reference, no longer read) set national shares and the homeland
model placed them.

## Source

INE Chile, Censo de Población y Vivienda 2024 (census day April 2024; 18,480,432 persons). Licence CC BY-SA 4.0
(INE terms, section III): **share-alike**, see `source.yaml`.

- Redatam (base `CENSO_2024`), tables by comuna (346), fetched by `fetch.py` into `data/raw/chl/fine/`:
  - P28 pueblo × P25 born in Chile (Sí / No);
  - P25 lugar de nacimiento específico (6 named countries + 7 regional remainders; the rest are Chilean comunas);
  - P29 Afro-descendant × P28 indigenous, universe born in Chile;
  - national P25 específico × P28 pueblo (which birth countries foreign-born indigenous people come from).
- Base manzana-entidad + Cartografía censal 2024: 216,341 urban manzanas and 28,415 rural entidades with
  n_per, n_inmigrantes (born abroad), n_pueblos_orig, n_afrodescendencia; 345 comuna polygons.

## Method

Counts by comuna:

| Category | Leaf | Count |
|---|---|---:|
| Pueblo (all birthplaces; indigenous identity first) | ind.mapuche, ind.aymara, ind.diaguita, ind.quechua, ind.atacameno, ind.kolla, ind.other_andean (Chango), aun.rapa_nui, ind.kawesqar, ind.yagan, ind.selknam, ind.unspecified (Otro, Ignorado) | 2,105,863 |
| Born abroad, not indigenous, by birth country | origin mix of the birth country (`crosswalk.csv`, `pipeline.origin`); regional remainders by UN DESA 2024 stock in Chile | 1,526,514 |
| Born in Chile, Afro-descendant, not indigenous | afd.afro_chilean | 61,685 |
| Everyone else born in Chile (or birthplace not stated) | mix.mestizo_chl, from which the white overlay takes seu.white_chl (D-041) and convert_zlatam_ancestry.csv the European origins (D-047) | 14,786,528 |

- Suppressed birth countries in small comunas (7,608) take the comuna's named mix; suppressed pueblos (21,470)
  the comuna's pueblo mix.
- Foreign-born indigenous people (83,102) are taken out of their birth country's immigrants with national rates
  (Bolivia-born: 22.9k Aymara, 19.1k Quechua; Peru-born: 10.2k Aymara, 6.2k Quechua; Argentina-born: 4.0k Mapuche).
- `python3 sources/CHL/adapter.py crosswalk` regenerates `crosswalk.csv` from the origin countries' builds.

Placement inside comunas (`pipeline.build.refine_fine`, after resolve and overlays): each group follows its block
variable (pueblos: n_pueblos_orig; immigrants: n_inmigrantes; Afro-Chileans: n_afrodescendencia; mestizo and
white Chileans: n_per minus the three). Blocks too small to hold a WorldPop cell are folded into the nearest block
that has one (`pipeline.polyfine`). Block values 1-4 are published as '*'; each comuna's remainder (Redatam total
minus the shown values) is shared over its '*' blocks.

## Before (Tier 4 targets) and after (census adapter), people after all overlays

| Group | Before | After | Change | Why |
|---|---:|---:|---:|---|
| seu.white_chl | 6,749,552 | 6,747,175 | 0.0% | LAPOP white share kept (overlay instead of a target) |
| mix.mestizo_chl | 6,604,956 | 6,813,766 | +3.2% | residual; fewer immigrants than the UN DESA model |
| ind.mapuche | 1,724,514 | 1,771,921 | +2.7% | census comuna counts incl. suppressed cells and foreign-born Mapuche, rescaled to the 2025 grid by comuna (Araucanía and Biobío grow more in the grid than the national average) |
| ind.aymara | 189,039 | 184,826 | -2.2% | |
| ind.diaguita | 162,460 | 161,365 | -0.7% | |
| ind.quechua | 39,126 | 48,501 | +24% | 2024 count (44k) replaces the 2017 split of "other peoples" |
| aun.rapa_nui | 10,860 | 6,726 | -38% | 2024 count (4.4k) replaces the 2017 split |
| afd.afro_chilean | 14,597 | 65,977 | +352% | all Chile-born Afro-descendants (P29) instead of the "Pueblo Tribal Afrodescendiente Chileno" figure (13,791) |
| afd.haitian | 191,359 | 84,994 | -56% | 80,734 born in Haiti (census 2024) against 172,050 (UN DESA 2024); many left for the US and Mexico after 2021 |
| mix.mestizo_bol | 158,365 | 110,320 | -30% | 165k born in Bolivia, of whom 46k are Aymara or Quechua (now under their pueblo) |
| mix.mestizo_per | 241,583 | 188,512 | -22% | 233k born in Peru (UN DESA 262k), 19k of them indigenous |
| mix.moreno_ven / edn.blanco_ven | 355,806 / 299,353 | 369,745 / 311,052 | +3.9% | 668,560 born in Venezuela; UNHCR 2026 (669k) adds almost nothing |
| mix.mestizo_arg / edn.argentine | 57,410 / 26,070 | 34,010 / 6,603 | -41% / -75% | 69k born in Argentina (UN DESA 77k), 4k Mapuche; Argentina's mix now has the D-047 European origins |
| nwe.german_people | 364,089 | 389,012 | +6.8% | convert overlay: the Chilean residual is now larger in Los Lagos and Araucanía |
| eeu.croat | 150,943 | 141,240 | -6.4% | same overlay, smaller residual share in Magallanes and Antofagasta |
| eas.han.unspecified | 13,930 | 1,540 | -89% | China's current build splits Han |
| total | 19,815,083 | 19,815,113 | | grid (2025) |

## Inside cities

See docs/reports/city_detail/impl_e.md section 5. Gran Santiago, D across 1,647 urban zonas (source | map | each comuna uniform, the
placement without blocks): Latin American immigrants 0.39 | 0.40 | 0.34; Mapuche against all indigenous
0.22 | 0.29 | 0.18. Comuna shares match the census by construction (Santiago 38% immigrant, Independencia 43%,
Estación Central 37%; La Pintana 13% Mapuche, Lo Prado 10%, Vitacura 0.8%).

## Earlier notes (Tier 4, 1 Dec 2026)

Census 2024 replaced EPR 2021 sizes; white (LAPOP 47.5%) was listed as `seu.white_chl` so the white overlay
would not take from immigrant mixed leaves. Quechua and Aymara counts include immigrants, so Bolivian and
Peruvian migrants got a mix without Indigenous groups (diaspora_overrides.csv); the adapter keeps that rule.
