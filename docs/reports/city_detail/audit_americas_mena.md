# City detail audit: Americas, Russia and Ukraine, Middle East and North Africa

Date: 4 December 2026. Auditor: Claude. Owner's request: "uncoarsify everything", meaning realistic distributions inside cities and regions everywhere. This audit is the second one, after `audit.md` (Europe). It uses the same method: keep each country's counts and place each group inside its coarse unit using a finer table (`pipeline/finesplit.py`, or `pipeline/build.py` `refine_fine` with `fine_labels` / `fine_counts`).

**Scope and rules.**
- No code, overlay, crosswalk or `source.yaml` was edited, and no build was run.
- Data went only into `data/raw/<iso3>/fine/`, which is not committed. Disk was 4.1–5.0 GB free throughout.
- Downloads total 280 MB. Large archives were reduced to compact parquet or gzipped CSV in the scratchpad, and the archives were deleted. The SHA-256 of each original archive is in a `sha256*.txt` file next to the outputs.
- Scratch scripts are in the session scratchpad. Their logic is described in each section.

**Reachability from this machine.**

Hosts that worked:
- INEGI, DANE (microdatos and geoportal), INEI's Redatam, INE Chile's Redatam and its Google Cloud Storage bucket
- ecuadorencifras.gob.ec, hcp.ma and rgph2014.hcp.ma, INDEC's Redatam portal (its query engine fails, see below)
- data.gov.qa, data.gov.bh, ncsi.gov.om / data.gov.om, csb.gov.kw, dsc.gov.ae, ukrcensus.gov.ua
- pop-stat.mashke.org

Hosts that did not work:
- No answer (timeout or refused): rosstat.gov.ru and all regional `NN.rosstat.gov.ru`, data.tuik.gov.tr, capmas.gov.eg, portal.saudicensus.sa, psa.gov.qa, paci.gov.kw, amar.org.ir, ons.dz, onei.gob.cu, digestyc.gob.sv, censopoblacion.gt, redatam.ine.gob.ve, database.ukrcensus.gov.ua (HTTP 503).
- HTTP 403 to automated clients: censoecuador.gob.ec, ibge.gov.br, inec.cr, one.gob.do. These were not worked around. Sources there are described from documentation and marked "not verified".

---

## 1. Summary

### 1.1 Summary table

Value = people in units that are coarse today (or modelled countries) × the detail and placement the fine source adds. Effort: S ≤ 1 day, M 2–4 days, L ≥ 1 week. "Downloaded" means in `data/raw/<iso3>/fine/`.

