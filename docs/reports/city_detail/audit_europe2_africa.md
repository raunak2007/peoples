# City detail audit, part 2: rest of Europe and Africa

Date: 4 December 2026. Auditor: Claude. Owner's request: "uncoarsify everything", meaning realistic distributions inside cities and regions everywhere.

This audit continues `audit.md`, which covered most of Europe, and builds on `impl_a.md`, `impl_b.md` and `impl_bel.md`.

**Rules followed:**
- No code, overlay, crosswalk, `source.yaml` or taxonomy file was edited, and no build was run.
- Downloads went only into `data/raw/<iso3>/fine/` and `data/raw/eurostat_fine/`, never committed. They total **50 MB**; the disk had 4.2 GB free at the end.
- Scratch probes are in the session scratchpad and are not needed again.

**Methods referred to below (from `audit.md` section 2.1 and the implementation reports):**
- **A, replace.** The fine table becomes the counting unit.
- **B, finesplit.** Keep the coarse counts and split each category over the fine units with `pipeline.finesplit.disaggregate`. The fine polygons become units, with `rescale_group` set to the coarse unit.
- **R, refine_fine.** Keep the coarse units for counting, rescaling and overlays. After the overlays, place the dots inside each unit with `fine_labels` and `fine_counts` (`pipeline/build.py: refine_fine`, `pipeline/gridlabels.py`).
- **C, local mix.** For grid countries: a regional country mix replaces the national split of EU-born and non-EU-born.

R is preferred wherever fine units would be small or would not nest. The reason is that the second-generation overlay caps its additions at 60% per unit, and that cap binds in small units (ITA −8% for Han, BEL −2.4% for Dutch). R does not interact with overlays.

**Reachability from this machine (4 Dec 2026):**

| Answered | Blocked or did not answer |
|---|---|
| nepszamlalas2022.ksh.hu (JSON API) | www.ine.pt (TLS reset) |
| popis2022.stat.gov.rs and data.stat.gov.rs (they answer now; in the first audit they answered 403) | censos.ine.pt, tabulador.ine.pt, gisserver.ine.pt (HTTP 403) |
| podaci.dzs.hr, pxweb.stat.si | insse.ro |
| osp-rs.stat.gov.lt (SDMX API; osp.stat.gov.lt itself answers 403) | nsi.bg (Cloudflare 520) |
| statistics.gr, data.ssb.no | nso.gov.mt (403); its iris databrowser loads, but no API was found |
| services-eu1.arcgis.com, kartta.hsy.fi | api.dataforsyningen.dk (needs a token) |
| onderzoek.amsterdam.nl, ec.europa.eu/eurostat | data.graz.gv.at (redirects to data.gv.at; the old file links are dead) |
| the Stats SA dissemination API (census.statssa.gov.za) | www.statssa.gov.za and superweb (Incapsula bot wall) |
| statsbank.statsghana.gov.gh (PxWeb) | knbs.or.ke |
| ess.gov.et, ubos.org, zamstats.gov.zm, nsa.org.na, hcp.ma | ansd.sn, ins.ci, ine.gov.mz |
| resultats2024.rgphapps.ma (Superset) | |

---

## 1. Summary

### 1.1 Summary table

Effort: S ≤ 1 day, M 2–4 days, L ≥ 1 week. "Downloaded" means fetched for this audit into `data/raw/<iso3>/fine/`. D is the index of dissimilarity across the fine units, computed from the source tables (method as in `audit.md` section 1.3). Inside each current unit, the map has D = 0 for every group.

