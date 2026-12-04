# City detail, uploads 2: Japan (2025 census CSV) and Costa Rica (Censo 2011 by distrito)

Date: 4 December 2026. Not committed. KOR, MAR and PRT belong to another agent and were not touched;
builds were run only under `/tmp/worlddots-build.lock`.

## 1. Summary

| Country | Before | After | Units | National check | City check | Build |
|---|---|---|---|---|---|---|
| JPN | census 2025 table 49-1 (XLSX) by municipality | the uploaded CSV of the same table is read first; **content identical** (1,892 units x 28 columns, 0 differences) | 1,892 municipalities incl. Tokyo's 23 wards and designated-city wards (unchanged) | unchanged (adapter counts identical) | see 2.1 | 116 s |
| CRI | Tier 4 model (census 2011 national shares on the homeland map) | **new adapter**: Censo 2011 ethnic indicators and country of birth by distrito, INEC indigenous-territory table, growth overlay for post-2011 migrants | 472 distritos (2011), geoBoundaries ADM3 2022 dissolved | targets met (3.1) | Limón Afro 18.7% (census 17.0), Telire 98.8% indigenous (97.6), Uruca/La Carpio 36.5% Nicaraguan (30.3% Nicaragua-born in 2011) | 63 s |

**Core code:** none changed (`pipeline/*.py` untouched). New overlay table
`taxonomy/overlays/growth_since_census_cri.csv` (read through the existing `growth_since_census_*.csv`
glob, so it does not collide with other agents' rows).

## 2. Japan

**What the adapter used.** `sources/JPN/adapter.py` already used the 2025 census (令和7年国勢調査 人口等基本集計)
table 49-1 by municipality, from `data/raw/jpn/census2025_t49-1.xlsx` (built 1 Dec; city-detail
check in impl_h). The upload `data/raw/jpn/fine2025/census2025_nationality_by_municipality.csv` is the
e-Stat CSV of the same table. Parsed with a plain script (csv module, outside the data directory):
5,883 data rows (3 sexes x 1,961 areas); 1,961 = national + 47 prefectures + 特別区部 + 20 designated-city
totals + 1,892 municipalities/wards. All 1,892 units and 28 value columns equal the XLSX cell by cell;
'-' (14,799 cells) and '***' mean no value (read as 0).

**Change.** `census_table_csv()` reads the CSV (aggregates dropped: codes ending 000, 13100 特別区部, and a
city row followed by its own wards); `census_table()` uses it when present, else the XLSX. Checked
identical to the XLSX reader (same units, names, prefectures, values). Mapping, Nikkei/Korean-Chinese
overrides, Taiwan split, "その他" national mix, N03 boundaries and Ryukyuan/Ainu handling (convert
overlays: Okinawa 85% Ryukyuan, Amami, Hidaka/Iburi Ainu, Okinawa-born outside Okinawa) unchanged.
Notes and source.yaml updated (CSV sha256 added; licence unchanged: e-Stat / Government of Japan
Standard Terms of Use 2.0, CC BY 4.0-compatible).

**Rebuild.** 1,234,465 dots (previous build 1,234,313). The difference is not from the data: the
previous JPN stats predate diaspora overrides now in `taxonomy/diaspora_overrides.csv`
(JPN,CHN 8% Korean-Chinese: Korean +588 dots, Han −669; JPN,VNM and JPN,NPL minorities).

### 2.1 Japan city checks (dots after rebuild vs census 49-1, % of all residents)

| Municipality | Census foreign | Census main groups | Dots |
|---|---|---|---|
| Shinjuku-ku | 10.8 | Chinese 4.46, Korean 2.02, Nepali 0.89 | Han 4.70, Korean 2.64 (incl. 8% of Chinese as Korean-Chinese), South Asian 1.86 (Nepali + others) |
| Toshima-ku | 12.5 | Chinese 5.90, Nepali 1.30, Korean 0.81 | Han 5.78, South Asian 2.96, Korean 1.29 |
| Kawaguchi | 7.4 | Chinese 2.95, Vietnamese 0.71, Korean 0.34 | Han 3.28, Vietnamese 1.00, Korean 0.76 |
| Ōizumi (10524) | 21.0 | Brazilian 10.91, Peruvian 2.44, Vietnamese 1.34 | Brazilian non-Nikkei 2.82 (x 1/0.25 = 11.3 Brazilians), Vietnamese 1.17; Nikkei inside Japanese |
| Ōta (Gunma) | 6.8 | Brazilian 1.58, Vietnamese 1.02, Filipino 0.77 | Brazilian non-Nikkei 0.40 (~1.6), Vietnamese 1.16, Filipino/aun 1.25 |
| Hamamatsu Chūō-ku | 3.9 | Brazilian 1.29, Filipino 0.48, Vietnamese 0.57 | Brazilian non-Nikkei 0.33 (~1.3), Vietnamese 0.57 |
| Ikuno-ku (Osaka) | 19.2 | Korean 10.70, Vietnamese 2.68, Chinese 2.62 | Korean 10.75, Vietnamese 2.61, Han 2.37 |
| Kobe Chūō-ku | 8.2 | Chinese 3.57, Korean 1.23 | Han 3.72, Korean 1.92 |

Brazilians and Peruvians are 75% / 66% Nikkei (`eas.japanese`, existing override), so Ōizumi's and
Hamamatsu's Brazilians mostly appear as Japanese dots: intended (ethnicity, not nationality).
Kawaguchi's Kurds stay in "その他" with the national mix (known issue, needs ISA 25-12-t2).

## 3. Costa Rica

### 3.0 Inputs (parsed with plain scripts outside the data directories)

- `ethnic_indicators_by_distrito_2011.xlsx` (INEC Cuadro 4): 81 cantón total rows + 472 distrito rows,
  percentages only, in INEC code order.
- `country_of_birth_by_distrito_2011.xlsx` (Redatam P05C): 472 blocks `AREA # <code>`, "No Aplica" =
  born in Costa Rica, plus a national RESUMEN block (skipped). Totals: 4,301,712 people, 385,899
  foreign-born (Nicaragua 287,766), equal to the published census. Distrito population = native +
  foreign-born; the two tables align by order (two spelling variants: Rincón (de) Sabanilla,
  Puerto/Puente Carrillo).
- INEC, "Territorios indígenas" (Censo 2011, 2013), downloaded from the CEPAL mirror
  (celade.cepal.org/censosinfo/manuales/CR_TerritorioIndigena_2011.pdf, 2.9 MB, not kept in the
  repo): Cuadro 1 (communities of the 24 territories by distrito) and Cuadro 2 (indigenous population
  by territory) -> `sources/CRI/indigenous_territories_2011.csv`.
- Boundaries: geoBoundaries gbOpen CRI ADM3 (boundaryYear 2022, source INEC, CC BY 4.0, 492 distritos,
  names only) and ADM2 for cantón names. 472 distritos matched by (cantón, name) (8 with mis-encoded
  ñ such as "Pepas Blancas" by closest name; Monteverde, Puerto Jiménez, Río Cuarto now in new cantones by
  name). The 20 distritos created since 2011 (Quitirrisí, Jaris, La Amistad, San Lorenzo, Santa Rita,
  Santa Isabel, Matambú, Bahía Drake, Gutiérrez Braun, Caldera, Lagunillas, La Colonia, Reventazón …)
  joined to the 2011 distrito with the longest shared border in their cantón (`distritos_2022_to_2011.csv`).
  Output `data/raw/cri/bound/cri_distritos2011.parquet` (3.4 MB, simplified ~10 m); the 85 MB geojsons
  were deleted after use (`prep_boundaries.py` documents how to rebuild). SNIT/IGN not needed.

### 3.1 Method and national check

Mapping, white/mestizo split, Indigenous allocation, foreign-born and post-2011 growth: see
`sources/CRI/NOTES.md` (top section) and the adapter docstring. In short: blanco o mestizo split
47.3/52.7 white/mestizo nationally (LAPOP, as the old targets); the 24 territories' 35,630 indigenous
placed in their distritos; the other 68,513 fitted to the eight peoples' national totals by proximity;
385,899 foreign-born by country with origin mixes; growth overlay +110,008 (Nicaragua +79,440 =
UN DESA 2024 423,401 − 287,766 x 1.1953); second-generation overlay raises Venezuelans to 34,048.

| Group (% of dots) | Before (Tier 4) | After | Census 2011 / target |
|---|---|---|---|
| mix.mestizo_cri | 43.12 | 40.79 | 40.1 (target) |
| seu.white_cri | 31.93 | 32.24 | 36.0 incl. 2-pt immigrants; Europeans in all 39.2 vs LAPOP 38 |
| mix.mulato_cri | 6.31 | 6.01 | 6.72 incl. foreign-born |
| Nicaraguan-origin leaves | 6.71 | 8.68 | 423k DESA 2024 = 8.2% (+5% from resolve's spread of non-answers) |
| afd.afro_costa_rican | 1.07 | 1.07 | 1.05 |
| eight Indigenous peoples + other | 2.85 | 3.13 | 2.42 (+ Indigenous immigrants) |
| ind.bribri / cabecar / chorotega / ngabe | 0.43/0.40/0.32/0.25 | 0.48/0.41/0.36/0.28 | 0.42/0.39/0.27/0.22 |

White overlay: not triggered (European total ≥ 38%). Build info: 472 units, 345 with grid/census
ratio off >15% (2011 -> 2025 growth, expected), 5 people given the national mix, 51,430 dots.

### 3.2 Costa Rica city checks (census 2011 % -> dots %, before = old Tier 4 build)

| Distrito | Indigenous | Afro | Mulato | Nicaraguan (census: Nicaragua-born) |
|---|---|---|---|---|
| Limón (Limón) | 1.7 -> 1.9 (before 2.3) | 17.0 -> 18.7 (7.5) | 11.5 -> 11.0 (8.0) | 5.0 -> 6.6 (4.8) |
| Valle La Estrella (Limón) | 34.0 -> 35.1 (7.8) | 1.0 -> 1.3 (20.9) | 3.0 -> 2.7 | 4.4 -> 4.4 |
| Bratsi (Talamanca) | 63.0 -> 67.5 (25.5) | 1.3 -> 1.6 (13.3) | 3.3 -> 2.4 | 4.3 -> 3.2 |
| Telire (Talamanca) | 97.6 -> 98.8 (40.7) | 0.1 -> 0.0 | 0.1 -> 0.0 | 0.2 -> 0.0 (25.3) |
| Cahuita (Talamanca) | 14.7 -> 15.5 | 10.7 -> 8.0 (16.4) | 12.5 -> 7.5 | 10.5 -> 10.0 |
| Sixaola (Talamanca) | 32.2 -> 36.3 | 2.8 -> 3.3 | 6.6 -> 3.3 | 10.7 -> 11.0 |
| Chirripó (Turrialba) | 87.9 -> 87.3 (43.6) | 0 | 0.5 -> 0 | 0.2 -> 0 |
| Boruca (Buenos Aires) | 70.2 -> 80.0 (8.6) | 0.1 -> 0 | 0.6 -> 0 | 0.3 -> 0 |
| Pavas (San José) | 1.3 -> 2.4 | 1.0 -> 0.9 | 11.4 -> 9.8 | 12.0 -> 15.1 (1.2) |
| Uruca / La Carpio (San José) | 1.1 -> 1.8 | 1.2 -> 0.8 | 12.7 -> 7.5 | 30.3 -> 36.5 (1.7) |
| San Felipe (Alajuelita) | 1.2 -> 2.1 | 0.8 -> 1.0 | 12.4 -> 10.3 | 14.0 -> 16.1 |
| Los Chiles | 1.3 -> 3.4 | 1.1 -> 0.6 | 11.6 -> 7.9 | 31.2 -> 39.0 (6.1) |
| Nicoya | 9.8 -> 10.1 | 0.4 | 4.9 -> 5.1 | 1.7 -> 2.9 |

Peoples: Telire Bribri 85% / Cabécar 13%; Bratsi Bribri 42%, Cabécar 13%; Boruca Brunca 46%, Teribe 20%;
Buenos Aires Bribri 14% (Salitre, Cabagra), Cabécar 6% (Ujarrás), Ngäbe 4%. Mulato in Uruca and Los
Chiles drops because the foreign-born (many Nicaraguans) are taken out of mulato in proportion; their
Nicaraguan mix is mostly mestizo. Dot counts per distrito are small (35–670), so single-distrito shares
carry ±2–5 points of sampling noise.

## 4. Files changed

- `sources/JPN/adapter.py` (`census_table_csv`, CSV first), `sources/JPN/NOTES.md`, `sources/JPN/source.yaml`.
- New: `sources/CRI/adapter.py`, `prep_boundaries.py`, `country_iso3.csv`, `indigenous_territories_2011.csv`,
  `distritos_2022_to_2011.csv`, `source.yaml`; `sources/CRI/NOTES.md` rewritten (old Tier 4 notes kept as history).
- New: `taxonomy/overlays/growth_since_census_cri.csv`.
- Data (not committed): `data/raw/cri/bound/cri_distritos2011.parquet`; build outputs `data/dots/{CRI,JPN}.parquet`,
  `data/stats/{CRI,JPN}.json`, `data/interim/CRI/*`. Tiles and site not rebuilt (`pipeline.validate` not run).

## 5. Open issues

1. **CRI white/mestizo split** is national (no sub-national source); a LAPOP province split or the 2022
   census (if INEC publishes ethnicity) would refine it.
2. **CRI post-2011 migrants**: UN DESA 2024 is the only full stock by origin; INEC's 2022 census (61%
   coverage) and ENAHO were not used. Resolve spreads `unk.no_response` over immigrant leaves too
   (+5% Nicaraguans, ~22k).
3. **CRI Indigenous** split inside territories by community counts and outside by proximity seeds
   (judgement); 34,514 "other/no people" Indigenous stay `ind.other_isthmo_caribbean`. Foreign-born
   Indigenous (Panama Ngäbe) may be counted twice (once in the census indigenous %, once in the PAN
   mix; a few hundred people).
4. **CRI licence**: INEC allows reproduction for educational, non-profit use with attribution
   (`licence_risk: non_commercial`), consistent with the project licence but not with commercial reuse.
5. **JPN**: nothing new from the upload (same table). The finer gain (municipal split of "その他",
   e.g. Kurds in Kawaguchi) still needs ISA 25-12-t2 or the e-Stat API.