| Rank | Country | Now | Finest public source found | Fine unit (count, typical pop) | Group detail | Year | Data | Boundaries | Approach | Effort | Value |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | COL | municipio (1,122; Bogotá 7.2 M is one unit) | DANE CNPV 2018 **person microdata (full count, anonymised)** linked to the anonymised MGN unit through the "marco de georreferenciación" file | 405k manzanas (median 62 people), 29,197 urban secciones (median 920), 25.6k rural secciones | 7 self-recognition classes (indigenous, Rrom, raizal, palenquero, NARP, none, not stated), ~110 indigenous pueblos, born abroad | 2018 | **downloaded** (aggregated, 431,131 units, 44.16 M persons) | **downloaded**: MGN 2018 anonymised manzana polygons (505k), urban part matches 99.4% of persons | B (finesplit) or `refine_fine`, at urban sección; rural secciones need one more file | M | **very high** |
| 2 | MEX | municipio (2,469) | INEGI CPV 2020 "AGEB y manzana urbana" (RESAGEBURB) | 64,313 urban AGEBs (median 1,047); 1.61 M manzanas | indigenous-language speakers (P3YM_HLI, no-Spanish P3HLINHE), people in indigenous households (PHOG_IND), Afro-Mexican self-ID (POB_AFRO), born in another state | 2020 | **downloaded** (32 states, compact parquet) | AGEB polygons already in hand (`mg_2020_integrado.zip`, layer `00a`); manzana polygons not downloaded | B / `refine_fine` by AGEB; rural localities from ITER (in hand) | M | **very high** |
| 3 | CHL | modelled (Tier 4) | INE Censo 2024: **manzana-entidad base** + Redatam comuna tables | 197,032 manzanas / rural entidades; 346 comunas | manzana: indigenous, born abroad, foreign nationality, Afro-descendant, speaks an indigenous language. Comuna: 10 pueblos, 14 nationalities + regional groups, born in Chile, Afro | 2024 | **downloaded** | **downloaded**: INE cartography 2024 (manzanas, entidades, comunas, all 16 regions) | new adapter (comuna counts) + B to manzana | M | **very high** (modelled → census) |
| 4 | RUS | federal subject (83, mean 1.7 M) + GREG model | VPN-2020 (2021) Tom 5 regional tables: **nationality by urban okrug, municipal raion, city district and settlement** (pop-stat.mashke.org compilation of Rosstat regional tables) | ~2,300 municipal units; Moscow's municipal districts and New Moscow settlements; city districts (Kazan 7, Makhachkala 3 …); villages | ~150 nationalities | 2021 | **downloaded** (80 subject pages, 4.6 MB) | not downloaded (OSM admin_level 6/8, geoBoundaries RUS ADM2) | A (same census, finer rows) | M–L | **very high** (146 M people now modelled inside subjects) |
| 5 | PER | modelled (Tier 4) | INEI CPV 2017 Redatam (CPV2017DI) | 1,874 districts (Lima's 43: ~230k each) | ethnic self-ID 12+ (11 classes incl. Nikkei, Tusán); mother tongue 3+ (48 languages) | 2017 | **downloaded** | not downloaded (geoBoundaries PER ADM3 / INEI limits) | new adapter at district | M | **high** |
| 6 | ECU | modelled (Tier 4) | INEC CPV 2010 **manzana-level microdata** (2022 microdata on censoecuador.gob.ec, 403 here) | 225,721 manzanas, 40,640 sectors (median 342) | 8 self-ID classes (indigenous, Afro, negro, mulato, montubio, mestizo, white, other), ~30 indigenous nationalities/pueblos, born abroad | 2010 (counts 2022 at parroquia: not fetched) | **downloaded** (aggregated) | **downloaded**: INEC 2022 anonymised sectors (52,946; 89% of 2010 persons' sector codes match) | new adapter (2022 parroquia counts) + B by 2010 sector shares | M | **high** |
| 7 | MAR | modelled + regional relocate | HCP RGPH 2014 "Indicateurs communaux – Individus" | 1,982 rows: regions, provinces, communes and arrondissements (Casablanca 16, Rabat 5, Fès, Marrakech, Tanger …) | local languages used: Darija, Tachelhit, Tamazight, Tarifit, Hassania (share) | 2014 (2024 by commune only on a Superset dashboard) | **downloaded** | not found here (OSM communes) | new adapter or `relocate` rows by commune | M | **high** |
| 8 | UKR | oblast (27), 2001 | 2001 census by **raion and city council** (pop-stat compilation of the State Statistics Committee tables) | ~1,380 raions and cities (pre-2020 raions) | ~130 nationalities | 2001 | **downloaded** | pre-2020 raions (geoBoundaries UKR ADM2 old raions; not checked) | A | S–M | medium (stale; 2026 displacement) |
| 9 | ARG | modelled | INDEC Censo 2022 by departamento/partido/comuna (Redatam `binarg/…BASE=CPV2022`; the query engine answered "Access violation") | 527 departments; CABA 15 comunas, GBA 24 partidos | indigenous or descendant, Afro-descendant, country of birth | 2022 | not downloaded | INDEC departments (not fetched) | new adapter | M | medium-high |
| 10 | GTM | modelled | INE Censo 2018 microdata and tables (censopoblacion.gt, unreachable) | 340 municipios; lugares poblados | pueblo (Maya, Garífuna, Xinka, Afro, Ladino, foreign) + 22 Mayan linguistic communities | 2018 | not downloaded | INE / OCHA municipios | new adapter | M | medium-high |
| 11 | BOL, VEN, PAN, HND, TTO, CUB, DOM, others | modelled | see section 3.11 | municipio / parroquia / corregimiento | indigenous / Afro / colour | 2011–2024 | not downloaded | – | new adapters | M each | medium (country), low (cities) |
| 12 | OMN, SAU, KWT, ARE, QAT, BHR | national or region/governorate | nationals vs non-nationals by wilayat (OMN), governorate (SAU 2022, not verified), area (KWT, not verified); Dubai communities by sex; Qatar zones (totals only) | 61 wilayats / ~150 governorates / ~130 areas / ~226 communities / 98 zones | national / non-national only | 2020–2024 | not downloaded | – | B (citizen / non-citizen) or proxies | S–M | medium-low |
| 13 | IRN | modelled | SCI 2016 census: citizenship by county (pop-stat compilation) | 429 counties × urban/rural | Iran / Afghanistan / Iraq / Pakistan / Turkey / other | 2016 | **downloaded** | geoBoundaries IRN ADM2 (not checked) | `relocate` Afghans by county | S | low-medium |
| 14 | TUR | modelled + province relocate | nothing ethnic below province. Foreign residents by district exist in TÜİK MEDAS (unreachable). Mother tongue 1965 by province and towns | – | – | – | not downloaded | – | relocate rows only | S | low |
| – | EGY, IRQ, SYR, DZA, TUN | modelled | nothing found below governorate / wilaya | – | – | – | – | – | none | – | – |
| – | CAN, BRA, PRI, ISR/PSE | DA (57,936, 400–700 people), setor (468k), tract (939), statistical areas | already fine | – | – | – | – | – | none | – | done |

### 1.2 What the gain looks like

D = ½ Σ_i |m_i/M − r_i/R| over the fine units of one city (method as in `audit.md` §1.3). Today D is 0 inside every coarse unit, and inside a modelled country the placement comes from homelands, not counts.

| City (fine units) | Group | City share | D |
|---|---|---|---|
| Cali (1,018 urban secciones) | NARP (Afro-Colombian) | 14.4% | 0.37 (manzana 0.46) |
| Cartagena (658 secciones) | NARP | 20.0% | 0.40 |
| Barranquilla (591 secciones) | NARP | 5.1% | 0.65 |
| Bogotá (2,885 secciones) | born abroad (mostly Venezuelan, 2018) | 2.9% | 0.27 |
| Bogotá (2,885 secciones) | NARP | 0.9% | 0.24 |
| Guadalajara (442 AGEBs) | indigenous-language speakers | 0.4% | 0.41 |
| Puebla (497 AGEBs) | indigenous-language speakers | 2.9% | 0.48 |
| Mérida (526 AGEBs) | indigenous-language speakers (Maya) | 6.8% | 0.24 |
| Mexico City (2,433 AGEBs) | indigenous-language speakers | 1.4% | 0.28 |
| Mexico City (2,433 AGEBs) | Afro-Mexican | 2.0% | 0.30 (noisy: small counts) |
| Gran Santiago (1,640 urban zonas) | born abroad | 13.7% | 0.41 (comuna 0.34, manzana 0.44) |
| Gran Santiago (1,640 zonas) | indigenous (mostly Mapuche) | 7.2% | 0.23 |
| Gran Santiago (1,640 zonas) | Afro-descendant | 0.9% | 0.41 |
| Lima (43 districts) | Quechua (self-ID 12+) | 16.3% (3–31% by district) | 0.21 |
| Lima (43 districts) | white | 7.2% (4–30%) | 0.16 |
| Guayaquil (4,814 sectors, 2010) | Afro-Ecuadorian + negro + mulato | 10.9% | 0.31 |
| Quito (5,991 sectors, 2010) | indigenous | 4.1% | 0.49 |
| Quito (5,991 sectors, 2010) | white | 6.7% | 0.32 |
| Moscow (municipal districts and settlements) | Uzbeks; Kyrgyz; Tajiks; Azerbaijanis; Tatars | 0.3; 0.2; 0.2; 0.4; 0.9% of stated | 0.25; 0.29; 0.28; 0.20; 0.12 |

At manzana or sección level, D for small groups is biased upward by small-number noise (Colombian manzanas average about 90 people), so 0.5–0.9 there means "clustered", not an exact value. The sección or zona values are the honest ones.

---

## 2. Implementation approach

### 2.1 Fit to the existing machinery

The pattern from `impl_a.md`, `impl_b.md` and `impl_bel.md` carries over:

- **B (`finesplit.disaggregate`)** when the fine table has fewer categories than the counts.
  - The counts stay as they are: municipal counts × full group detail.
  - Fine units replace the coarse polygon (`replace_units`) with the coarse unit as `rescale_group`.
  - With hundreds of thousands of fine units, use `quantum` as for Italy.
- **`refine_fine` (`fine_labels` / `fine_counts`)** when the fine units are much smaller than a 100 m WorldPop cell or very many.
  - Use it for COL manzanas and MEX manzanas. It is also the safer choice for COL urban secciones and MEX AGEBs.
  - The second-generation and other overlays then run on the coarse unit, and only the dots move. That is the reason given in `impl_b.md` for DEU.
- **New adapters** for modelled countries: CHL, PER, ECU, MAR, ARG, GTM and the others.
  - Here the gain is first at country level: census counts instead of the Tier 4 model, with the D-041/D-047 conversions applied as now.
  - The city gain comes on top.
- **A (replace)** for RUS and UKR: the same census tables, at municipal level instead of region level.

### 2.2 Category chains (fcat) per country

| Country | Coarse counts kept | Fine categories → chain |
|---|---|---|
| COL | municipio × group (adjusted 2021 figures, as now) | indigenous pueblo X → `P<code>` → `E1` → `_T`; NARP → `E5`; raizal → `E3`; palenquero → `E4`; Rrom → `E2`; mestizo residual → `E6` (+ `E9` not stated); post-2018 Venezuelans (overlay) → `BORN_ABROAD` |
| MEX | municipio × group (microdata, as now) | language-named indigenous groups → `P3YM_HLI`; self-ascribed non-speakers → `PHOG_IND` → `P3YM_HLI`; Afro-Mexican → `POB_AFRO`; mestizo residual → `REST` = POBTOT − PHOG_IND − POB_AFRO (clipped ≥ 0); suppressed `*` cells take the AGEB remainder within the municipio, as BEL does |
| CHL (new) | comuna × {10 pueblos, Afro, nationality or birth country, Chilean residual} from the Redatam tables | pueblos → `n_pueblos_orig`; immigrants by country → `n_inmigrantes`; Afro → `n_afrodescendencia`; residual → `n_per − n_pueblos_orig − n_inmigrantes`; suppressed `*` (1–4 people) → zona remainder |
| PER (new) | district × self-ID (P25), Quechua/Aymara split by mother tongue (P11) for named Amazonian peoples | none below district (Redatam 2017 has no zona/manzana break) |
| ECU (new) | parroquia × self-ID (2022, when fetched) or the 2010 parroquia sums | indigenous nationality X → `N<code>` → `E1`; Afro → `E2+E3+E4`; montubio → `E5`; white → `E7`; mestizo → `E6`; post-2010 Venezuelans → `BORN_ABROAD` |
| RUS | – (A: municipal rows replace subject rows) | – |
| MAR (new or relocate) | province/prefecture totals | Tachelhit / Tamazight / Tarifit / Hassania shares per commune |

### 2.3 Caveats

- **Base and year.**
  - COL microdata are the raw 2018 census: NARP were undercounted by about 30% (`sources/COL/source.yaml`). B uses only the shares within each municipio, so the adjusted totals stay.
  - ECU uses 2010 shares within 2022 parroquias, so new neighbourhoods built after 2010 take the parroquia's rest-of-parroquia composition.
  - MEX AGEB values and microdata are both 2020.
- **Overlapping questions.**
  - In CHL, `n_pueblos_orig`, `n_inmigrantes` and `n_afrodescendencia` overlap (Bolivian and Peruvian Aymara and Quechua). The residual must not go negative: clip it, then renormalise within the zona.
  - In MEX, POB_AFRO and indigenous overlap (1.06 M people).
- **Suppression.**
  - MEX `*`: 14% of AGEB Afro values and 20% of manzana values. Values are hidden where a unit has 1–2 dwellings.
  - CHL `*`: 25% of manzanas have `n_inmigrantes` suppressed.
  - Fill both from the parent remainder.
- **COL anonymisation.**
  - 1,618 anonymised units (LEA and small centros poblados, 256k persons) are coded at clase or centro-poblado level and have no manzana polygon. Leave them in the municipio's rest.
  - Rural clase 3 units (6.9 M persons) are rural secciones. Their polygons are `MGN_ANM_SECCION_RURAL`, 434 MB zipped, not downloaded.
- **RUS non-response.**
  - 16.6 M people (11.3%) stated no nationality. The rate runs up to 95% in some Moscow units, because of administrative-record enumeration.
  - Use stated shares for the split and keep `unk.no_response` as the source.yaml already does.

---

## 3. Country sections

### 3.1 Colombia (COL), rank 1

- **Now.** CNPV 2018, DANE adjusted ethnic figures (June 2021), municipio (1,122). Bogotá (7.2 M), Medellín (2.4 M), Cali (1.8 M in the census), Barranquilla and Cartagena are single units.
- **Source.** DANE, *Censo Nacional de Población y Vivienda 2018*, anonymised microdata, catalogue 643:
  - Page: https://microdatos.dane.gov.co/index.php/catalog/643/get-microdata.
  - Files: 33 department zips (`…/catalog/643/download/12143`–`12175`), 2.47 GB in total.
  - Each holds `CNPV2018_5PER_A2_<dd>.CSV` (persons: `PA1_GRP_ETNIC`, `PA11_COD_ETNIA`, `PA_LUG_NAC`) and `CNPV2018_MGN_A2_<dd>.CSV`.
  - The MGN file maps every dwelling (`COD_ENCUESTAS`, `U_VIVIENDA`) to `COD_DANE_ANM`: the 22-digit anonymised manzana, or the next level up where the manzana could not be shown. It also gives `UA1_LOCALIDAD`, Bogotá's localidad or a city's comuna.
  - Every person matched.
- **Detail.** `PA1_GRP_ETNIC`: 1 indigenous, 2 Rrom, 3 raizal, 4 palenquero, 5 negro/mulato/afrodescendiente, 6 none, 9 not stated. `PA11_COD_ETNIA`: ~110 indigenous pueblos. `PA_LUG_NAC = 3`: born abroad.
- **Downloaded.**
  - `data/raw/col/fine/cnpv2018_anm/<dd>.parquet`, 4 MB in total. Long format (`COD_DANE_ANM`, `UA1_LOCALIDAD`, `cat`, `count`) with `cat` = `E<code>`, `P<pueblo>`, `BORN_ABROAD`. 431,131 units, 44,164,417 persons.
  - SHA-256 of the 33 zips: `sha256_outer_zips.txt`. The zips themselves were deleted.
- **Boundaries.**
  - DANE geoportal, *MGN 2018 integrado con CNPV 2018*. The catalogue JSON is `https://geoportal.dane.gov.co/laboratorio/serviciosjson/geoportal2019/geoportal-datos-geoestadisticos.php`. The file is `https://geoportal.dane.gov.co/descargas/mgn-integrado/MGN_ANM_MANZANA_(Geopackage).zip` (324 MB).
  - Downloaded as `data/raw/col/fine/mgn2018_anm_manzana_s1m.parquet` (71 MB): 504,996 polygons, simplified to 1 m, with `COD_DANE_A`, `MPIO_CDPMP`, `CLAS_CCDGO` and `TP27_PERSO`.
  - 403,916 of the microdata units match a polygon (36.998 M persons). The rest are 27,215 units with 7.17 M persons: rural secciones (6.91 M) and units anonymised to clase level (0.26 M).
  - Urban secciones are the first 20 digits: 29,197 units, median 920 people.
  - Rural secciones are in `MGN_ANM_SECCION_RURAL_(Geopackage).zip` (434 MB). It was not downloaded, for the disk budget.
- **Licence.** As in `sources/COL/source.yaml`: free use citing DANE, no redistribution of the raw files. Derived dots are fine, and the aggregated parquet stays in `data/raw` (not committed).
- **Approach.**
  - B, or `refine_fine` with urban sección labels.
  - Rural: either fetch the rural sección polygons, or leave each municipio's rural part as `<mpio>~rest`, which takes the rural remainder.
  - Indigenous pueblos follow their own `P` code where the municipio has them, so Wayuu, Zenú, Nasa and Emberá land on the right resguardo or barrio.
- **Effort.** M. **Value.** Very high: 52 M people; every Colombian city goes from one blob to ~900-person secciones; Afro-Colombian and Venezuelan clustering is strong (table 1.2).

### 3.2 Mexico (MEX), rank 2

- **Now.** CPV 2020 cuestionario ampliado (municipal estimates) on ITER totals, municipio (2,469).
  - Mexico City's alcaldías average 0.57 M people.
  - Tijuana (1.9 M), León (1.7 M), Puebla, Ecatepec, Guadalajara, Zapopan, Monterrey, Mérida, Cancún, Juárez and Culiacán are single units.
- **Source.** INEGI, *Censo de Población y Vivienda 2020, Resultados sobre AGEB y manzana urbana*, at `https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/ageb_manzana/ageb_mza_urbana_<ee>_cpv2020_csv.zip`, 32 files (~280 MB zipped).
- **Unit.** Urban AGEB: 64,313 AGEBs with 100.3 M people, median 1,047. Manzana: 1.61 M.
- **Detail.**
  - P3YM_HLI: speakers of an indigenous language, aged 3+ (3.16 M in urban AGEBs). P3HLINHE: speakers who do not speak Spanish.
  - PHOG_IND: people in indigenous households (6.04 M).
  - POB_AFRO: Afro-Mexican or Afro-descendant self-ID (2.05 M).
  - PNACOE: born in another state.
  - No language detail, no self-ascription (the 19% figure) and no foreign-born. Those stay municipal, from the microdata.
- **Downloaded.**
  - `data/raw/mex/fine/resageburb2020_ethnic.parquet` (11 MB): all AGEB and manzana rows with ENTIDAD, MUN, LOC, AGEB, MZA, POBTOT, P_3YMAS, PNACENT, PNACOE, P3YM_HLI, P3HLINHE, PHOG_IND and POB_AFRO. Suppressed values are NaN.
  - Zip checksums: `resageburb2020_zip_sha256.txt`.
- **Boundaries.**
  - AGEB polygons are layer `00a` of `data/raw/mex/mg_2020_integrado.zip`, already in hand (urban and rural AGEBs).
  - Manzana polygons (`00m`) come only in the per-state Marco Geoestadístico files. They were not downloaded and are not needed: an AGEB is about the size of a few 100 m cells.
  - Rural localities: ITER (in hand) with `00l` / `00lpr`.
- **Licence.** INEGI Términos de libre uso, with the credit "Fuente: INEGI".
- **Approach.**
  - B or `refine_fine` with AGEB labels. The municipio stays the counting unit, and the fine table places the groups.
  - In rural areas, rural AGEBs hold their localities' ITER composition. The ITER localidad rows already carry P3YM_HLI, PHOG_IND and POB_AFRO.
- **Effort.** M. **Value.** Very high: 126 M people. Within-city D of 0.24–0.48 for indigenous-language speakers (Mérida's Maya south, Puebla's periphery, Monterrey's Nahua and Otomí migrants). Afro-Mexicans in Acapulco and the Costa Chica.

### 3.3 Chile (CHL), rank 3

- **Now.** Tier 4 national targets: groups placed by the homeland model and `relocate` rows.
- **Sources.** INE Chile, *Censo de Población y Vivienda 2024*. The catalogue is `https://brave-grass-0c5df3c0f.3.azurestaticapps.net/datos.json`, the census site's download page. All files are in `https://storage.googleapis.com/bktdescargascenso2024/`.
  - `Datos_agregados/Base_manzana_entidad_CPV24.zip` (25 MB): 197,032 manzanas and rural entidades (18,480,432 people) with `n_per`, `n_inmigrantes` (born abroad), `n_nacionalidad` (foreign nationality only), `n_pueblos_orig`, `n_afrodescendencia`, `n_lengua_indigena` and 180 other variables. Values of 1–4 are shown as `*`.
  - `Base_zona_localidad_CPV24.zip` (3 MB): zonas and rural localidades. The dictionary is `diccionario_variables_glosas_censo2024.xlsx`.
  - Redatam `https://redatam.ine.gob.cl/redbin/RpWebStats.exe/` (BASE=CENSO_2024), frequencies by COMUNA, saved as `redatam_comuna_<VAR>.csv.gz`:
    - `P28_PUEBLO_PERT`: Mapuche, Aymara, Diaguita, Quechua, Atacameño, Colla, Chango, Rapa Nui, Kawésqar, Yagán, Selk'nam, other; 2,103,468 in total.
    - `P27_NACIONALIDAD_ESP`: Chile, Venezuela, Peru, Colombia, Bolivia, Haiti, Argentina, plus regional remainders; 18.38 M.
    - `P25_LUG_NACIMIENTO_REC`.
    - `P29_AFRODESCENDENCIA_REC`.
  - Microdata (personas, 416 MB) also exist at comuna-área level, but are not needed.
- **Boundaries.** INE cartography 2024, regional geoparquet (`Cartografia/GEOPARQUET/Cartografía_censo2024_R<nn>.zip`, 760 MB in total). The Manzanas, Entidades and Comunal layers were kept, simplified to 1 m, with the `n_*` fields: `data/raw/chl/fine/carto2024/carto2024_R<nn>.parquet`, 105 MB in total. Archive checksums are in `sha256_zips.txt`.
- **Licence.** INE Chile open data. The terms were not checked: confirm before release.
- **Approach.**
  - New adapter. Counts are comuna × pueblo, comuna × nationality (or birth country) and comuna × Afro, from the Redatam tables. Overlaps (indigenous foreigners) can be resolved with one more Redatam crosstab, P28 × P27 by comuna, using the same script.
  - Then B to manzana or entidad (urban `rescale_group` = comuna).
  - The existing CHL `national_targets.csv` and the D-047 white-origin conversions apply to the Chilean residual.
- **Effort.** M. **Value.** Very high: 20 M people go from modelled to census. Santiago 6.2 M: immigrants D 0.41 across zonas (Santiago centro, Estación Central and Independencia against the east), Mapuche in the southern and western comunas.

### 3.4 Russia (RUS), rank 4

- **Now.** VPN-2020 Tom 5 table 1, by federal subject (83). Placement inside subjects comes from GREG homelands (D-020).
- **Source.** Rosstat VPN-2020 (census day 1 Oct 2021), Tom 5 regional tables ("Национальный состав населения по муниципальным образованиям"). Rosstat publishes these on the ~85 regional sites (`NN.rosstat.gov.ru`), none reachable from here. They are compiled on pop-stat.mashke.org (`https://pop-stat.mashke.org/russia-census-2021-ethnic/<subject>.htm`, 80 subject pages). Each row is a unit with its total, "stated nationality" and ~150 nationalities. The units are:
  - urban okrug and municipal raion
  - city district (Kazan 7, Makhachkala 3, Ufa …)
  - Moscow's municipal districts (Bogorodskoye, Veshnyaki …) and New Moscow settlements
  - rural and urban settlement, and village
- **Downloaded.**
  - `data/raw/rus/fine/popstat_vpn2021_ethnic/<subject>.tsv.gz` (4.6 MB): each HTML table flattened to tab-separated rows, with the header row first and data rows of name + 151 values. Example: Tatarstan has 4,129 rows, from the republic down to villages.
  - The subject totals page is `_total_by_subject.tsv.gz`.
  - Checksums were not recorded: the pages were streamed and converted. Re-fetch when an adapter adopts them.
- **Licence.** Rosstat official statistics, no licence stated (as now). The pop-stat compilation states none either: licence risk unknown. Before release, spot-check totals against a Rosstat regional PDF (for example `68.rosstat.gov.ru/storage/mediabank/ВПН2020 том 5.pdf`) from a machine that reaches Rosstat.
- **Boundaries.** Municipal raions and urban okrugs: OSM `admin_level=6`. Moscow's districts: OSM `admin_level=8`. geoBoundaries RUS ADM2 may be older. Not downloaded. Matching names to polygons is the main work.
- **Approach.** A: replace the subject rows with municipal rows, keeping the same 150 categories and crosswalk. Use settlement rows only where polygons exist; elsewhere the municipal raion with the GREG model inside is fine. The 11% non-response is split by stated shares (§2.3).
- **Effort.** M–L. **Value.** Very high: 146 M people placed by counts instead of homelands. Examples:
  - Moscow: Central Asians clustered, D 0.25–0.29.
  - Dagestan's peoples by raion.
  - Bashkir and Tatar villages in Bashkortostan.
  - Siberian indigenous settlements.
  - Kazan, Ufa and Makhachkala city districts.

### 3.5 Peru (PER), rank 5

- **Now.** Tier 4 national targets (2025 census national shares) and `relocate_cities` for Lima and Arequipa.
- **Source.** INEI, *Censos Nacionales 2017*, Redatam WebServer base CPV2017DI. Crosstab Distrito × variable via POST to `https://censos2017.inei.gob.pe/bininei/RpWebStats.exe/CrossTab?` (ITEM=CRUCPOB), with the HTML output parsed.
  - `cpv2017_p25_etnia_distrito.csv.gz`: P25 self-identification, 12+. Categories: Quechua, Aymara, Amazonian native, other indigenous, Afro-Peruvian, white, mestizo, other, don't know, Nikkei, Tusán.
  - `cpv2017_p11_lengua_materna_distrito.csv.gz`: P11 mother tongue, 3+: Quechua, Aymara, Asháninka, Awajún, Shipibo-Konibo, Shawi, Matsigenka, Achuar, Kukama, Tikuna and ~40 more.
  - 1,874 districts, with names as "Department, Province, distrito: Name". Join to ubigeo by name.
- **Not available.** The 2017 web base breaks only to district; there is no zona or manzana. 2025 census district tables were not found (only the national ethnic summary cited in `sources/PER/NOTES.md`).
- **Boundaries.** INEI district limits or geoBoundaries PER ADM3 (1,873). Not downloaded.
- **Licence.** Not checked (INEI official statistics).
- **Approach.** New adapter at district level. Scale to 2025/2026 totals. Self-ID for 12+ applied to all ages (as the national targets do now). Amazonian peoples named by mother tongue within each district. Post-2017 Venezuelans (~1.6 M) as now, placed by district later, if a district source turns up.
- **Effort.** M. **Value.** High: 34 M people from model to census. Lima's 43 districts range from 3% to 31% Quechua (D 0.21) and from 4% to 30% white. Andean and Amazonian districts get their own peoples.

### 3.6 Ecuador (ECU), rank 6

- **Now.** Tier 4 national targets.
- **Sources.**
  - INEC *Censo de Población y Vivienda 2010*, "Base de datos a nivel de manzana": `https://www.ecuadorencifras.gob.ec/documentos/datos/Poblacion_y_Demografia/Censo_poblacion_y_vivienda_/bdd_nivel_manzana_censal/CSV/CPV2010M_CSV_<Provincia>.zip` (25 files).
    - Persons carry I01–I06 (province, canton, parroquia, zona, sector, manzana).
    - P16 self-identification: 1 indigenous, 2 Afro-Ecuadorian, 3 negro, 4 mulato, 5 montubio, 6 mestizo, 7 white, 8 other.
    - P17 indigenous nationality or pueblo. P11L = 3: born abroad.
    - Aggregated to `data/raw/ecu/fine/cpv2010_manzana/<province>.parquet` (2.6 MB; 225,721 manzanas, 14,483,499 persons). Zip checksums are in `sha256_zips.txt`.
  - Census 2022: microdata and tables on censoecuador.gob.ec, which answered 403 here. The parroquia-level self-ID tables are expected there (not verified).
  - Boundaries: INEC 2022 anonymised census sectors, `https://www.ecuadorencifras.gob.ec/documentos/web-inec/capa/CapaSectores.zip` (423 MB). It has 52,946 sectors with 2022 total population only. Kept as `inec_sectores_anonimizados_2022_s5m.parquet` (47 MB, simplified to 5 m).
    - The 12-digit sector code has the same structure as 2010 (I01–I05). 36,531 of the 40,640 sectors of 2010 match, covering 12.95 M of 14.48 M persons.
- **Licence.** INEC site content CC BY 4.0, per the site footer. Confirm for the data files.
- **Approach.** New adapter.
  - Counts: 2022 parroquia × self-ID, once fetched from a machine that reaches censoecuador.gob.ec. Until then, the 2010 parroquia sums scaled to 2026.
  - Placement: B to sector by the 2010 sector shares (`E`, `N` codes).
  - Sectors without a 2010 match take the parroquia's rest.
- **Effort.** M. **Value.** High: 18 M people from model to census. Guayaquil's Afro-Ecuadorians (D 0.31), Quito's indigenous south and north-west (D 0.49), Esmeraldas.

### 3.7 Morocco (MAR), rank 7

- **Now.** Tier 4 model plus D-044 `relocate` by region (2024 census regional language shares).
- **Source.** HCP, *RGPH 2014 – Indicateurs communaux – Individus* (`https://rgph2014.hcp.ma/file/190479/`). Three sheets: all, urban and rural. 1,982 rows: kingdom, regions, provinces and prefectures, cercles, communes, and arrondissements of the large cities. Columns 46–50 give "Langues locales utilisées (non exclusives)": Darija, Tachelhit, Tamazight, Tarifit, Hassania, as % of the population.
  - Downloaded: `data/raw/mar/fine/rgph2014_indicateurs_communaux_individus.xlsx` (11 MB, `sha256.txt`).
  - RGPH 2024 publishes the same variables on a Superset dashboard (`https://resultats2024.rgphapps.ma/superset/dashboard/p/pmo6qLqylzY/`). Its chart-data API was not explored. The 2024 legal population by commune is `https://www.hcp.ma/file/242227`.
- **Boundaries.** Commune polygons were not found in hand. Options are OSM `admin_level=8`, or HCP's `rgphencartes.hcp.ma` (reachable, not explored).
- **Licence.** Not stated.
- **Approach.** Either a new adapter (commune counts = 2024 legal population × 2014 language shares, rescaled to the 2024 regional shares), or `relocate` rows by commune for Tachelhit (Souss, Anti-Atlas), Tamazight (Middle and High Atlas, Drâa-Tafilalet), Tarifit (Rif, Nador) and Hassania. The arrondissements place Amazigh speakers inside Casablanca, Rabat-Salé, Marrakech and Agadir. Languages are non-exclusive: use "Amazigh variety used" as the identity proxy, as the regional relocate does.
- **Effort.** M. **Value.** High for Morocco: 37 M people, with Amazigh shares ranging from 0 to 100% by commune.

### 3.8 Ukraine (UKR), rank 8

- **Now.** 2001 census by region (27). `sources/UKR` notes that the raion tables are in database.ukrcensus.gov.ua, which answers 503.
- **Source.** The same census by raion and city council (`https://pop-stat.mashke.org/ukraine-ethnic2001.htm`), ~1,380 rows with ~130 nationalities. Downloaded as `data/raw/ukr/fine/popstat_census2001_ethnic_raion_city.tsv.gz`, with the checksum of the HTML. The official equivalent is 2001.ukrcensus.gov.ua (reachable): "Національний склад населення" per oblast and raion.
- **Boundaries.** Pre-2020 raions and cities of oblast significance (geoBoundaries UKR ADM2 is the old raion set; check). Not downloaded.
- **Approach.** A at raion level. War displacement stays as now (`region_population_2026.csv`, region-level rescale), so raion shares redistribute within each region. Gains: Hungarians in Berehove raion, Romanians in Hertsa and Hlyboka, Bulgarians and Gagauz in Bolhrad, Moldovans, Crimean Tatars by raion, Russians in Donbas cities.
- **Effort.** S–M. **Value.** Medium: the source is stale. Occupied and front-line raions especially are unreliable for 2026.

### 3.9 Argentina (ARG), rank 9

- **Now.** Tier 4 national targets plus D-047 European-origin conversions.
- **Source.** INDEC *Censo 2022*, results by departamento (527): CABA's 15 comunas and the 24 partidos of Gran Buenos Aires. Variables: "se reconoce indígena o descendiente" (with pueblo), Afro-descendant, country of birth.
  - Redatam portal: `https://redatam.indec.gob.ar/binarg/RpWebEngine.exe/Portal?BASE=CPV2022`. The CrossTab engine answered "Access violation" to the form request used for Peru and Chile.
  - INDEC xlsx "cuadros por departamento" exist for the census. Not fetched.
- **Approach.** New adapter at department level, with country of birth for Bolivians, Paraguayans, Peruvians and Venezuelans. These are strongly clustered in Buenos Aires (Flores, Villa Lugano, Barrio 31, La Matanza), so radio censal would be the real city gain. Check whether the 2022 Redatam exposes fracción or radio.
- **Effort.** M. **Value.** Medium-high (46 M modelled).

### 3.10 Guatemala (GTM), rank 10

- **Source.** INE *XII Censo Nacional de Población 2018* (censopoblacion.gt; unreachable here). According to press reports and CEPAL, it has 3 CSV databases (persons, households, dwellings) with department and municipio, "pueblo de pertenencia" (Maya, Garífuna, Xinka, Afro-descendant/Creole/Afro-mestizo, Ladino, foreign) and "comunidad lingüística" (22 Mayan communities), plus 25 shapefiles. Not verified.
- **Approach.** New adapter by municipio (340). **Effort.** M. **Value.** Medium-high: 41.7% Maya, with strong municipal clustering by linguistic community (K'iche', Q'eqchi', Kaqchikel, Mam). City gain is small.

### 3.11 Other Americas (rank 11)

None of these was verified in detail; all are modelled today.

- **BOL**: INE *Censo 2024*, pertenencia a NPIOC (nation or people) by municipio (339). The 2012 Redatam goes to municipio. ine.gob.bo is reachable; files not located. `relocate_cities` already covers La Paz–El Alto, Cochabamba and Santa Cruz. Medium.
- **VEN**: INE *Censo 2011*, indigenous peoples and Afro self-ID by parroquia (redatam.ine.gob.ve unreachable). Stale after ~8 M emigrants. Low-medium.
- **PAN**: INEC *Censo 2023*, indigenous (by pueblo) and Afro-descendant by corregimiento (inec.gob.pa reachable; tables not located). Medium for Panama City (Afro-Panamanians, Guna in San Miguelito).
- **HND** (2013 Redatam, aldea level, ine.gob.hn reachable), **NIC** (2005), **SLV** (2007), **CRI** (2011 by distrito; 403), **BLZ** (2022): small, low.
- **Caribbean**:
  - TTO: CSO 2011, ethnic group by municipal corporation and community. cso.gov.tt is reachable. Medium for the Indo/Afro split.
  - GUY (2012 by region), SUR (2012 by district and resort), JAM (2011 parish, mostly Black).
  - CUB: ONEI 2012, skin colour by municipio; unreachable.
  - DOM: no ethnicity question. The 2022 census country of birth by municipio (Haitians) is at ONE, which answered 403.
  - HTI: none.
- **URY** (INE 2023, Afro ancestry) and **PRY** (2022, indigenous): national-level gains, not checked.

### 3.12 Gulf states (rank 12)

These countries report only nationals vs non-nationals below the national level. That still matters: non-nationals are 40–88% of residents, and they live in different districts and labour camps.

- **OMN** (now national targets): NCSI population by governorate and wilayat (61) × Omani / non-Omani, 2021–2023. GLMM reproduces it ("Oman: Population by nationality (Omani/non-Omani), governorate and wilaya", gulfmigration.grc.net). The NCSI Knoema portal data.gov.om is reachable. Not downloaded. B: citizen / non-citizen split by wilayat. S.
- **SAU** (now region, 13): GASTAT *Census 2022*, population by region and governorate × Saudi / non-Saudi. Expected on portal.saudicensus.sa (unreachable); not verified. M.
- **KWT** (now governorate, 6): CSB *Census 2021*, population by area (~130 residential areas) × Kuwaiti / non-Kuwaiti. Expected in CSB census tables; csb.gov.kw is reachable; not located. PACI has been unreachable from outside Kuwait since 2019 (GLMM). S–M.
- **ARE** (now national targets):
  - Dubai Statistics Center publishes population by community (~226) and sex, with no nationality. The male/female ratio is a citable proxy for worker housing (Jebel Ali, Al Quoz industrial, Muhaisnah/Sonapur).
  - Abu Dhabi SCAD: region × citizen / non-citizen.
  - M; medium-low.
- **QAT** (now national): PSA population by zone (98 zones, data.gov.qa dataset `population-area-and-population-density-per-square-kilometers-by-zone`). Totals only, no nationality. The Industrial Area zones are the worker-housing signal. Low.
- **BHR** (now governorate, 4): data.gov.bh has 2020 census tables by governorate only. Blocks were not found. None.

### 3.13 Iran, Turkey and the rest (ranks 13–14)

- **IRN**: no ethnic data exists. The 2016 census gives citizenship by county (429) × urban/rural (Afghanistan 1.58 M, Iraq 35k, Pakistan 14k). Downloaded as `data/raw/irn/fine/popstat_census2016_citizenship_county.tsv.gz` (pop-stat compilation of the Statistical Centre of Iran tables). Use: `relocate` Afghans (and the refugee stocks) by county instead of the national mix. S.
- **TUR**: nothing ethnic below province.
  - Mother tongue is from 1965, by province and towns of 10,000+ (pop-stat `turkey-lang1965.htm`). It is 60 years old and was not saved.
  - Foreign residents by district exist in TÜİK's query system (press cites Çankaya 33,904 foreigners, 2024), but data.tuik.gov.tr is unreachable here, and those figures have no nationality.
  - Syrians under temporary protection are by province (already used). Istanbul district figures appear only in press reports from 2019.
  - Keep relocate overlays. Low.
- **EGY**: CAPMAS 2017 has foreigners by governorate only in the public tables (capmas unreachable). Sudanese refugees in Giza and Cairo: UNHCR reports governorate only. None.
- **IRQ, SYR, DZA, TUN**: no ethnic or nationality data below governorate or wilaya. None.
- **ISR/PSE**: already at statistical area. Skipped.

### 3.14 Canada, Brazil, Puerto Rico (checked)

- **CAN**: dissemination areas (57,936, 400–700 people), with ethnic origin and visible minority. Already finer than any city-level source. Done.
- **BRA**: setor censitário 2022 (468,099), cor/raça and indígenas by setor; etnias by municipality. Done.
- **PRI**: tracts (939). Done.

---

## 4. Ranked plan

1. **COL** (M). Microdata aggregates and manzana polygons are in hand. Add rural sección polygons (434 MB zip) from a session with disk, or use `~rest`. B, or `refine_fine` at urban sección.
2. **MEX** (M). AGEB table in hand; AGEB polygons already in `mg_2020_integrado.zip`. `refine_fine` by AGEB inside municipios; rural from ITER localities.
3. **CHL** (M). New census adapter: comuna counts from Redatam, B to manzana or entidad. All data and polygons in hand. Fetch one P28 × P27 crosstab for the overlap.
4. **RUS** (M–L). Municipal and city-district tables in hand. Fetch municipal polygons (OSM), match names, replace subject rows. The biggest population gain in this region.
5. **PER** (M). District tables in hand; fetch ADM3 polygons; new adapter.
6. **ECU** (M). 2010 sector shares and 2022 sector polygons in hand. Fetch 2022 parroquia counts from a machine that reaches censoecuador.gob.ec, then the new adapter.
7. **MAR** (M). Commune language shares in hand. Get commune polygons; new adapter or commune-level `relocate`.
8. **UKR** (S–M). Raion table in hand; old-raion polygons.
9. **ARG, GTM** (M each). Fetch the department / municipio tables (INDEC xlsx; INE Guatemala from another host). New adapters.
10. **OMN, KWT, SAU** citizen / non-citizen by wilayat, area or governorate; **ARE** Dubai sex-ratio proxy (S–M each).
11. **IRN** Afghans by county (S); **BOL, PAN, TTO, VEN** adapters (M each).

Steps 1–3 alone cover Bogotá, Medellín, Cali, Barranquilla, Cartagena, Mexico City, Guadalajara, Monterrey, Puebla, Tijuana, Mérida and Santiago: about 50 M people in cities that are blobs or modelled today, with D 0.25–0.5 for the main groups. Step 4 changes placement for 146 M people.

---

## 5. Downloads made for this audit

All under `data/raw/` (not committed). Total ≈ 280 MB. Disk had 4.1–5.0 GB free.

| Path | Content | Size |
|---|---|---|
| `mex/fine/resageburb2020_ethnic.parquet`, `resageburb2020_zip_sha256.txt` | INEGI CPV 2020 AGEB and manzana urbana, ethnic columns, 32 states | 11 MB |
| `col/fine/cnpv2018_anm/<dd>.parquet`, `sha256_outer_zips.txt` | DANE CNPV 2018 microdata aggregated to anonymised MGN unit × self-recognition, pueblo, born abroad | 4 MB |
| `col/fine/mgn2018_anm_manzana_s1m.parquet`, `MGN_ANM_MANZANA_gpkg_zip.sha256` | DANE MGN 2018 anonymised manzana polygons | 71 MB |
| `chl/fine/Base_manzana_entidad_CPV24.zip`, `Base_zona_localidad_CPV24.zip`, `diccionario_variables_glosas_censo2024.xlsx`, `sha256.txt` | INE Chile Censo 2024 aggregated bases | 31 MB |
| `chl/fine/redatam_comuna_{P28_PUEBLO_PERT,P27_NACIONALIDAD_ESP,P25_LUG_NACIMIENTO_REC,P29_AFRODESCENDENCIA_REC}.csv.gz` | comuna frequencies | 0.05 MB |
| `chl/fine/carto2024/carto2024_R<nn>.parquet`, `sha256_zips.txt` | INE cartography 2024: manzanas, entidades, comunas (16 regions) | 105 MB |
| `per/fine/cpv2017_p25_etnia_distrito.csv.gz`, `cpv2017_p11_lengua_materna_distrito.csv.gz` | INEI 2017 district × ethnic self-ID / mother tongue | 0.5 MB |
| `ecu/fine/cpv2010_manzana/<province>.parquet`, `sha256_zips.txt` | INEC CPV 2010 manzana aggregates | 2.6 MB |
| `ecu/fine/inec_sectores_anonimizados_2022_s5m.parquet`, `CapaSectores_zip.sha256` | INEC 2022 anonymised sector polygons (5 m) | 47 MB |
| `rus/fine/popstat_vpn2021_ethnic/*.tsv.gz` | VPN-2020 nationality by municipality, city district and settlement (80 subjects) | 4.6 MB |
| `ukr/fine/popstat_census2001_ethnic_raion_city.tsv.gz`, `sha256.txt` | 2001 census nationality by raion and city | 0.1 MB |
| `irn/fine/popstat_census2016_citizenship_county.tsv.gz`, `sha256.txt` | 2016 census citizenship by county | 0.03 MB |
| `mar/fine/rgph2014_indicateurs_communaux_individus.xlsx`, `sha256.txt` | RGPH 2014 commune indicators incl. local languages | 11 MB |

Scratch scripts (session scratchpad, not kept in the repo):
- `col_agg.py`: microdata join and aggregation.
- `mex_ageb.py`: column extract.
- `pe_redatam.py` and `redatam_freq.py`: Redatam WebServer crosstab and area-frequency scrapers. `redatam_freq.py` stops at the "RESUMEN" national block.
- `chl_carto.py`, `col_mzn.py`: polygon compaction.
- `ecu_agg.py`.
- `html2tsv.py`: pop-stat flattening.

The Redatam scrapers work unchanged for any Redatam WebServer: Peru, Chile, and probably Bolivia, Honduras and Panama.

---

## 6. Short summary

- **Colombia, Mexico and Chile** publish census ethnicity below the city, with matching boundaries. All three tables and their polygons are now on disk.
  - Colombia: full-count microdata linked to 405k manzanas (29k urban secciones): NARP, indigenous pueblos, born abroad.
  - Mexico: 64k urban AGEBs: indigenous-language speakers, indigenous households, Afro-Mexicans.
  - Chile: 197k manzanas: indigenous, immigrants, Afro, plus comuna detail by pueblo and nationality.
  - Within-city D is 0.25–0.5 for the main groups, and 0 on the map today. Chile is also modelled today, so it gains at country level too.
- **Russia**: 2021 census nationality by municipality, city district and village is on disk for 80 subjects, via a compilation of Rosstat's regional tables. Rosstat itself is unreachable. Licence risk unknown. Polygons are the missing piece. 146 M people now placed by homelands.
- **Peru** (district, 2017), **Ecuador** (2010 manzana shares + 2022 sector polygons) and **Morocco** (2014 commune languages) are on disk and allow census-based adapters for countries that are modelled today. Ukraine's 2001 raion table is on disk too.
- **Not reachable or not verified:**
  - Ecuador 2022 microdata (403), Argentina's 2022 Redatam engine, Guatemala 2018, the Saudi 2022 census portal, Turkey's district foreign-resident figures, Rosstat.
  - Gulf states offer at best citizen / non-citizen by wilayat, governorate or area.
  - Iran, Turkey, Egypt, Iraq, Syria, Algeria and Tunisia have no ethnic tables below province.
- **Already fine:** Canada (DA), Brazil (setor) and Puerto Rico (tract). Israel/Palestine was skipped as instructed.