| Rank | Country | Now (source.yaml) | Finest public table found | Fine units | Origin detail | Data | Approach | Effort | Value |
|---|---|---|---|---|---|---|---|---|---|
| 1 | HUN | county + Budapest, from 106 constituencies; GREG model inside counties | KSH Census 2022 database, dataflow WBS003 "Population data by settlement" | 3,155 settlements + Budapest's 23 districts (median 772 people) | 13 domestic nationalities + Hungarian + other + no answer (belonging, first ethnicity, mother tongue incl. Romani / Boyash, language with family); citizenship EU / non-EU | **downloaded** | A | S–M | **high** (Roma D 0.51, Slovaks 0.65, Germans 0.42 across settlements) |
| 2 | LTU | national targets (model) | Statistics Lithuania census 2021, via the SDMX API and the LT-Data ArcGIS layers | 60 municipalities × 7 groups; 115 Vilnius-county elderships × 7 groups; 103 towns × 7 groups; all 558 elderships Lithuanian / other (with polygons); 1 km grid Lithuanian / other + 8 birth-country groups | Lithuanian, Polish, Russian, Belarusian, Ukrainian, other, not stated (60 ethnicities nationally) | **downloaded** (with polygons) | new adapter, A + B | M | **high** (Poles in Vilnius elderships 7–26%, D 0.18; Šalčininkai 87% non-Lithuanian) |
| 3 | GHA | DHS 2022, 87 units (ADM2 or rest of region) | GSS PHC 2021 StatsBank: ethnic_table, nationality_table, GHLang_table | 261 districts + sub-metros (295 area rows); 260 geoBoundaries ADM2 polygons in hand | 9 major ethnic groups; 20 nationalities; 12 Ghanaian languages of literacy | **downloaded** | new census adapter, A (DHS kept for sub-groups) | M | **high** (30.8 M people; Greater Accra Ga-Dangme 8–93% by district, D 0.33; Northern Mole-Dagbani D 0.61) |
| 4 | DNK | kommune; Copenhagen 400 roder | KMSTA001 sogn × herkomst (in hand) + **DAGI sogne polygons** (new, ArcGIS mirror of Datafordeler) | 2,097 parishes | Danish / Western, non-Western × immigrant, descendant | **polygons downloaded**, table in hand | B (or R) for every kommune | S | medium-high (non-Western share by parish: Aarhus 1.9–56.9%, D 0.38; Odense 2.1–61.7%, D 0.31; Aalborg D 0.29) |
| 5 | NLD | PC4 (4,067) × 13 herkomst categories | CBS KWB 2026 buurten (in hand); **Amsterdam BBGA** migration background by buurt (new); Den Haag, Rotterdam, Utrecht Swing portals (not fetched) | 14,311 buurten; Amsterdam 518 buurten | NL / Europe / outside Europe (× born NL or abroad); Amsterdam: Moroccan, Turkish, Surinamese, other Africa, other Asia, other America+Oceania, Europe | buurten in hand; BBGA **downloaded** | R (plan in section 2) | S–M | medium (Amsterdam Moroccan 0–39% by buurt, D 0.40; Turkish D 0.36; Surinamese D 0.33) |
| 6 | Eurostat NUTS 3 (all EU/EFTA) | — | Eurostat `cens_21cob_r3` (country of birth) and `cens_21ctz_r3` (citizenship), 2021 census, about 225 countries per NUTS 3 | 1,165 NUTS 3 (PT 26, EL 53, AT 36, Wallonia 17, MT 3) | ~225 countries | **downloaded** (3 MB, all countries, total age and sex) | C for grid countries: regional mix instead of national | S each | medium (the Liège arrondissement has 22k Italian-born and 16k Moroccan-born; Lisbon AML 125k Brazil-born, 84k Angola-born, 46k Cape Verde-born) |
| 7 | GRC | Tier 4 model (no source directory) | Eurostat 1 km grid (in hand); ELSTAT census 2021 table A02, citizenship (~150 countries) by region and regional unit; Eurostat NUTS 3 | 141k cells; 53 NUTS 3 / ~74 regional units | Greece / EU / non-EU per cell; country by regional unit | grid in hand; A02 **downloaded** | new grid adapter + C | S–M | medium-high |
| 8 | SRB | national targets (model) | RZS Census 2022 Excel table 1, "Population by ethnicity and sex, by municipalities and cities"; table 7, mother tongue | ~170 municipalities and cities, incl. Belgrade's 17 and Niš's 5 city municipalities (GISCO LAU RS 168 polygons) | 24 ethnicities + regional affiliation, undeclared, unknown | **downloaded** | new adapter, A | M | medium (Vojvodina Hungarians and Slovaks, Sandžak Bosniaks, Preševo Albanians, Roma; Belgrade low) |
| 9 | HRV | national targets (model) | DZS Census 2021 "po gradovima/općinama": table 1 ethnicity, 3 citizenship, 4 mother tongue | 556 towns and municipalities (GISCO LAU HR 556) | ~25 ethnicities | **downloaded** (18 MB xlsx, plus settlement totals 3 MB) | new adapter, A | M | medium (Serbs in Vukovar, Knin, Lika, Banovina) |
| 10 | NOR | kommune; Oslo bydeler | SSB 11366 citizenship by bydel (Bergen 8, Trondheim 4, Stavanger 9 + "unknown bydel") | 21 bydeler | 264 citizenships | **downloaded** | B (like Oslo; polygons from grunnkretser + KLASS) | S–M | medium |
| 11 | FIN | kunta; Helsinki 147 osa-alueet | Aluesarjat 004p (in hand) + **HSY seutukartta pienalueet / tilastoalueet 2021** polygons (new) | Espoo, Vantaa, Kauniainen: ~250 areas | Finnish+Sámi / Swedish / other mother tongue | **polygons downloaded** | B (like Helsinki) | S | medium |
| 12 | MAR | national targets | HCP RGPH 2024 results dashboard (Apache Superset), dataset "TAB_VF_LANGUES_MATERNELLES": mother tongue Arabic / Amazigh share by region → province → commune, by sex and urban/rural | ~1,500 communes | Arabic vs Amazigh mother tongue (no Tachelhit / Tamazight / Tarifit split seen) | **not downloaded** (see section 3.12) | new adapter, A (shares × commune population) | M | high for Morocco (Amazigh 24.8% nationally, strongly regional) |
| 13 | AUT | 1 km grid; Vienna Zählbezirke mix | Eurostat NUTS 3 country of birth (36 NUTS 3); Graz/Linz city tables not reachable | 36 | ~225 countries | downloaded (Eurostat) | C (replace the "rest of Austria" mix) | S | low-medium |
| 14 | PRT | 1 km grid + national mix | INE (freguesia nationality, BGRI) **still blocked** (TLS reset / 403, including INE's own ArcGIS server); fallback is Eurostat NUTS 3 | 26 NUTS 3 | ~225 countries | downloaded (Eurostat) | C | S | medium-low |
| 15 | BEL Wallonia | 1 km grid + one Walloon mix | nothing below the commune reachable (Statbel captcha; WalStat commune-level Belgian / EU / non-EU only); Eurostat NUTS 3 = 17 Walloon arrondissements | 17 | ~225 countries | downloaded (Eurostat) | C (Walloon rows in the IPF) | S | medium-low |
| 16 | SVN | national targets (model) | SiStat 05E4030S, foreign-born by municipality (2011–2021) | 212 municipalities (GISCO LAU SI 212) | born in ex-Yugoslavia / EU / other Europe / other | **downloaded** | new adapter (+ Eurostat NUTS 3 country split) | S | low-medium |
| 17 | ZAF | Census 2011 wards (4,392), Wazimap | Census 2022 by **municipality** (Stats SA dissemination API: population group 2022 and 2011); 2022 language and sub-municipal data not published; 2011 sub-places on census2011.adrianfrith.com | 213 municipalities (2022); ~22k sub-places (2011) | 5 population groups (2022) | 2022 municipal table **downloaded** | B: 2022 municipal totals, 2011 ward split | S | medium-low (time refresh, not finer) |
| 18 | POL | powiat | GUS NSP 2021 TABL. 5 gminy (in hand); nothing by Warsaw dzielnica | 2,477 gminy | national-ethnic identifications | in hand | A | S | low (cities), medium (Silesia, Opole, Podlasie) |
| — | ROU | UAT (3,181) | RPL 2021 Tabel 2.02 by UAT is the finest; no Bucharest sector table exists among the 40 published tables | — | — | in hand | none | — | none available |
| — | BGR | municipality | NSI unreachable (Cloudflare 520); census2021.bg has no tables | — | — | — | none now | — | low-medium if NSI settlement tables appear |
| — | MLT | national targets | NSO 403; Eurostat grid (408 cells) + NUTS 3 (3) | — | birthplace | grid in hand | grid adapter like AUT | S | low |
| — | IRL, GBR, FRA, SWE, SVK | Small Area / OA / IRIS / DeSO / municipal district | already fine | — | — | — | none | — | done |
| — | KEN, NGA, UGA, TZA, COD, CMR, EGY, DZA | DHS units or national targets | no sub-national census ethnicity published (details in section 4) | — | — | — | keep | — | — |
| — | ETH | 2007 zones | woreda ethnicity not published; ess.gov.et now answers, but the missing Tigray 2007 report was not found there | — | — | — | keep | — | — |
| — | SEN, CIV, MOZ, ZMB, NAM | DHS units | host unreachable (SEN, CIV, MOZ) or no table found (ZMB, NAM) | — | — | — | retry | — | unknown |

### 1.2 What the gain looks like (source tables, D across fine units inside the current unit)

| Area (fine units) | Group | Share range | D |
|---|---|---|---|
| Hungary, all settlements + Budapest districts (3,177) | Roma / Germans / Slovaks / Romanians | | 0.51 / 0.42 / 0.65 / 0.38 |
| Budapest (23 districts) | Roma (belonging) | 0.3–2.4% (city 0.8%) | 0.22 |
| Vilnius city (21 elderships) | Poles / Russians / Belarusians | 7.3–26.4% / 5.3–13.8% / 0.8–6.9% | 0.18 / 0.13 / 0.18 |
| Greater Accra (34 districts and sub-metros) | Ga-Dangme / Ewe / Akan / Mole-Dagbani | 8–93% / 4–32% / 2–62% / 0.3–28% | 0.33 / 0.19 / 0.22 / 0.23 |
| Ashanti (48) | Mole-Dagbani / Ewe | 2–37% / 0.4–25% | 0.26 / 0.30 |
| Northern Region (18) | Mole-Dagbani | 1–97% | 0.61 |
| Aarhus (50 parishes ≥ 500) | non-Western immigrants + descendants | 1.9–56.9% | 0.38 |
| Odense (33) | same | 2.1–61.7% | 0.31 |
| Amsterdam (buurten ≥ 500) | Moroccan / Turkish / Surinamese / other African background | 0–39% / 0.4–30% / 0–44% / 0.5–41% | 0.40 / 0.36 / 0.33 / 0.26 |

---

## 2. The Netherlands: implementation plan (buurt data in hand)

**Now.** CBS 85640NED herkomstland by PC4 (4,070 areas, 13 categories) and 85458NED by gemeente (~50 named countries), using two-level remainders. Units are PC4 polygons with `rescale_group` = gemeente. Amsterdam PC4s hold 5–25k people.

**Fine data in hand:**
- `data/raw/nld/city/kwb2026_page{1,2}.json`: CBS 86358NED, all levels. Per buurt:
  - `AantalInwoners_5`;
  - herkomst Nederland `_18`, Europa excl. NL `_19`, buiten Europa `_20`;
  - born in NL: `_21`–`_23`; born abroad: `_24`, `_25`.
  - Values are rounded to 5. 14,311 buurten are populated (median 775).
- `data/raw/nld/city/buurten2026/p*.json.gz`: PDOK buurt polygons 2026.
- `data/raw/nld/pc4/pc6hnr20260801_gwb.zip`: address (PC6 + house number) → buurt key. It gives exact PC4 × buurt address counts, used for checks.
- **New:** `data/raw/nld/fine/ams_bbga_bevmig_2024_2026.csv.gz`.
  - Source: Amsterdam O&S, Basisbestand Gebieden Amsterdam, https://onderzoek.amsterdam.nl/statistieken/api/data/bbga/bbga.csv (137 MB; streamed and filtered to `BEVMIG*` + `BEVTOTAAL`, 2024–2026).
  - Groups: Moroccan, Turkish, Surinamese, other Africa, other Asia, other America & Oceania, Europe, none, unknown.
  - Units: Amsterdam buurten, wijken, gebieden and stadsdelen. 518 of its 544 buurt codes match CBS `BU0363xxxx` (2026).
  - Metadata: `ams_bbga_metadata.csv`.

**Classification trap.** In CBS's herkomstland classification, **Turkey, the Caucasus and Central Asia count as Asia ("buiten Europa")**. This is the description of `H007933` in `cbs_85640NED_herkomstland.json`. `taxonomy/country_groups.csv` puts Turkey in Europe. So the k(c) mapping must take each country's continent from CBS's own herkomstland grouping, not from `country_groups.csv`.

**Approach: R (refine_fine), not finesplit.**
- PC4 and buurt boundaries do not nest. refine_fine already treats each (PC4, buurt) pair of WorldPop cells as a sub-unit. It shares a buurt's weight between PC4s by grid population (`frac`), so no polygon overlay is needed.
- Overlays keep running on PC4 units, so the 60% second-generation cap is not affected. Buurten of a few hundred people would make it bind, as it did for sections in ITA and sectors in BEL.

**Steps (all in `sources/NLD/adapter.py`; no core change):**
1. **`fine_labels`.** Label each WorldPop cell with the buurt its centre falls in. Use `gpd.sjoin` of cell centres on 14.9k polygons, the same pattern as cell labelling in the other adapters. Cells outside every buurt get 0.
2. **Fine categories.** k ∈ {NL, EUR, NONEUR}. Optionally split each into born in NL / born abroad (5 categories: `_21`, `_22`, `_23`, `_24`, `_25`). 85640NED has a Geboorteland dimension, but the downloaded extract holds only its total (T001638). So stay with the three categories unless 85640NED is re-fetched with the Geboorteland split.
3. **`fine_counts`** (sub = buurt id, group_id = leaf). w[b, g] = Σ_k F[b, k] · s(g | k, gemeente(b)), where s is the leaf's share among the gemeente's people of category k. Compute s from the adapter's own PC4 counts after the crosswalk, each herkomstland source category mapped to k by CBS's continent. refine_fine normalises per (PC4, leaf), so w only needs to be right in relative terms.
4. **Amsterdam (gemeente 0363).** Replace k with the BBGA groups:
   - MAR → Moroccan;
   - TUR → Turkish;
   - SUR (all SUR leaves: Hindustani, Creole, Javanese, Maroon) → Surinamese;
   - other Africa, other Asia (including Indonesia), other America & Oceania (including the Dutch Caribbean);
   - Europe;
   - NL → "geen migratieachtergrond".

   BBGA's migration background (person or parents) and CBS herkomstland (own birth country, else the parents') both include the second generation, so the two are consistent.
