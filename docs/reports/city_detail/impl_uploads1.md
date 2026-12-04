# City detail, uploads 1: South Korea (MOIS 2024), Morocco (RGPH 2024 communes), Portugal (census 2021 freguesias)

Date: 4 December 2026. Not committed by this agent (an earlier work-in-progress state of the three
adapters was committed by the parent in 05067a6). Every build and heavy test ran under
`flock /tmp/worlddots-build.lock`. The uploaded files were parsed only by scripts kept in the scratchpad
(`python3 -I`).

## 1. Summary

| Country | Before | After | Units | National check | City check | Build |
|---|---|---|---|---|---|---|
| KOR | Tier 4: homeland Korean plus the UN DESA stock spread over urban cells | **new adapter**: MOIS foreign residents 2024 by nationality, by 시군구 / 일반구 | 252 (일반구 where they exist), 시도 = rescale group | Korean 96.54% (was 97.93%); source foreign residents 4.99%, of which Joseonjok and Koryo-saram are shown as Korean | Ansan Danwon 9.3% non-Korean (Han 2.6, Uzbek 1.4); Gimhae Vietnamese 1.2% (source 1.06) | about 21 s, 516,988 dots |
| MAR | RGPH 2014 "languages used" by commune, scaled to 2024 national and regional rates | **RGPH 2024 Amazigh mother tongue by commune used directly**; 2014 used only to split Amazigh into varieties (and for Hassaniya), refitted to the 2024 regional variety rates | 1,504 communes plus 21 provincial pools (unchanged) | Amazigh 20.6% (mother tongue; was 24.8% by language used); every province equals the source | Casablanca 4.6 / 4.6; Agadir prefecture 52.9 / 53.2; Nador 64.0 / 64.0 (Riffian 59.6) | 22 s, 382,622 dots |
| PRT | Eurostat 1 km grid, born in PT / EU / elsewhere, NUTS 3 citizenship mix | **census 2021 nationality by freguesia (INE 0014632)** on CAOP 2025; naturalised estimated per NUTS 3; 2021-2025 newcomers from a new growth row set | 3,259 freguesias, municipality = rescale group | total and foreign equal the census; Portuguese 86.0% after growth (was 87.4%) | Santa Maria Maior South Asians 18.4% before overlays (source 19.0); Amadora Águas Livres Cape Verdean 8.5% (4.6% nationals plus naturalised) | 63 s, 114,297 dots |

**Core code.** The only core change is in `pipeline/overlay.py`: PRT is added to `POST_CENSUS_SKIP`, with a comment. It is generic: second_generation then stops topping up UKR/VEN/HKG to the UN DESA stock for PRT, because PRT's newcomers now come from `growth_since_census.csv`, and its UN DESA Venezuela-born are mostly Luso-Venezuelan returnees. `pipeline/build.py`, `resolve.py` and `origin.py` are untouched.

**Overlay tables.**
- `growth_since_census.csv`: 11 PRT rows added.
- `displacement/refugees_by_country_2026.csv`: PRT,UKR 62,355 removed. The file was edited at byte level so its CRLF line endings are unchanged.
- `displacement/refugees_by_country_2026_migrants.csv`: PRT,BRA 574,195 and PRT,IND 93,683 removed.

Without these removals the same stocks would be added twice: once as floors, once as growth.

## 2. South Korea

**Source.** MOIS 「지방자치단체 외국인주민 현황」 2024 (1 Nov 2024), from the KOSIS tables TX_11025_A001_A (status) and TX_11025_A002_A (42 nationality categories). These are the owner's uploads `01_…` and `02_…`.
- Total population 51,805,547.
- Foreign residents 2,583,626: non-citizens 2,042,744, naturalised 245,578 and children 295,304.
- The older upload `kosis_foreign_residents.xlsx` is national only and not used.

