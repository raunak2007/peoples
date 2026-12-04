# Costa Rica (CRI) — notes

## Census adapter by distrito (4 Dec 2026, `docs/reports/city_detail/impl_uploads2.md`)

Costa Rica now has an adapter (`adapter.py`, tier 2a); the Tier 4 model below is no longer used
(`national_targets.csv` is kept: the adapter reads its white/mestizo ratio).

- **Units:** the 472 distritos of the 2011 census. Polygons: geoBoundaries gbOpen CRI ADM3 (INEC 2022,
  492 distritos, CC BY 4.0; no codes in the file), matched by cantón and name; the 20 distritos created
  since 2011 join the 2011 distrito they share the longest border with (`prep_boundaries.py`,
  `distritos_2022_to_2011.csv`). Each distrito is rescaled to its 2025 grid population.
- **Ethnicity:** INEC Censo 2011 indicadores étnico-raciales by distrito (uploaded,
  `data/raw/cri/fine/ethnic_indicators_by_distrito_2011.xlsx`): % indígena, afrodescendiente, mulata,
  china, blanca o mestiza; remainder (otro, ninguna, no declarado) -> `unk.no_response`.
  Afro -> `afd.afro_costa_rican`; mulato -> `mix.mulato_cri`; chino -> `eas.han.unspecified`.
- **Blanco o mestizo** is one census category: split white 47.3% (`seu.white_cri`) / mestizo 52.7%
  (`mix.mestizo_cri`) in every distrito, the ratio of the national targets (LAPOP 2026 white 38% less
  ~2 points of white immigrants). The white overlay then has nothing to add (European total 39.2% of
  dots >= 38%), so it no longer takes from mulato or Nicaraguan leaves.
- **Indigenous peoples:** INEC "Territorios indígenas" (Censo 2011, 2013; CEPAL mirror
  CR_TerritorioIndigena_2011.pdf) Cuadro 1 (communities of each of the 24 territories by distrito)
  and Cuadro 2 (indigenous people with a stated people by territory, 35,630) ->
  `indigenous_territories_2011.csv`. Territory people go to the territory's distritos (split by
  number of communities), capped at the distrito's indigenous count. Outside the territories
  (68,513 people) the national totals of each people (Bribri 18,198, Cabécar 16,985, Chorotega 11,442,
  Ngäbe 9,543, Brunca 5,555, Huetar 3,461, Teribe 2,665, Maleku 1,780) less their territory counts,
  plus 34,514 indigenous of other countries or no stated people (`ind.other_isthmo_caribbean`), are fitted
  (IPF) to each distrito's remaining indigenous people, seeded by proximity to the people's territories
  (same cantón 1, same province 0.25, elsewhere 0.02; Chorotega all of Guanacaste). Judgement:
  the seeds and the community-count split inside a territory.
- **Foreign-born (385,899):** Redatam country of birth (P05C) by distrito (uploaded,
  `country_of_birth_by_distrito_2011.xlsx`; 157 countries -> `country_iso3.csv`), each with its origin
  mix (`pipeline.origin.origin_mix` with diaspora overrides; all origins had a build). Nicaragua
  287,766, Colombia 16,514, USA 15,898, Panama 11,250, El Salvador 9,424. They are taken out of
  "blanco o mestizo", mulato and other in proportion (China/Taiwan/Hong Kong/Macao-born out of
  "chino" first), since the ethnic table includes them.
- **Since 2011:** `taxonomy/overlays/growth_since_census_cri.csv` (growth overlay): per origin, UN DESA
  2024 stock minus the census count scaled to the map total (x 1.1953): Nicaragua +79,440, Colombia
  +11,070, El Salvador +8,866, Cuba +3,722, Panama +3,099, Peru, Italy, Honduras, Germany (~1k each);
  110,008 added. Venezuelans (3,886 in 2011) are raised to the UN DESA 2024 stock (34,048) by the
  second-generation overlay (post-census origin), as for every adapter country; UNHCR mid-2026 rows
  (Nicaragua 182,590, Venezuela 29,495 refugees/asylum-seekers) are below those stocks and add nothing.