5. **Den Haag, Rotterdam, Utrecht (follow-up).** All three run Swing viewer 7 (denhaag.incijfers.nl, onderzoek010.nl, utrecht.incijfers.nl; workspaces found). `sources/BEL/fetch_city.py:Swing` works against them unchanged. The herkomst-by-buurt variable codes still have to be looked up in each viewer. Treat them like Amsterdam once fetched.
6. **Overlay-added groups** (second generation, Frisians, Indo) need nothing extra. refine_fine fills each sub-unit up to its fine-table population share.

**Checks:**
- PC4 and national totals are unchanged by construction.
- Amsterdam: D across buurten from counts after overlays should approach the BBGA values (Moroccan 0.40, Turkish 0.36, Surinamese 0.33). Before the change it is the PC4-level D.
- `pc6hnr` gives PC4 × buurt address shares to compare with `frac`.

**Cost.** Effort S–M (1–2 days). Memory is small: the Dutch WorldPop cells, plus about 14k × ~150 leaves of weights. Value medium: PC4 is already fairly fine, and the national categories are coarse; Amsterdam (and later the other three cities) gets the named groups.

---

## 3. Europe, country sections

### 3.1 Hungary (rank 1)

- **Source.** KSH Népszámlálás 2022 database. The single-page app at https://nepszamlalas2022.ksh.hu/adatbazis/ calls an open JSON API, now documented here:
  - `GET /api/version` → `{"version":"V67"}`;
  - `GET /api/index/V67/en` → list of 45 dataflows;
  - `GET /api/structure/<flow>/V67` → SDMX-JSON structure with codelists;
  - `GET /api/dataflows/<flow>/V67/d/<DIM>:<v1>+<v2>,<DIM>,…` → JSON rows `{OBS_VALUE, OBS_STATUS, dims}`. A dimension given without values means all values. If the filter string is longer than 1,400 characters, the app switches to the bitmask form `/s/…`.
  - Flow **WBS003**, "Population data by settlement": TIME_PERIOD (2022, 2011, 2001) × TERUL_GEO5 (3,405 codes: country, counties, 197 járás/districts, 3,155 settlements, Budapest's 23 districts with codes 001–023 and their settlement codes, e.g. 09566 for district I) × TEL_SZ_ADAT (149 variables).
  - Variables include sex (M, F), citizenship (NAT, FOR, EU_FOR, NEU) and four ethnicity blocks for all 13 domestic nationalities + Hungarian + other + no answer:
    - BEG_*: belonging, all questions;
    - EG_*: ethnic group;
    - MT_*: mother tongue, incl. MT_GIR Romani and MT_GIB Boyash;
    - FMF_*: language spoken with family.
- **Downloaded:**
  - `data/raw/hun/fine/ksh_nsz2022_settlement_ethnic.csv.gz`: 2022, all 3,403 geographies, 54 variables, wide, with name and parent code; T = M + F.
  - `ksh_WBS003_structure_V67.json.gz`.
- **Licence and year.** KSH, free reuse with source attribution. Census day 1 Oct 2022.
- **Checks.** Settlements + Budapest districts total 9,603,617, matching the census. Roma (BEG_GI) 419,273; Germans 284,307; Slovaks 58,814; Romanians 54,055.
- **Suppression.** `OBS_STATUS = Q` marks confidential cells: 25k cells, 12% of the Roma cells, mostly tiny settlements. Recover them as járás row minus published settlements (the járás rows are in the same file), spread over the suppressed settlements by population.
- **Boundaries (in hand).**
  - GISCO LAU 2024: 3,155 HU settlements, `GISCO_ID = "HU_" + KSH code`, in `data/raw/nor/LAU_RG_01M_2024_4326.gpkg`; the same file sits under DNK and FIN.
  - Budapest is one LAU there (HU_13578). Replace it by the 23 "kerület" features of `data/raw/hun/geoBoundaries-HUN-ADM2.geojson`; match the Roman numeral to the district code.
- **Approach: A.**
  - Units: settlements + Budapest districts, with `rescale_group` = járás or county.
  - Counts: minorities = BEG_x; no answer = BEG_NA; Hungarian = T − Σ minorities − BEG_NA. This keeps the adapter's current rule (dual identities count as the minority).
  - The GREG homeland placement inside counties (D-020) is no longer needed for HUN.
  - MT_GIR / MT_GIB could split Roma into Romani-speaking and Boyash (Beash) if the taxonomy has leaves for them.
- **Effort and value.** Effort S–M. Value high: Roma geography (Borsod, Szabolcs, Baranya villages and urban districts), Swabian villages (Baranya, Tolna, Buda hills), Slovaks (Pilis, Békés), Romanians (Méhkerék), Croats and Serbs, Budapest VIII.

### 3.2 Lithuania (rank 2)

- **Now.** National targets only; the homeland model places everyone.
- **Sources, all census 2021 (1 Jan 2021):**
  - **SDMX API** `https://osp-rs.stat.gov.lt/rest_xml/data/<flow>`; structures under `/rest_xml/datastructure/LSD/<DSD>?references=children`.
    - `S3R778_GBS010301`: municipality (60) × ethnicity (LT, PL, RU, BY, UA, OTH, not stated) × age × sex.
    - `S3R778_GBS010504`: Vilnius county elderships (115: Vilnius city's 21 seniūnijos, Vilnius, Šalčininkai, Trakai, Švenčionys, Širvintos, Elektrėnai, Ukmergė districts) × the 7 groups.
    - `S3R778_GBS010507`: 103 towns × the 7 groups.
    - `S3R778_GBS010503`: 60 ethnicities nationally.
  - **LT-Data ArcGIS layers** (State Data Agency), `services-eu1.arcgis.com/rHAjZpbf6qHK8UCL`:
    - `CENSUS2021_SEN_GYV_SAV`: **558 elderships / towns with polygons**. Fields: POP; NAC_LT and NAC_OTH (Lithuanian / other ethnicity; Šalčininkai eldership 87% other); 8 birth-country groups (LTU, post-Soviet Asia, EU, BLR, RUS, UKR, Baltic, other).
    - `CENSUS2021_GRID1000`: 34,664 km cells with the same fields. Small values appear to be published as 9, so the sums exceed the totals: treat these as placement weights only.
    - The 100 m, 250 m and 500 m grids carry POP only.
- **Downloaded** to `data/raw/ltu/fine/`:
  - `osp_S3R778_GBS0103/0503/0504/0507*.csv`;
  - `census2021_seniunijos_nac_bcountry.gpkg` (558 polygons, total 2,810,768);
  - `census2021_grid1km_nac_bcountry.csv.gz`.
- **Licence.** Statistics Lithuania open data (CC BY 4.0). Confirm the licence of the LT-Data layers on their item pages.
- **Approach: new adapter.**
  - Counts: municipality × 7 groups.
  - In Vilnius county, replace the municipality rows by the 115 eldership rows (A).
  - Elsewhere, split each municipality over its elderships by NAC_LT / NAC_OTH (B: Lithuanian → NAC_LT; the other groups → NAC_OTH).
  - Split "other" by the national 60-ethnicity table.
  - Optional: R by the 1 km grid inside elderships.
  - The register-based 2025 targets now in `national_targets.csv` (Ukrainian and Belarusian arrivals) could stay as a national overlay.
- **Effort and value.** Effort M. Value high: the Polish belt around Vilnius, Russians in Visaginas and Klaipėda, the internal pattern of Vilnius.

### 3.3 Denmark: every kommune by parish (rank 4)

- **Data.**
  - KMSTA001 (sogn × herkomst, 2026) is already in `data/raw/dnk/city/`. Parishes were blocked only by the Dataforsyningen token.
  - **New:** `data/raw/dnk/fine/dagi_sogne_2026.gpkg`. 2,097 parishes with `sognekode` and `navn`, 43,052 km², from the ArcGIS mirror `services-eu1.arcgis.com/ralETAUbDxi38gnU/.../dagi_sogneinddeling/FeatureServer/36`. It is published by GeoInfo, "data sourced from datafordeler.dk"; DAGI is free Danish public data, with attribution.
  - 2.5% of the polygons are invalid: apply `make_valid`.
- **Approach.** B with `disaggregate`, as for Copenhagen: DST Western / non-Western × immigrant / descendant. Keep Copenhagen's 400 roder, or use its 57 parishes for consistency.
- **Effort and value.** Effort S. Value medium-high: Gellerup and Bispehaven in Aarhus, Vollsmose in Odense, Aalborg Øst, Ishøj, Albertslund.

### 3.4 Netherlands (rank 5)

See section 2.

### 3.5 Eurostat NUTS 3 country of birth and citizenship (rank 6; generic C)

- **Data.** `data/raw/eurostat_fine/cens_21cob_r3_T_TOTAL.csv.gz` and `cens_21ctz_r3_T_TOTAL.csv.gz`.
  - Source: the Eurostat SDMX API, filter `A..T.TOTAL.NR.` (all ages, both sexes).
  - 2021 census, all EU/EFTA NUTS 0–3, about 225 birth countries or citizenships plus continental remainders.
  - Licence: Eurostat, CC BY 4.0.
- **Use.** For grid adapters (AUT outside Vienna, PRT, MLT, and GRC once built), split each NUTS 3's EU-born and non-EU-born by that NUTS 3's own country list instead of the national one. This is the AUT Vienna pattern from `impl_a.md` 2.8, applied per NUTS 3.
- **Belgium.** Wallonia's 17 arrondissements (BE3xx) can replace the single "Wallonia" row in the BEL IPF.
- **Portugal.** This is now the only reachable Portuguese table with origin detail: Lisbon AML vs Setúbal vs Algarve, Brazilians vs Cape Verdeans vs South Asians.
- **Effort and value.** Effort S per country once a small helper reads the file. Value medium.

### 3.6 Greece (rank 7)

- **Now.** No adapter (Tier 4).
- **Data.**
  - The Eurostat grid is in `data/raw/grc/`.
  - **New:** ELSTAT census 2021 table A02, "Resident population by sex and citizenship". It covers the country, regions and regional units (geographic levels 0–3), with about 150 citizenships. Saved as `data/raw/grc/fine/A1602_SAM03_TB_DC_00_2021_A02_F_BI.xlsx` (59 KB). Source page: https://www.statistics.gr/en/2021-census-res-pop-results. Licence: ELSTAT reuse with attribution.
  - No municipal citizenship table was found.
- **Approach.** The grid adapter as planned in `audit.md` 3.11, with the regional-unit citizenship mix (A02), or the Eurostat NUTS 3 birth-country mix, in place of a national split.
- **Effort and value.** Effort S–M. Value medium-high.

### 3.7 Serbia (rank 8)

- **Source.** RZS, Попис 2022, Excel tables at https://popis2022.stat.gov.rs/sr-Cyrl/popisni-podaci-eksel-tabele/:
  - `/media/31324/1_stanovnistvo-prema-nacionalnoj-pripadnosti-i-polu.xlsx`: ethnicity × sex by municipality and city, with urban / other splits. It has 1,743 rows; the rows with С = both sexes are the counts.
  - `/media/31330/7_…maternjem-jeziku.xls`: mother tongue.
  - `/media/31319/0_…naselja.xlsx`: total population by settlement, without ethnicity.
- **Downloaded** to `data/raw/srb/fine/`.
- **Not found.** No settlement-level ethnicity table. The 2011 "по насељима" book has no 2022 equivalent among the Excel tables. The dissemination DB (data.stat.gov.rs) has no API that could be found.
- **Boundaries.** GISCO LAU RS (168, in hand) includes Belgrade's and Niš's city municipalities.
- **Approach.** New adapter, A at municipality level, with settlement totals as R weights if settlement polygons are obtained (none in hand).
- **Licence.** RZS, free use with citation.
- **Effort and value.** Effort M. Value medium.

### 3.8 Croatia (rank 9)

- **Source.** DZS Census 2021, https://dzs.gov.hr/u-fokusu/popis-2021/88:
  - `popis_2021-stanovnistvo_po_gradovima_opcinama.xlsx`: 556 towns and municipalities. Table 1 ethnicity, table 3 citizenship, table 4 mother tongue, table 17 place of birth.
  - `popis_2021-stanovnistvo_po_naseljima.xlsx`: about 6,700 settlements and Zagreb's 17 districts, age and sex only.
- **Downloaded** to `data/raw/hrv/fine/` (21 MB).
- **Licence.** Free use with source attribution, as stated in the file.
- **Boundaries.** GISCO LAU HR 556. The Eurostat grid (birthplace) can serve as R weights.
- **Approach.** New adapter, A.
- **Effort and value.** Effort M. Value medium.

### 3.9 Norway outside Oslo (rank 10)

- **Source.** SSB table 11366, "Befolkning, etter region, statsborgerskap": bydeler of Oslo, Bergen (8), Trondheim (4) and Stavanger (9), 2016–2026, 264 citizenships. Licence NLOD / CC BY 4.0.
- **Downloaded:** `data/raw/nor/fine/ssb11366_bydel_statsborgerskap_latest.csv` (Bergen, Trondheim, Stavanger; 2026).
- **Approach.** B. Split each kommune's landbakgrunn counts over its bydeler by the same country's citizens. Countries with few non-naturalised citizens fall back to world region or to total population (the disaggregate chain).
- **Boundaries.** Grunnkretser dissolved by KLASS bydel, as for Oslo (`impl_a.md` 2.4).
- **Elsewhere.** The other kommuner can use the Eurostat grid B fallback.
- **Effort and value.** Effort S–M. Value medium.

### 3.10 Finland outside Helsinki (rank 11)

- **Data.**
  - **New:** `data/raw/fin/fine/hsy_seutukartta_pien_2021.geojson` (824 small areas) and `…_tila_2021.geojson` (336 statistical areas), 14 municipalities, from HSY WFS `taustakartat_ja_aluejaot:seutukartta_*_2021`. Licence CC BY 4.0.
  - The `kokotun` codes match the 10-digit Aluesarjat 004p codes (e.g. 0491011000).
  - 004p, already in hand, covers Espoo, Vantaa and Kauniainen.
- **Approach.** B, as for Helsinki.
- **Elsewhere.** Tampere and Turku have no reachable source; use the Eurostat grid fallback.
- **Effort and value.** Effort S. Value medium.

### 3.11 Austria outside Vienna (rank 13)

The Graz open-data files (`data.graz.gv.at/.../05_bev_bez_STB_Land.csv`, "Bevölkerung nach Bezirk und Staatsangehörigkeit") are still listed on data.gv.at, but the host now redirects to data.gv.at. Linz publishes nothing by nationality. Statistik Austria's OGD population tables have no nationality at Gemeinde level. Use the Eurostat NUTS 3 mix (C).

### 3.12 Morocco (rank 12; data access open)

- **Source.** HCP's public RGPH 2024 results dashboard, https://resultats2024.rgphapps.ma/ (Apache Superset).
  - Chart 675, "LANGUES_MATERNELLES_PIVOT_TABLE_VF", reads dataset 109, `TAB_VF_LANGUES_MATERNELLES_CHECKED`.
  - It gives the share of people whose mother tongue is Arabic or Amazigh, by region → province → commune, × sex × urban/rural.
  - The dashboard's own chart request (`GET /api/v1/chart/675/data/`) returns its first 10,000 rows.
- **Not downloaded.**
  - The full export would need a custom query to the dashboard's API. The permission classifier denied that query in this session as unauthorised access, so it was not attempted again.
  - The owner can export the table from the dashboard in a browser (the Superset table's CSV download), or ask HCP.
  - Commune polygons: HCP or OCHA COD-AB (not checked).
- **Approach.** New adapter: commune population × Amazigh share. The Amazigh share splits into Tachelhit / Tamazight / Tarifit by region, using the national language-use shares already in `national_targets.csv`.
- **Effort and value.** Effort M. Value high for Morocco.

### 3.13 Slovenia, Poland, Romania, Bulgaria, Malta, Wallonia, Portugal

- **SVN.** `data/raw/svn/fine/sistat_05E4030S_foreignborn_municipalities.csv`: foreign-born by four origin groups, 212 municipalities, 2011–2021. The file is windows-1250. Licence: SURS, free reuse with attribution. Slovenia has not counted ethnicity since 2002. Approach: a new municipal adapter, with the Eurostat NUTS 3 country split.
- **POL.** As in `audit.md` 3.18. Warsaw has no dzielnica ethnicity table.
- **ROU.** All 40 RPL 2021 tables on recensamantromania.ro were checked. Ethnicity and mother tongue (2.02, 2.03) go down to UAT only, with Bucharest as one row. insse.ro is unreachable.
- **BGR.** NSI answers with Cloudflare 520. census2021.bg has only PDFs (StatBook). Settlement or Sofia-rayon ethnicity, if NSI publishes it, would have to come from infostat.nsi.bg.
- **MLT.** NSO answers 403. The iris.nso.gov.mt databrowser loads, but its API was not found. Use the Eurostat grid plus NUTS 3.
- **Wallonia below the commune.** No sub-commune origin table is reachable: Statbel's captcha also covers its sector nationality files. A manual browser download of Statbel's "population par secteur statistique et nationalité" would allow sector-level R in Wallonia.
- **Portugal.** www.ine.pt resets TLS. censos.ine.pt, tabulador.ine.pt and INE's ArcGIS server (gisserver.ine.pt) answer 403 from this machine. dados.gov.pt only links back to the INE API. ArcGIS copies of BGRI 2021 point to INE's server, and BGRI has no nationality anyway. Freguesia nationality needs a manual download from another network.

---

## 4. Africa, country sections

### 4.1 Ghana (rank 3)

- **Now.** DHS 2022, 87 units (ADM2 where ≥ 50 respondents, else the rest of the region), fitted to census national totals.
- **Source.** GSS **PHC 2021 StatsBank**, PxWeb API https://statsbank.statsghana.gov.gh/api/v1/en/PHC%202021%20StatsBank/:
  - `Population/ethnic_table.px`: 9 major ethnic groups (Akan, Ga-Dangme, Ewe, Guan, Gurma, Mole-Dagbani, Grusi, Mande, other) × 295 areas (regions, 261 districts, sub-metros such as STMA-Takoradi) × locality × age × sex × education. Ethnicity is asked of Ghanaians; total 30,484,536.
  - `Population/nationality_table.px`: 20 categories (Ghanaian by birth / dual / naturalised; Côte d'Ivoire, Nigeria, Togo, Burkina Faso, Liberia, … outside Africa).
  - `Education and Literacy/GHLang_table.px`: literate population by Ghanaian language of literacy (Akwapim Twi, Asante Twi, Fante, Nzema, Ga, Dangme, Ewe, Dagbani, Gonja, Dagaare, Kasem, Gurune). It is a proxy for Akan subgroups.
- **Downloaded** to `data/raw/gha/fine/phc2021_{ethnic,nationality,ghlang_literacy}_district.csv` (all ages, both sexes, education total; 1.3 MB).
- **Licence.** GSS StatsBank, free use with attribution (confirm on the site).
- **Boundaries.** `geoBoundaries-GHA-ADM2.geojson` (260) is in hand. 233 names match after simple normalisation; the remainder need a hand table. Sub-metro rows sum to their metro.
- **Approach.** Replace the DHS adapter with a census A adapter:
  - district × 9 major groups (+ foreign nationals by nationality);
  - each major group split into the taxonomy's subgroups (Asante, Fante, Akuapem, Dagomba, Mamprusi, …) by the DHS 2022 regional mix, or by the region-level detailed ethnicity in PHC Vol. 3C table 5.5 (`data/raw/gha/gh2021_vol3c.pdf`), with the language-of-literacy table as a district-level hint;
  - the GREG placement inside districts can stay.
- **DHS terms.** Only aggregated shares are used, as now.
- **Effort and value.** Effort M. Value high.

### 4.2 South Africa (rank 17)

- **Now.** Census 2011 population group × first language by 2016 ward (Wazimap dump), IPF per ward, `rescale_group` = local municipality.
- **Census 2022.**
  - Stats SA's dissemination app (https://census.statssa.gov.za/) is backed by an open API at `https://disseminationapi-a2f6fff8f7a3f3ff.z01.azurefd.net/api/`:
    - `DsPopulationGroups/getDsPopulationGroupsReport/<ts>/<geoLevel>/<code>`, with ts 1 = 2022 and 2 = 2011, and geoLevel 2 province, 3 municipality (code `798.00000000`), 5 district;
    - `Municipalities/listByProvince/<n>`.
  - Level 4 ("main place") returns no data for 2022 or 2011. Census 2022 language returns nothing at any level; 2011 language is there by municipality.
  - **Downloaded:** `data/raw/zaf/fine/statssa_census2022_2011_popgroup_municipality.csv`. 213 municipalities × 5 groups × {2022, 2011}; 2022 total 61,985,922.
  - Licence: Stats SA, free use with attribution.
  - No sub-municipal 2022 release was found; the ZAF notes say the same.
- **Finer 2011 option.** census2011.adrianfrith.com serves 2011 main places and sub-places (about 22k sub-places, ~2.4k people each, vs wards of ~12k) as server-rendered pages with population group and language. This is a third-party presentation of Stats SA data; it would take about 22k page requests, which were not made. DataFirst's small-area (SAL, 84,907 units) community profiles need a login.
- **Approach.**
  - Low effort (S): use 2022 municipal population-group totals as the coarse counts, keeping the 2011 ward × language pattern inside each municipality (B). This refreshes the 2011 → 2022 shift (e.g. the white share in suburbs) without new geography.
  - Finer: 2011 sub-places, if the owner accepts scraping the site, or SAL with a DataFirst account.
- **Value.** Medium-low.

### 4.3 Kenya

- **Now.** DHS 2022, 262 sub-county units, fitted to national census totals.
- **Census.** The 2019 KPHC published ethnicity only nationally (Vol. IV Table 2.31, in hand). No county or sub-county ethnicity table exists in any KNBS publication; knbs.or.ke itself is unreachable here. statistics.knbs.or.ke hosts a NADA microdata catalogue only.
- **Remaining option.** IPUMS-International census samples (Kenya 1989–2009, with ethnicity and district). Access needs an approved project, and only aggregated shares could be used, as with DHS. That is an owner decision; nothing was requested.
- **Recommendation.** Keep the adapter.

### 4.4 Uganda, Tanzania, Nigeria, DRC, Cameroon, Egypt, Algeria

- **UGA.** The 2024 census Final Report Vol. 1 (downloaded to scratch and grepped) has tribe only nationally (Table 3.2), as does the 2014 report (Table A8). No district tribe table was found on ubos.org.
- **TZA.** Ethnicity has not been asked since 1967.
- **NGA.** No census ethnicity since 1963; the 2006 census has none. DHS remains the source.
- **COD.** No census since 1984.
- **CMR.** The 2005 census ethnicity was not published. ins-cameroun.cm answers but has none.
- **EGY.** No census religion or ethnicity since 2006.
- **DZA.** No source directory: the homeland model only. No language question is published.

Keep all of these as they are.

### 4.5 Ethiopia

- **Now.** 2007 census, zones and special weredas (88 units).
- **Finer data.** None: woreda-level ethnicity is not printed in the 2007 statistical reports.
- **Access.** ess.gov.et now answers. Its population-census pages list the national 2007 report and projections, but not the missing Tigray regional report (the World Bank copy is zero bytes). databank.ess.gov.et did not answer.

### 4.6 Senegal, Côte d'Ivoire, Mozambique, Zambia, Namibia

- **Unreachable:** ansd.sn, ins.ci and ine.gov.mz.
- **What should exist (unverified, retry from another network):**
  - **SEN.** RGPH-5 2023 report, ethnicity by region and possibly department.
  - **CIV.** RGPH 2021, nationality by region and department; that would place the ~22% foreigners (Burkinabè, Malians).
  - **MOZ.** Censo 2017 provincial volumes, mother tongue by district.
- **ZMB.** zamstats.gov.zm answers; no 2022 census ethnicity or language table was found in the time spent.
- **NAM.** nsa.org.na answers, but its media API is not public. The 2011 regional profiles had main language by constituency; 2023 equivalents were not found.

---

## 5. Ranked plan (this audit's region)

1. **HUN settlements + Budapest districts** (S–M). Data and boundaries in hand. A; drop the GREG model inside counties.
2. **DNK all kommuner by parish** (S). KMSTA001 + DAGI polygons in hand. B with the existing Copenhagen code path.
3. **LTU new adapter** (M). Municipality × 7 groups, Vilnius-county elderships × 7, 558 eldership polygons with Lithuanian / other. A + B.
4. **GHA census adapter** (M). District × 9 major groups + nationality; DHS only for the subgroup split.
5. **NLD buurt via refine_fine + Amsterdam BBGA** (S–M; section 2). Then the Den Haag, Rotterdam and Utrecht Swing tables.
6. **Eurostat NUTS 3 mix helper** (S), then:
   - GRC grid adapter (S–M), with the ELSTAT regional-unit citizenship;
   - AUT rest of the country, PRT, MLT, Wallonia's 17 arrondissements in BEL (S each).
7. **FIN Espoo / Vantaa / Kauniainen** (S) and **NOR Bergen / Trondheim / Stavanger** (S–M). Data in hand.
8. **SRB** and **HRV** municipal adapters (M each), and **SVN** (S).
9. **ZAF 2022 municipal refresh** (S). Optional: 2011 sub-places (owner decision on scraping).
10. **POL gminy** (S; `audit.md` 3.18).
11. **Data access to resolve (owner action):**
    - Morocco commune mother tongue: dashboard CSV export.
    - Portugal freguesia nationality: INE, from another network.
    - Statbel sector nationality for Wallonia: captcha, manual download.
    - NSI Bulgaria settlements.
    - SEN, CIV, MOZ census reports.
    - IPUMS-International aggregates (KEN, ETH woredas, MOZ, SEN, ZMB), only if the owner wants a licensed microdata project with aggregate-only use.

Steps 1–5 cover about 67 M people and replace modelled or very coarse placement in Hungary, Lithuania and Ghana, and parish or buurt level in Denmark and the Netherlands.

---

## 6. Downloads made for this audit

| Path (under `data/raw/`) | Content | Size | SHA-256 (first 16 hex) |
|---|---|---|---|
| `hun/fine/ksh_nsz2022_settlement_ethnic.csv.gz` | KSH WBS003 2022, 3,403 geographies × 54 variables | 220 KB | 68b9144fd4e18107 |
| `hun/fine/ksh_WBS003_structure_V67.json.gz` | SDMX structure and codelists | 100 KB | f0e804c2006af903 |
| `ltu/fine/osp_S3R778_GBS010301_2021.csv` | municipality × 7 ethnic groups | 8 KB | c16484821f360d9f |
| `ltu/fine/osp_S3R778_GBS010504_2021.csv` | Vilnius county elderships × 7 | 8 KB | 3c9d6dedb0ece9e4 |
| `ltu/fine/osp_S3R778_GBS010507_2021.csv` | 103 towns × 7 | 8 KB | 8fe82c5bcd1497e6 |
| `ltu/fine/osp_S3R778_GBS010503_national_2021.csv` | 60 ethnicities, national | 4 KB | 77a4e4e4a5c88990 |
| `ltu/fine/census2021_seniunijos_nac_bcountry.gpkg` | 558 eldership polygons, Lithuanian / other, birth country | 3.5 MB | bf8f52f71d5c7def |
| `ltu/fine/census2021_grid1km_nac_bcountry.csv.gz` | 1 km grid, same fields | 200 KB | 35ee00b973007277 |
| `gha/fine/phc2021_ethnic_district.csv` | PHC 2021 major ethnic group × area | 160 KB | e9636ed92e448c40 |
| `gha/fine/phc2021_nationality_district.csv` | nationality × area | 352 KB | 5274958387015cc7 |
| `gha/fine/phc2021_ghlang_literacy_district.csv` | Ghanaian language of literacy × area × locality | 740 KB | 732b7b3eb19b7508 |
| `dnk/fine/dagi_sogne_2026.gpkg` | 2,097 parish polygons | 14 MB | 35c9e72098d0b261 |
| `nld/fine/ams_bbga_bevmig_2024_2026.csv.gz`, `ams_bbga_metadata.csv` | Amsterdam migration background by area | 0.4 MB | e300005769fd7cf0 |
| `eurostat_fine/cens_21cob_r3_T_TOTAL.csv.gz` | NUTS 3 × country of birth, 2021 | 1.7 MB | 88352d2707c2847d |
| `eurostat_fine/cens_21ctz_r3_T_TOTAL.csv.gz` | NUTS 3 × citizenship, 2021 | 1.5 MB | 333b8cdb0580681b |
| `grc/fine/A1602_SAM03_TB_DC_00_2021_A02_F_BI.xlsx` | ELSTAT citizenship by region and regional unit | 60 KB | 01ec2aa3efee95d5 |
| `srb/fine/1_…nacionalnoj-pripadnosti-i-polu.xlsx`, `7_…maternjem-jeziku.xls`, `0_…naselja.xlsx` | RZS 2022 ethnicity and mother tongue by municipality; settlement totals | 1.1 MB | 2e64029b81abc966 (ethnicity file) |
| `hrv/fine/popis_2021-stanovnistvo_po_gradovima_opcinama.xlsx`, `…_po_naseljima.xlsx` | DZS 2021 by municipality (ethnicity, citizenship, language); settlement totals | 21 MB | c2b1cff240a19b5b (municipality file) |
| `svn/fine/sistat_05E4030S_foreignborn_municipalities.csv` | foreign-born by municipality, 4 groups | 20 KB | 01501ef7d541761d |
| `nor/fine/ssb11366_bydel_statsborgerskap_latest.csv` | citizenship by bydel (Bergen, Trondheim, Stavanger), 2026 | 240 KB | ecfea1c35b904f9e |
| `fin/fine/hsy_seutukartta_pien_2021.geojson`, `hsy_seutukartta_tila_2021.geojson` | capital-region small and statistical areas | 5.2 MB | c3423208388bdf57 / 4dcd22ae4af047b7 |
| `zaf/fine/statssa_census2022_2011_popgroup_municipality.csv` | population group by municipality, 2022 and 2011 | 108 KB | 8cce98ddb6444ec3 |

Total: 50 MB. Compute the full SHA-256 values when an adapter adopts a file.

---

## 7. Short summary

- **Hungary**'s census database has an open JSON API. Settlement and Budapest-district ethnicity (all 13 nationalities, mother tongue incl. Romani / Boyash) is downloaded. With the LAU polygons in hand, Hungary can go from counties plus a model to 3,177 census units. Roma D across settlements is 0.51.
- **Lithuania**'s census is reachable through its SDMX API and the State Data Agency's ArcGIS layers: municipality × 7 groups, Vilnius-county elderships × 7 groups, and all 558 elderships (with polygons) as Lithuanian / other. Lithuania can move from national targets to eldership level.
- **Ghana**'s PHC 2021 StatsBank gives census ethnicity (9 major groups), nationality and language by all 261 districts. That beats the DHS units and is downloaded.
- **Denmark**'s parish polygons, the missing piece, are on a public ArcGIS mirror, so every kommune can be split by parish (Aarhus D 0.38).
- **Netherlands:** the plan is refine_fine with buurt labels and Europe / outside-Europe weights, plus Amsterdam's own migration-background groups (downloaded; D 0.33–0.40). Note that CBS counts Turkey as Asia.
- **Eurostat NUTS 3** country of birth and citizenship (downloaded, all countries) is a cheap regional mix for every grid country. It is the only reachable option for Portugal and for Wallonia below the region.
- **Serbia and Croatia** municipal ethnicity, **Slovenia** foreign-born, and the bydeler of **Bergen, Trondheim and Stavanger** are downloaded, as are the **Espoo / Vantaa** polygons.
- **Blocked:** Portugal (INE), Bulgaria (NSI), Romania (no Bucharest sector table exists), Malta. Morocco's commune-level mother tongue is on a public dashboard but needs a manual export.
- **Nothing to do** in Kenya, Nigeria, Uganda, Tanzania, the DRC, Cameroon, Egypt and Algeria: no sub-national census ethnicity is published, and DHS stays. South Africa's 2022 census is public only by municipality (downloaded) and could refresh the 2011 ward split.