**Boundaries.** vuski/admdongkor 행정동 ver20241231, derived from SGIS (KOGL Type 1; the repository's corrections are CC BY 4.0).
- Dissolved to 시군구 / 일반구 and simplified to 20 m, cached in `data/raw/kor/fine/geo/sgg_ver20241231.parquet` (1.7 MB).
- SGIS's Sejong code 29 is remapped to KOSIS 27.
- The 35 MB geojson was deleted after dissolving. Its sha256 and URL are in `source.yaml`; re-download it only to rebuild the cache.

**Method (`sources/KOR/adapter.py`).**
- Each nationality takes its origin mix (`origin_mix(…, 'KOR')`, including the cited KOR diaspora overrides for Uzbek, Kazakh, Kyrgyz, Russian, US and Canadian nationals).
- Fixed mappings, as instructed:
  - 중국(한국계) → Korean
  - 러시아(한국계) → Korean
  - 중국 → Han
  - 대만 → Taiwan's build (Hokkien, Hakka, mainlanders)
  - 러시아 → Russia's mix with its Korean share removed
- Regional "기타" categories take stated judgement mixes (`ORIGIN_SETS`; listed in NOTES.md).
- **Assumption:** naturalised citizens and foreign residents' children take the unit's own non-citizen mix. Their basis is `modelled` and their confidence low.
- Korean is the residual. Masked values (`*`, under 5) are taken as 2.
- Each 시도 is a rescale group. Without it, Yeonsu-gu (Songdo) would lose 44%, because the 2025 grid has far fewer people there than the register.

**National (map, before → after).**

| Group | Before | After |
|---|---:|---:|
| Korean | 97.93% | 96.54% |
| Han | 250k | 313k |
| Vietnamese | 248k | 350k |
| Khmer | 38k | 82k |
| Thai | 70k | 79k |
| Uzbek | 38k | 67k |
| Mongol | 39k | 51k |
| Bamar | 20k | 46k |
| Russian | 15k | 37k |
| Bengali | 0 | 33k |
| Sinhalese | 13k | 31k |
| Nepali | 16k | 31k |
| Kazakh | 18k | 29k |

- Japanese stays at 44.5k. Of that, 14,755 is the MOFA minorities overlay on top of the register.
- Grid/register ratio per 시도 group, p5 to p95: 0.91 to 1.03.

**Places.** Source columns are % of population. Dots inside the dissolved polygons agree with the counts to within 0.1 point.

| Place | Source foreign residents | Source 중국 | Source 중국(한국계) | Map non-Korean | Map detail |
|---|---|---|---|---|---|
| Guro-gu | 12.72 | 1.44 | 8.21 | 2.5 | Han 1.8 |
| Yeongdeungpo-gu | 12.55 | 1.39 | 8.35 | 2.6 | Han 1.7 |
| Geumcheon-gu | 12.9 | | | 2.6 | |
| Ansan Danwon-gu | 21.6 | 2.17 | 8.76 (Uzbek nationals 1.84) | 9.3 | Han 2.6, Uzbek 1.4, Russian 0.6, Kazakh 0.4 |
| Hwaseong-si | 8.14 | | | 6.2 | Vietnamese 0.9 (source 0.78), Khmer 0.4, Thai 0.4 |
| Gimhae-si | 7.0 | | | 5.8 | Vietnamese 1.2 (source 1.06), Uzbek 0.5 |

The gap between foreign residents and non-Korean dots in Guro, Yeongdeungpo and Geumcheon is the Joseonjok, shown as Korean as instructed.

## 3. Morocco

**Source.** The owner's upload of RGPH 2024 "Langue maternelle" Amazigh % and Arabic % for 1,535 communes. The files have names only (Arabic and French), no codes and no province.

**Matching (`read_2024`).**
- The two files are paired by (Arabic, French) name. The 9 duplicate names are paired so that Amazigh + Arabic comes closest to 100%.
- Names are matched to the 2014 rows by a normalised French key. Repeated keys are assigned by the closest 2014 Amazigh share (the 2014 rows carry the province), then fuzzy matching at ratio ≥ 0.75, plus three renamed Tanger arrondissements.
- **Match rate: 1,533 of 1,533 rows with values.** Sebta and Melilia have no values.
- 2014 rows without a 2024 value:
  - Mechouar de Casablanca (2,592 people), which takes its 2014 share × the province ratio.
  - Four southern communes with no 2014 population.
- **Unmatched population: 2,592 (0.01%).**

**Method.**
- Amazigh = the 2024 commune share, as published.
- The varieties are split by the 2014 commune shares, falling back to province, region, then national shares.
- An IPF with each commune's Amazigh total fixed fits the split to the RGPH 2024 regional variety rates, in the 7 published region-variety pairs only. A "rest of country" target was tried and dropped: it pushed Tamazight in Al Hoceima to 4.8%.
- Hassaniya comes from 2014, scaled to 0.4%. Foreigners (0.4%) are placed by the "other mother tongue" share. Arabic is the rest.
- The adapter docstring was rewritten to match.

**National (before → after).**

| Group | Before (language used) | After (mother tongue) |
|---|---:|---:|
| Amazigh | 24.8% | 20.6% |
| Shilha | 14.20 | 12.44 |
| Central Atlas | 7.40 | 5.74 |
| Riffian | 3.20 | 2.45 |
| Sahrawi | 0.40 | 0.38 |
| Moroccan Arab | 74.40 | 78.60 |

`national_targets.csv` now drives only foreigners and Sahrawi.

**Places (map vs source 2024 Amazigh %).**
- Every province is exact.

| Place | Units | Map | Source | Notes |
|---|---:|---:|---:|---|
| Casablanca prefecture | 16 | 4.6 | 4.6 | 2.6 to 8.1 by arrondissement, r = 0.999 |
| Agadir prefecture | | 52.9 | 53.2 | |
| Marrakech | | 9.2 | 9.3 | |
| Rabat | | 4.5 | 4.6 | |
| Tanger | | 3.7 | 3.7 | |
| Nador province | | 64.0 | 64.0 | Riffian 59.6 |
| Al Hoceima province | | 54.7 | 54.8 | Riffian 45.5 |
| Driouch | | 11.3 | 11.3 | |

- Dots inside the commune polygons:

| Commune | Dots Amazigh | Source |
|---|---:|---:|
| Al Hoceima city | 64.8 | 64.8 |
| Nador city | 63.1 | 63.2 |
| Agadir city | 40.4 | 40.7 |
| Sidi Moumen | 3.7 | 3.7 |

- Variety split within Amazigh in the published regions matches the 2024 rates:

| Region | Split within Amazigh |
|---|---|
| Drâa-Tafilalet | Tachelhit 0.36 / Tamazight 0.64 |
| Béni Mellal-Khénifra | 0.34 / 0.65 |
| Souss-Massa | Tachelhit 0.98 |
| Oriental | Tarifit 0.78 |
| Tanger-Tétouan-Al Hoceima | Tarifit 0.78 |

## 4. Portugal

**Source.** INE indicator 0014632 (Censos 2021, geography 2025) by freguesia, the owner's upload. It covers T, PT and EST, 47 named countries, 5 "other" columns and stateless (APA). Its line breaks are literal `\n` text, which `read_freguesias` handles.

**Boundaries.** DGT CAOP 2025 (Continente, RAM and RAA gpkg), freguesias simplified to 10 m and kept in `data/raw/prt/fine/caop/freguesias_caop2025_s10m.parquet` (8.7 MB). The zips were deleted; their sha256 are in `source.yaml`. All 3,259 INE codes have a polygon.

**Method (`run()`; the grid adapter is kept as `run_grid()`).**
- Foreign nationals take their country mix (crosswalk `PT|C|ISO3` blocks). The "other" columns are split by the NUTS 3 citizenship table.
- **Naturalised (judgement):**
  - Per NUTS 3 and country, cob − ctz = Portuguese nationals born there.
  - The share (1 − PT_SHARE) takes the country's mix. PT_SHARE values:

| Birth country | PT_SHARE |
|---|---:|
| France, Switzerland, Luxembourg, Andorra | 1.0 |
| Rest of Western Europe | 0.95 |
| Mozambique | 0.9 |
| Angola | 0.75 |
| Brazil | 0.3 |
| Cape Verde, Guinea-Bissau | 0.1 |
| Others | see NOTES.md |

  - It is placed 80% by that country's nationals and 20% by all foreigners, capped at half of a freguesia's Portuguese nationals.
  - Result: 186,712 people.
- Portuguese is the residual.

**Bug found and fixed during validation.** The first build had Portuguese at 59%, with counts landing on the wrong freguesias. The residual was computed from label-aligned Series (the result of `Series.add` has a sorted index) and then paired by position with INE's own ordering. It now reindexes explicitly. Per-freguesia totals are now 0.93 to 1.07 of the census; the gap is small-row pooling. Group-level grid ratios are 1.095 to 1.107.

**Growth overlay (warranted).** The foreign stock rose from 542k (2021) to about 1.5M (2025).
- 11 rows, each = stock − census 2021 nationals × 1.1045, with total newcomers 786,733:

| Origin | Newcomers | Stock used |
|---|---:|---|
| BRA | 353,503 | INE 2025 |
| IND | 78,076 | INE 2025 |
| AGO | 57,494 | AIMA 2024 |
| UKR | 55,817 | AIMA 2024 |
| BGD | 46,618 | INE 2025 |
| NPL | 42,260 | INE 2025 |
| PAK | 36,987 | AIMA 2024 |
| CPV | 35,526 | AIMA 2024 |
| GNB | 30,355 | AIMA 2024 |
| STP | 29,040 | AIMA 2024 |
| GBR | 21,057 | AIMA 2024 |

- The AIMA 2024 figures were taken from PORDATA's release, because the AIMA PDF failed TLS verification and then returned 503. Verification was not disabled.
- Italy (AIMA 40,021) is excluded: many are Italo-Brazilians.
- Built: added 786,227, shortfall 0, regions 0.
- **No `growth_regions.csv` rows.** INE's JSON API answered 403 or timed out, and no district table by nationality was reachable.

**National (map, before = grid adapter).**

| Group | Before | After |
|---|---:|---:|
| Portuguese | 87.4% | 86.0% |
| Pardo Brazilians | 258k | 284k |
| White Brazilians | 159k | 174k |
| Cape Verdeans | 66k | 99k |
| Ukrainians | 57k | 88k |
| Bengali | 23k | 61k |
| Forros | 16k | 41k |
| Ovimbundu | 14k | 39k |
| English | 67k | 34k |
| Romanians | 38k | 15k |
| French | 30k | 16k |

English, Romanians and French fall because the grid adapter gave UK-, Romania- and France-born Portuguese the foreign mix.

**Places.** Values are source 2021 / map before overlays / map final, in %. "South Asian" = Bangladesh, Nepal, India and Pakistan nationals vs the `sas.*` groups.

| Freguesia | Foreign nationals (source) | South Asian | Bangladeshi vs Bengali | Cape Verdean | Brazilian | Final non-Portuguese |
|---|---|---|---|---|---|---|
| Arroios | 23.3 | 7.4 / 6.2 / 9.4 | 2.8 / 2.9 | 0.24 / 0.85 | 5.6 / 5.9 / 9.0 | 58.9 |
| Santa Maria Maior | 33.3 | 19.0 / 18.4 / 36.9 | 15.2 / 15.4 | 0.21 / 0.97 | 4.8 / 5.3 / 10.6 | 84.6 |
| Águas Livres (Amadora) | 13.9 | 1.0 / 0.9 / 1.0 | | 4.6 / 8.5 / 10.1 | 3.8 / 4.0 / 4.7 | 36.1 |
| Encosta do Sol (Amadora) | 11.9 | | | 1.8 / 3.6 / 4.2 | | |
| Venteira (Amadora) | 13.2 | | | 2.1 / 4.0 / 4.7 | | |
| São Teotónio (Odemira) | 44.7 | 31.6 / 22.6 / 45.3 | | | | 89.4 |

- Before overlays, the map follows the source closely.
- Cape Verdean includes naturalised Cape Verdeans, so it is about twice the nationals.
- Nepal nationals take Nepal's mix, so the South Asian total is below the nationals: some go to Magar, Tamang and other Tibeto-Burman groups.
- Dots inside the CAOP polygons agree with the counts:
  - Santa Maria Maior: Bengali 38.9%, Portuguese 20.4% (108 dots).
  - Águas Livres: Cape Verdean 10.8% (415 dots).

## 5. Licences

| Source | Terms |
|---|---|
| KOSIS (MOIS tables) | KOSIS terms of use: free use, including commercial, with the source shown (publisher, year, KOSIS URL) |
| SGIS / admdongkor | SGIS boundaries KOGL Type 1 (attribution); admdongkor's corrections CC BY 4.0 |
| HCP (Morocco) | Conditions générales d'utilisation v1.0: reuse if the data are not altered and the source is cited precisely; no open licence named. The 2024 files carry no URL. |
| INE Portugal | Statistical information usable under CC BY 4.0 with the source identified (INE code of ethics 2025; INE newsletter Jul 2026) |
| DGT CAOP 2025 | Free download; no licence named on the product page; DGT cited |
| PORDATA / INE press (growth stocks) | Figures cited with URLs in the CSV rows |

## 6. Files changed

- `sources/KOR/adapter.py` (new), `sources/KOR/NOTES.md` (new), `sources/KOR/source.yaml` (new).
- `sources/MAR/adapter.py`: `read_2024`, `compose`, new `run()` composition and the docstring. Also `sources/MAR/NOTES.md` (section appended) and `sources/MAR/source.yaml`.
- `sources/PRT/adapter.py`: freguesia `run()` (grid adapter kept as `run_grid()`) and the residual-alignment fix. Also `sources/PRT/NOTES.md` (section appended) and `sources/PRT/source.yaml`.
- `pipeline/overlay.py`: `POST_CENSUS_SKIP` += PRT.
- `taxonomy/overlays/growth_since_census.csv` (+11 PRT rows) and `taxonomy/overlays/displacement/refugees_by_country_2026*.csv` (−3 PRT rows).
- New raw data:
  - `data/raw/kor/fine/geo/` (parquet cache and sha256)
  - `data/raw/prt/fine/caop/` (parquet and sha256)
- Rebuilt outputs: `data/stats|interim|dots` for KOR, MAR and PRT. The site was not rebuilt; its data (17:59) predates these builds.

## 7. Open issues

1. **PRT growth concentrates in 2021 enclaves.** With no regional totals, 70% of each origin's newcomers follow its 2021 distribution:
   - Santa Maria Maior goes from 62% to 15% Portuguese (Bengali 41%).
   - São Teotónio goes to 11% Portuguese.
   - Regional totals (`growth_regions.csv`) from INE's legal-resident table by municipality would spread them. The overlay's 70/30 split was not changed.
2. **PRT naturalised and PT_SHARE are judgement.** About 188k of the 2021-2025 foreign increase (other nationalities) is unattributed, and Italy is excluded. Naturalisations since 2021 are not added back, so inflows are understated.
3. **KOR: Joseonjok and Koryo-saram are shown as Korean.** Seoul's Chinese-Korean districts therefore show little non-Korean presence: Guro 2.5% vs 12.7% foreign residents.
4. **KOR: children of mixed marriages** take the foreign parent's origin. The "기타" categories use judgement mixes.
5. **KOR Japanese.** The MOFA minorities row (44,500) still adds 14,755 on top of the MOIS Japanese nationals. Consider retiring it now that MOIS counts exist.
6. **MAR definition change.** Mother tongue (20.6%) instead of language used (24.8%):
   - Al Hoceima shows 7% Shilha, from the 2014 "Tachelhit" there (probably Senhaja).
   - Regions without published 2024 variety rates keep the 2014 split.
   - Regional Amazigh weighted by the grid differs from 2014-population-weighted figures (e.g. Guelmim-Oued Noun 61.3 vs 42.7).
7. **CAN (not mine, found in passing).** The second_generation overlay adds 191,879 refugee floors (UKR 104k, HTI 44k, NGA 29k from `refugees_by_country_2026.csv`). The growth overlay then adds UKR 186k, NGA 183k and HTI 80k from `growth_since_census.csv`, so these origins are likely double counted. The fix is the one used here for PRT: add CAN to `POST_CENSUS_SKIP` and drop its floor rows, after checking with Canada's owner.