**Check (dots, 5.14 M people).** National: mestizo 40.8, white 32.2 (+ other Europeans: 39.2
European in all), mulato 6.0 (census 6.7 incl. foreign-born), Afro CR 1.07 (1.05), Indigenous 3.1
(census 2.4; + Nicaraguan/Panamanian Indigenous immigrants), Nicaraguan-origin leaves 8.7% (446k; DESA
2024 423k: the resolve step spreads `unk.no_response` over Nicaraguans too, +5%).
Distritos (census 2011 -> dots): Limón Afro 17.0 -> 18.7%, mulato 11.5 -> 11.0; Telire indigenous
97.6 -> 98.8 (Bribri 85, Cabécar 13); Bratsi 63.0 -> 67.5 (Bribri 42, Cabécar 13); Boruca 70.2 -> 80.0
(Brunca 46, Teribe 20); Uruca (La Carpio) Nicaragua-born 30.3% -> Nicaraguan 36.5%; Pavas 12.0 -> 15.1;
Los Chiles 31.2 -> 39.0. Before (Tier 4 model) Limón had 7.5% Afro, Telire 41% indigenous and
Uruca 1.7% Nicaraguan.

**Known issues.** Composition is 2011 (the 2022 census reached 61% coverage and published no ethnic
tables by distrito). The white/mestizo split has no sub-national source. Within-territory split by
community counts and the out-of-territory seeds are judgement. Foreign-born ethnic answers are
removed in proportion (not tabulated). Labrador (San Mateo) and a few other new distritos were joined to
their 2011 parent by shared border, not by a cited decree.

---

## History: Tier 4 national targets


`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2011. 'Blanco o mestizo' is one category (`mix.mestizo_cri`); the white overlay (LAPOP 0.38, unchanged) separates whites. Foreign-born 8.97% (mostly Nicaraguan) as `unk.foreign_unspecified`, census shares scaled to the native-born. Mulato 6.7% vs Afro 1.1% now follow the census (fixes audit 3 item 27).

Confidence: high.

## Sources

- INEC Costa Rica, X Censo Nacional de Poblacion 2011 (total 4,301,712), etnia/raza and pueblo indigena, as tabulated in Wikipedia 'Demographics of Costa Rica' (CEPAL: https://celade.cepal.org/censosinfo/manuales/CR_IndicProvinciales_2011.pdf)
- Censo 2011: 385,899 foreign-born (8.97%

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_cri | 46.90 | mix.mestizo_cri | 76.14 |
| seu.spanish | 37.45 | unk.foreign_unspecified | 8.97 |
| afd.afro_costa_rican | 6.18 | mix.mulato_cri | 6.12 |
| mix.mestizo_nic | 3.16 | unk.no_response | 5.42 |
| ind.cabecar | 0.67 | afd.afro_costa_rican | 0.96 |
| afd.nicaraguan_creole | 0.67 | ind.other_isthmo_caribbean | 0.73 |

## Audit 5 (americas, 1 Dec 2026)

White (LAPOP 38%) is now a target row (`seu.white_cri` 36% + white immigrants), taken out of "blanco o mestizo". The white overlay had taken 38% of every mixed leaf, cutting mulato from the census 6.1% to 3.95% and Nicaraguan immigrants from 6.7-8.2% to 3.7%. Rename of `mix.mestizo_cri` to "Mestizo (Costa Rica)" proposed (americas_renames.csv).

Confidence: medium.

### Sources

- LAPOP AmericasBarometer 2026, Costa Rica, ETID

### Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_cri | 49.59 | mix.mestizo_cri | 40.14 |
| seu.spanish | 37.56 | seu.white_cri | 36.00 |
| mix.mulato_cri | 3.95 | unk.foreign_unspecified | 8.97 |
| mix.mestizo_nic | 2.56 | mix.mulato_cri | 6.12 |
| afd.afro_costa_rican | 1.05 | unk.no_response | 5.42 |
| ind.other_isthmo_caribbean | 0.84 | afd.afro_costa_rican | 0.96 |
| afd.nicaraguan_creole | 0.52 | ind.other_isthmo_caribbean | 0.73 |
| ind.bribri | 0.44 | ind.bribri | 0.39 |
