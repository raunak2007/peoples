# Verification: global datasets and tools

Checked 2026-11-29 from this container. Scope: brief sections 6 (Global datasets), 7, 8 and 13.

Evidence codes: **F** = fetched (page, directory listing, API or file opened from this container), **S** = web-search snippet only, **M** = from memory, not verified. "Reachable" is a plain `curl -sS -m 20 -o /dev/null -w "%{http_code}"` from this container, with no user-agent spoofing and no TLS bypass.

## 1. Datasets

| Name | Latest version (date) | URL | Resolution / coverage | Access | Licence | Derived dots / aggregates publishable? | Reachable | Evidence | Problems |
|---|---|---|---|---|---|---|---|---|---|
| **WorldPop Global2** | **R2025A v1**. Release statement dated Sep 2025. Files dated Jul–Aug 2025. Labelled an "alpha version" that "may change over the coming year". | https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/ (files at `<year>/<ISO3>/v1/100m/constrained/<iso3>_pop_<year>_CN_100m_R2025A_v1.tif`). DOI page: https://hub.worldpop.org/doi/10.5258/SOTON/WP00839 | 3 arc-sec (~100 m). **Constrained only** at 100 m: there is no 100 m unconstrained folder. Annual 2015–2030. 242 countries, one GeoTIFF per country (IND 2025 = 742 MB, CAN = 202 MB). The only global mosaic is 1 km (`0_Mosaicked/v1/1km/…global_pop_2025_CN_1km_R2025A_v1.tif`, 276 MB). | Open download, no registration | CC BY 4.0 (hub footer) | **Yes**, with attribution and the citation Bondarenko et al. 2025, DOI 10.5258/SOTON/WP00839 | 200 (data.worldpop.org, hub.worldpop.org). The host ignores HTTP Range requests. | F | National totals are matched to UN WPP 2024 (1 Jan estimates), not to census. Country split uses LSIB v11.3 (US State Dept policy on disputed areas). Some countries have `_v0`/`_ttp`/`_L2` variant folders (EGY, GIN, NER, MAR, USA_States). The release statement warns of "unnatural looking spatial discontinuities". 9 uninhabited territories are not modelled. Settlement mask = GHSL + Google/Microsoft footprints + WSF. Older releases R2024A and R2024B are also on the FTP. |
| **GHS-POP** (JRC) | **R2023A**: FTP folder dated 2024-01-10. No newer GHS-POP 100 m release. A newer **GHS-WUP-POP R2025A** exists (Dec 2025) but only at 1 km / 30 arc-sec, epochs 1975–2070. | https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/ ; https://human-settlement.emergency.copernicus.eu/download.php?ds=pop | 5-year epochs 1975–2030 (2025 and 2030 are projections). 100 m (Mollweide 54009), 3 arc-sec and 30 arc-sec (4326), 1 km. Global. | Open download | CC BY 4.0. The citation must be the product's peer-reviewed reference; a generic website citation is not acceptable. | **Yes**, with attribution and citation | 200, but the FTP gave intermittent connection resets (3 of ~8 requests) | F | Not constrained to residential use (it is allocated to built-up volume), so some dots could fall on non-residential built-up land. The JRC download page is flaky from here. |
| **GHS-SMOD** | **R2023A** (same release as GHS-POP). The FTP folder is dated 2024-07-08, and the download page shows a "v1.2" dated 10/06/2026 (S-quality reading). A newer **GHS-WUP-DEGURBA R2025A** (1 km, Dec 2025) is aligned to UN WUP 2025. | https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_SMOD_GLOBE_R2023A/ | **1 km only** (Mollweide 1000 m, 30 arc-sec). Epochs 1975–2030. | Open | CC BY 4.0 | Yes | 200, flaky (resets) | F | 1 km does not match a 100 m population grid, so it must be resampled or nearest-assigned. |
| **geoBoundaries** (gbOpen) | **v8.0**, first published 2025-12-01. The current snapshot was rebuilt on 2026-11-02/06. Nightly builds also exist. | https://www.geoboundaries.org/ ; API: https://www.geoboundaries.org/api/current/gbOpen/ALL/ADM2/ ; release catalogue: https://www.geoboundaries.org/api/catalog/availability | ADM0 233 countries, ADM1 198, **ADM2 180**. Reference years for ADM2 range from 2005 to 2024 (median ~2019). | Open download | Per boundary. ADM2 count by licence: CC BY 3.0 IGO 44, **ODbL 32**, Public Domain 28, CC BY 4.0 39, **CC BY-SA 2.0 7**, CC BY 3.0 7, CC0 7, **CC BY-SA 3.0 5**, plus national open licences (OGL-UK, Etalab, DL-DE, OGL-Canada, swisstopo) and 2 "Other – Direct Permission". The site says: "gbOpen is available under CC BY 4.0 / ODbL… We aim for full CC BY compatibility in 2027." | **Yes for most countries.** Share-alike (ODbL: IND, RUS, TUR, IRN, ETH, POL, MAR, VEN; CC BY-SA: JPN, SAU) means published per-unit count tables keyed to those boundaries may have to carry the same licence. Map tiles are an ODbL "Produced Work" that needs attribution. Check the 2 "Direct Permission" entries. | 200. **GitHub repo pages 403** (session proxy policy). Downloads come from geoboundaries.org snapshots. | F | ADM2 is missing for 54 ADM0 entities, including **LBY, MDA, MNE, ARE, TTO, MUS, MLT** plus small islands and territories. Some ADM2 layers are stale or mis-levelled: UKR, UGA, AGO and NPL are 2006 Wikimedia-derived (pre-reform); PAK is from Wikipedia (2019); ITA ADM2 has 20 units (regions); DEU ADM2 has 38 units (Regierungsbezirke); MEX is 2012. RUS, TUR, IRN, JPN and MAR come from OSM. |
| **GADM** | **4.1** (files July 2022). The site says "**Version 5 will be released in January 2027**". | https://gadm.org/data.html ; licence https://gadm.org/license.html ; files https://geodata.ucdavis.edu/gadm/gadm4.1/ | 400,276 areas, up to ADM5 | Open download | "Freely available for academic use and other non-commercial use. **Redistribution or commercial use is not allowed without prior permission.**" Maps for academic articles are allowed. Austria is CC BY-SA 2.0. | **Not without permission.** Do not publish GADM geometries (unit outlines, unit-keyed tiles). Dots placed using GADM units are a grey area. Use only as a reference for checks, or ask permission. | 200 | F | v5 is due in about 2 months. If GADM is ever needed, pin the version. |
| **IPUMS International** | Latest data release **September 2025**. 104 countries, 656 censuses and surveys. | https://international.ipums.org/international/ ; terms https://international.ipums.org/international/terms.shtml | Microdata samples (often about 10%). GEO1/GEO2 geography varies by sample (not checked per sample). | **Registration with a project description, reviewed by staff (about 1 week, S).** Each team member is licensed individually. | Custom licence: "intended solely for the use of the licensee"; **redistribution prohibited**; "**scholarly research and educational purposes only. Commercial use is strictly prohibited**"; other uses need "explicit written approval from the relevant official statistical authority"; "publishing of research results… is permitted in communications such as scholarly papers, journals, research reports and the like"; identity-revealing statistics may not be published. Citation of IPUMS and the national statistics office is required. | **Unclear (PARTLY).** Aggregates as "research results" in a non-commercial scholarly product are arguably allowed. A public interactive map is not named. Get written confirmation from ipums@umn.edu before publishing any IPUMS-derived country. Suppress small cells. | 302→200 | F (terms), S (approval process) | Sample-based, so small-unit counts are noisy. The non-commercial restriction contaminates the whole product licence. |
| **UN DESA International Migrant Stock** | **2024 revision** (data at mid-2024; key-facts report Jan 2025). 233 countries and areas. 304 M migrants. | https://www.un.org/development/desa/pd/content/international-migrant-stock | Country × country of origin, by sex and age | Open download (xlsx) | Not verified. UN DESA data is generally CC BY 3.0 IGO (M). | Probably yes, with attribution (M) | **403** (CloudFront, from this container) | S | Origin is often "unknown" or "other" for some destinations. Must be fetched from another network or a mirror. |
| **EPR Core / GeoEPR** (ETH ICR) | **EPR 2021**, released 2021-06-08, covers 1946–2021. No newer release found. EPR-O v2.0 (2024) is a companion dataset, not a new Core release. | https://icr.ethz.ch/data/epr/ ; https://icr.ethz.ch/data/epr/geoepr/ (GeoEPR-2021.geojson/.zip/.csv) | Politically relevant groups only (~800+). Settlement polygons with 6 settlement-pattern types. | Open download | **CC BY-NC-SA 4.0** | **Only under BY-NC-SA.** If dots are adapted from GeoEPR polygons, the derived layer must be non-commercial and **share-alike** (CC BY-NC-SA 4.0), and the citation is required. | 200 | F (newer-version search: S) | Data is 5 years old. Covers only politically relevant groups. Polygons are coarse. The licence limits the project licence. |
| **GREG** | Original 2010 dataset (Weidmann, Rød, Cederman, JPR 47(4)). No newer version. The zip file was re-touched 2026-10-27. | https://icr.ethz.ch/data/greg/ (GREG.zip, 7.5 MB) | 8,969 polygons from the Soviet *Atlas Narodov Mira* (atlas named on the page; the 1964 date is M) | Open download | **None stated** on the page (only a citation request) | **Unknown**: no licence means all rights reserved by default. Ask the authors (Weidmann, Konstanz) before publishing derived layers. | 200 | F | Mid-1960s settlement patterns. Soviet ethnic categories. |
| **Murdock map (Nunn digitisation)** | **Version 2, Feb 2025** ("corrects errors in the digitized boundaries and labels of a few small polygons"). | https://nathannunn.arts.ubc.ca/data/ → https://nathannunn.sites.olt.ubc.ca/files/2025/04/Murdock_shapefile_v2_2024.zip ; concordance to the Ethnographic Atlas on the same page | Africa, ~840 polygons (M), Murdock 1959 | Open download | **None stated** | **Unknown.** Ask Nunn. The underlying 1959 map copyright is also unclear (M). | 200. The old scholar.harvard.edu page gives 403. | F | Dates from 1959. Coastlines were replaced from the Digital Chart of the World (S). |
| **DHS Program** | Ongoing (DHS-8). Not version-checked. | https://dhsprogram.com/data/Terms-of-Use.cfm ; https://dhsprogram.com/data/Access-Instructions.cfm ; spatial: https://spatialdata.dhsprogram.com/ | Survey clusters. GPS displaced: **urban 0–2 km, rural 0–5 km, with 1% of rural up to 10 km**, kept within admin-2 since 2009 (S). | **Registration plus a per-country project request.** GPS and HIV data need an extra signed terms-of-use statement. | Custom: use only for the registered project; no sharing without written consent; "**no results will be published in which communities or individuals can be identified**"; "data will not be used for any marketing or commercial venture"; "**micro-level data will not be re-distributed, either directly or within any tool/dashboard**"; copies of publications must be sent to DHS (some countries add NSO conditions, e.g. Vietnam 2005 needs approval before publishing). | **Aggregates yes, cluster-level no.** Dots must not reproduce cluster locations or cluster-level ethnic shares. Modelled, smoothed surfaces at admin-2 are defensible. The non-commercial clause applies. | 200 | F (terms, access), S (displacement) | Ethnicity variable missing in some surveys. Displacement blurs local detail. |
| **SIDE** | **v1** (Müller-Crepon & Hunziker, JPR 2018). No update since. | https://icr.ethz.ch/data/side/ ; metadata https://icr.ethz.ch/data/side/Metadata/side_v1_metadata.csv ; rasters `https://side.ethz.ch/raw/v1/<sideid>.asc` ; R package `carl-mc/sidedata` | 253 maps, **47 countries**, DHS rounds **1986–2014**. ASCII grid at 0.008333° (30 arc-sec, ~1 km). **Ethnic maps exist for only 31 countries** (the other 16 have religion maps only). Full list in section 3. | Open download | **CC BY-NC 4.0** | **Non-commercial only**, with attribution and citation | 200 (icr.ethz.ch and side.ethz.ch) | F | Newest data is 2014. The authors warn against single-country high-precision use and against using its temporal variation. Nepal years are in Bikram Sambat (2058/2063/2068 = 2001/2006/2011). |
| **Afrobarometer (geocoded)** | Geocoded set (AidData) covers **Rounds 1–6, 37 countries, 1999–2015**. Round 9 (2021–23, 39 countries) was released Mar 2025 but **no geocoded R7–R9 was found** (S). | https://www.afrobarometer.org/geocoded-data/ ; policy https://www.afrobarometer.org/data/data-usage-and-access-policy/ | Respondent locality (~28,000 localities) | **Restricted: apply via the data request form**; the "personal commitment to use our data securely" is required. Non-geocoded data is open. | Copyright Afrobarometer; acknowledgement and citation are required | Aggregates with acknowledgement: probably yes (not explicit). No respondent-level locations. | 200 | F (policy), S (rounds) | Sample of about 1,200–2,400 per country, so admin-2 cells are thin. |
| **LEDA** (Linking Ethnic Data from Africa) | R package **v0.2**. **Last commit 2024-06-12**. | git: https://github.com/carl-mc/LEDA (web pages 403 here; `git clone` works) | Africa. Links EPR, DHS, Afrobarometer, Ethnologue and others via the language tree | Open (GitHub) | Package GPL-3. Bundled data includes Ethnologue-derived tables (`input_ethnologue_*.rds`) whose licence is unclear. | Use as a crosswalk aid. Do not republish the Ethnologue-derived parts. | git 200 / web 403 | F (clone) | **Not actively maintained** (no commits for about 2.5 years). Africa only. |
| **Joshua Project** | Live database. Version not stated. | https://joshuaproject.net/resources/datasets ; terms https://joshuaproject.net/help/terms | People group × country (worldwide) | Free download (CSV/Excel) and API | Custom: "intended for **non-commercial missions research and educational use only**"; revocable licence; "Data provided by Joshua Project" plus a link is required on each page; "**do not reproduce substantial amounts of Joshua Project data on other websites without explicit permission**"; on termination you must delete cached data. | **Not without permission** for a world-scale derived product. Small statistics with a citation are OK. | 308→200 | F | Missionary source of uneven quality. A revocable licence is a risk for a published product. |
| **Glottolog** | **5.4** (2026). | https://glottolog.org/meta/downloads ; Zenodo DOI 10.5281/zenodo.596479 | Languoids worldwide | Open | **CC BY 4.0** | Yes, with citation | 200 | F | none |
| **Wikidata** | Live | https://query.wikidata.org/ ; dumps https://dumps.wikimedia.org/wikidatawiki/entities/ | n/a | Open | Structured data **CC0** | Yes | 301→200 | F | Ethnic-group items are of uneven quality. |
| **CIA World Factbook** | **Discontinued 2026-02-04** ("has sunset"). | https://www.cia.gov/the-world-factbook/ now redirects to the CIA farewell story. Official archives (`/about/archives`) also redirect, so they are **gone**. | n/a | none | Public domain as a US government work (M) | Yes (public domain, M) | 302 (redirect) | F | Archived copies: Wayback Machine (web.archive.org gives a **connection reset from here**); third-party 1990–2025 DB at https://milkmp.github.io/CIA-World-Factbooks-Archive-1990-2025/ (S, unverified); 2020 edition at https://simonw.github.io/cia-world-factbook-2020/ (200). Use the last edition (2025) via Wayback from another network. |
| **Natural Earth** | **v5.1.2** (latest git tag; CDN files dated May 2022) | https://www.naturalearthdata.com/ ; CDN https://naciscdn.org/naturalearth/ | 1:10m, 1:50m, 1:110m | Open | **Public domain** | Yes | 200 | F | De facto borders; point-of-view variants exist. Not updated since 2022. |
| **Protomaps basemap** | **Daily builds**; latest `20261129.pmtiles`, tile schema **4.15.2**. Style package `@protomaps/basemaps` **5.7.2** (2026-03-10). `protomaps-themes-base` is **deprecated**. | Builds list https://maps.protomaps.com/builds/ (JSON: https://build-metadata.protomaps.dev/builds.json); files https://build.protomaps.com/YYYYMMDD.pmtiles ; docs https://docs.protomaps.com/basemaps/downloads | Planet z0–15, **~140 GB** (139,901,272,595 bytes) | Open download. Hotlinking discouraged; copy to your own storage. Use `pmtiles extract --maxzoom` for a smaller file. | Software BSD-3. Tiles are an "**ODbL Produced Work (OpenStreetMap attribution required)**". | Yes: show "© OpenStreetMap contributors" (and Protomaps) | 200 (builds list, files) | F | Retention: last week plus the latest build per patch version, so pin by copying. |

## 2. Tools

| Tool | Version / status | URL | Notes | Evidence |
|---|---|---|---|---|
| **tippecanoe** | Maintained repo **felt/tippecanoe**. `main` (HEAD 2026-11-16) reports **v2.82.0** (CHANGELOG top is 2.82.0). The **latest git tag is 2.79.0**: tags lag the changelog. | git https://github.com/felt/tippecanoe (`git clone` works through the session git proxy; web/API pages and codeload.github.com return 403/400 under session policy) | **Built here from source**: `make -j8` took 56 s with g++ 13.2, libsqlite3-dev and zlib1g-dev already installed. Binary: `/tmp/claude-0/-home-user/131d9ac5-4963-5812-95fd-9812af017cd8/scratchpad/tippecanoe/tippecanoe`. Ubuntu 24.04 apt candidate is **2.49.0** (old). Debian trixie has 2.53.0, forky 2.79.0. Writes `.pmtiles` directly (`-o out.pmtiles`). | F |
| PMTiles JS | npm **`pmtiles` 4.5.0** (2026-08-10), BSD-3. Usage: `import {Protocol} from "pmtiles"; maplibregl.addProtocol("pmtiles", new Protocol().tile)`, then source URL `pmtiles://https://…/dots.pmtiles`. | https://docs.protomaps.com/pmtiles/maplibre | `pmtiles` CLI (go-pmtiles) latest tag v1.31.2 | F |
| MapLibre GL JS | **v6.20.0** (2026-11-27). **v6.0.0 released 2026-07-22.** v5 is still patched (`latest-5` = 5.24.1). | npm `maplibre-gl` | v6 breaking changes: **ESM-only** (no UMD `maplibre-gl.js`; use `<script type="module">` or `import * as maplibregl`); **WebGL2 required**; `addProtocol` is still present. Vite and TypeScript are fine. | F |
| Python 3.13 stack | Python 3.13.18 here. A clean venv install from wheels succeeded: geopandas 1.2.0, rasterio 1.5.2 (bundled GDAL 3.12.2), pyogrio 0.13.0 (bundled GDAL 3.12.4), pyarrow 26.0.1, duckdb 2.0.1, numpy 2.5.5, shapely 2.2.0, pyproj 3.8.0, pandas 3.1.1. | venv at `/tmp/claude-0/-home-user/131d9ac5-4963-5812-95fd-9812af017cd8/scratchpad/venv` | rasterio and pyogrio bundle **different GDAL patch versions**. Harmless, but worth pinning. pandas is 3.x and duckdb is 2.x (major bumps), so pin versions in `pyproject.toml`. | F |

## 3. Notes

### WorldPop
- **Is there a constrained 100 m global grid for 2020–2025?** Yes. R2025A ("Global2") has constrained 100 m rasters for every year 2015–2030 for 242 countries, distributed **per country**; there is no single 100 m global file. Total download for one year is tens of GB (India alone is 742 MB). There is **no unconstrained 100 m** product in R2025A. Constrained grids put zero people on water and unsettled land, which is what section 7 assumes.
- R2025A is described by WorldPop as an *alpha* public release that may change. Record the file checksum and date in `source.yaml`.

### GHSL
- If GHS-POP is used as the fallback grid, the latest 100 m release is still R2023A (epoch 2025 is modelled). The only R2025A GHSL population and DEGURBA layers are the WUP-aligned 1 km grids.
- GHS-SMOD is 1 km, so the "urban" flag for the Tier 4 model is a 1 km class applied to 100 m cells.

### geoBoundaries ADM2 gaps among large countries
None of the 51 most populous countries lack ADM2. Quality problems are listed in the table (UKR, UGA, AGO and NPL date from 2006; ITA and DEU ADM2 sit at the wrong level; MEX is 2012). For Tier 2 countries the census unit geometry should come from the census office anyway.

### SIDE: exact coverage (from the v1 metadata CSV)
- **Countries with ethnic maps (31), with years:**
  - Albania 2009; Benin 2001, 2012; Burkina Faso 1993, 1999, 2003, 2010; Cameroon 1991, 2004, 2011; Central African Republic 1995.
  - DR Congo 2007, 2014; Ethiopia 1992, 1997, 2003; Gabon 2012; Ghana 1994, 1999, 2003, 2008; Guinea 1999, 2005, 2012; Guyana 2009; Honduras 2012.
  - Côte d'Ivoire 1994, 2012; Kenya 2003, 2009; Liberia 1986, 2009, 2012, 2013; Malawi 2000, 2005, 2010, 2012; Mali 1996, 2001, 2006, 2013; Moldova 2005; Mozambique 2011; Namibia 2000.
  - Nepal 2001, 2006, 2011 (BS 2058, 2063, 2068); Niger 1992, 1998; **Nigeria 2008, 2010, 2013**; Pakistan 2007; Peru 2000, 2008, 2009; Philippines 2003, 2008.
  - Senegal 1993, 1997, 2005, 2009, 2011, 2013; Sierra Leone 2008, 2013; Togo 1988, 1998, 2014; Uganda 2010, 2011; Zambia 2007.
- **Religion-only (16):** Angola, Bangladesh, Burundi, Cambodia, Comoros, Dominican Republic, Egypt, Haiti, Jordan, Lesotho, Madagascar, Rwanda, Eswatini, Tanzania, Timor-Leste, Zimbabwe.
- SIDE does **not** cover Iran, Turkey or Afghanistan, which the brief lists as Tier 4.

### Licence blockers for a public, possibly commercial product
1. **Non-commercial or share-alike sources fix the licence of the whole dot layer.** This applies if any of these feed it: GeoEPR (CC BY-NC-SA, which forces NC **and** SA), SIDE (CC BY-NC), IPUMS (scholarly use only), DHS (no commercial use), Joshua Project (NC, no substantial reproduction) and GADM (NC, no redistribution).
2. **The owner must decide the code and data licence and whether the project is non-commercial before Tier 4 sources are used** (brief section 13 lists "Code and data licence" as open).
3. **Permission letters are needed** for GADM, GREG, the Murdock/Nunn shapefile and Joshua Project, and written confirmation from IPUMS that a public web map of aggregates counts as permitted "research results".
4. **DHS:** never publish cluster-level ethnic shares or anything that locates enumeration areas. Use DHS only through smoothed or modelled surfaces aggregated to admin-2.
5. **Attribution** must cover: WorldPop (CC BY plus DOI), GHSL (CC BY plus paper), geoBoundaries per-boundary sources, OSM/Protomaps ("© OpenStreetMap contributors"), Glottolog (citation), EPR/SIDE (citations), and "Data provided by Joshua Project" with a link if Joshua Project is used.

### Reachability problems from this container
- **403:** www.un.org (migrant stock), scholar.harvard.edu, and github.com web/API (session policy; `git clone` of public repos works).
- **400/403:** codeload.github.com.
- **Connection reset:** web.archive.org (Wayback).
- **Intermittent resets:** jeodpp.jrc.ec.europa.eu and human-settlement.emergency.copernicus.eu.
- **Two probes transferred data before timing out**, written to `/dev/null` and not saved: build.protomaps.com (~3.2 GB of the 140 GB planet) and data.worldpop.org (~47 MB; the server ignores Range). Use `curl -I` for these hosts in future.

## 4. tippecanoe: how dropping works, and the recommended command

### Findings (source code `main.cpp: calc_feature_minzoom`, `tile.cpp`, README; plus an experiment here)
- **`-r` / `--drop-rate` (default 2.5)** and **`-B` / `--base-zoom` (default = maxzoom)** keep 1/rate^(B−z) of points at zoom z < B.
- **This dropping is not random.** It is a deterministic, systematic sample. Features are sorted by spatial index (Z-order, or Hilbert with `-ah`), with **input sequence used only to break ties**. A running counter then keeps every k-th feature along that curve.
- **It never looks at attributes, so it is group-blind.** Because it is spatially systematic, it is not density-biased either: it does not thin cities more than countryside, as long as `-g`, `--drop-denser`, `-as` and `-ad` are not used.
- **Shuffling the input does not change which dots are kept** (it only affects exact-coordinate ties). Experiment: 300k synthetic dots, group A share 0.299 in the city core and 0.490 outside. Shuffled and group-sorted inputs produced **identical** tiles.
  - Kept counts: z10 48,474 (expected 48,000); z8 7,695 (expected 7,680).
  - A-share stayed 0.298–0.313 in the core and 0.485–0.491 outside, down to z6.
  - A known quirk: the first feature in each tile is always kept, which matters only at very low zooms.
- **Truly random group-blind thinning** is possible by precomputing a seeded per-dot `minzoom` and passing it in GeoJSON as `"tippecanoe":{"minzoom":m}` together with `-r1`. Explicit `tippecanoe_minzoom` bypasses automatic dropping (`tile.cpp`). The rule: draw u ~ U(0,1) and set m = the smallest z with u < 2.5^−(12−z). This was tested and gives the same proportions.
  - **FlatGeobuf and CSV input ignore per-feature minzoom.** FlatGeobuf only has a comment about it in `flatgeobuf.cpp`. Use (gzipped) newline-delimited GeoJSON with `-P`.
- **Other flags:**
  - `--drop-densest-as-needed` (`-as`) increases minimum spacing, which is density-based and thins cities more. **Do not use.**
  - `--drop-fraction-as-needed` (`-ad`) drops a uniform fraction by drop sequence, but only when tiles overflow and for the whole zoom. It changes N unpredictably. Avoid.
  - `--retain-points-multiplier=N` keeps N× extra points marked for later client-side thinning. Not needed here.
- **Tile limits:** `-M` / `--maximum-tile-bytes` (default 500 KB compressed); `-O` / `--maximum-tile-features` (default 200,000); `-pk` / `--no-tile-size-limit`; `-pf` / `--no-feature-limit`.
  - When a tile is too big, tippecanoe **first silently lowers coordinate detail** (12→11→…→`-m`, default 7). If that fails it prints "could not make tile … small enough", **exits with code 100 and leaves a partial file** ("TILES ONLY COMPLETE THROUGH ZOOM n").
  - Set `-m 12` (`--minimum-detail=12`) to forbid silent coarsening, and **fail the build on any non-zero exit code**.
  - Measured: a z12 tile with 73k one-attribute points was 278 KB at detail 12.
  - The densest real tiles (Dhaka, Mumbai, Lagos, Manila; a z12 tile is about 80–95 km²) should be roughly 40–90k dots. With `gid` and `l1` that is likely 250–600 KB, so it may exceed the 500 KB default.
- **Drawing order:** inside a tile, tippecanoe orders features spatially, not by input order, unless `-pi`. So the brief's "shuffle so the last group is not on top" is not needed for tile draw order, though it is harmless.

### Recommended command (full density at z12, ~2.5× thinning per zoom, group-blind)

Option A uses built-in deterministic systematic thinning (simplest, verified):

```sh
tippecanoe -o dots.pmtiles -l dots \
  -Z0 -z12 -B12 -r2.5 \
  -y gid -y l1 -T gid:int -T l1:int \
  -M 1500000 -m 12 \
  --no-tile-stats -P --force \
  dots-*.geojsonl.gz          # FlatGeobuf (.fgb) input also works for option A and reads in parallel
rc=$?; [ "$rc" -eq 0 ] || { echo "tippecanoe incomplete (exit $rc)"; exit 1; }   # 100 = tiles incomplete
```

Option B, if strictly random (seeded) thinning is wanted: write `"tippecanoe":{"minzoom":m}` per dot (computed as above from the dot's seed), then run the same command with `-r1` in place of `-B12 -r2.5`. The input must be GeoJSON or GeoJSON-seq.

Do **not** add `-as`, `-ad`, `-aC`, `-g` or `--drop-denser`. Check the densest tiles with `tippecanoe-decode dots.pmtiles 12 X Y`. At z0 the world has about 82M / 2.5^12 ≈ 4,900 dots.

## 5. Brief claims checked

### Section 13: "Facts to verify first" (global-scope items)

| Claim | Verdict | Detail |
|---|---|---|
| WorldPop offers a constrained 100 m global grid | **CONFIRMED (with caveat)** | R2025A v1 is constrained 100 m, annual 2015–2030, for all 242 countries, CC BY 4.0. It comes per country (no 100 m global mosaic), is labelled alpha, and has no 100 m unconstrained version. |
| SIDE covers a few dozen low and middle income countries | **PARTLY** | 47 countries overall, but **ethnic maps for only 31**. Data years are 1986–2014. CC BY-NC 4.0. Exact list in section 3. |
| IPUMS International allows publishing derived aggregates | **PARTLY** | Publishing "research results" in scholarly papers and research reports is permitted. Use is limited to scholarly or educational purposes, commercial use is prohibited, redistribution is prohibited, and other uses need written NSO approval. A public web map is not covered explicitly, so get written confirmation. |
| The CIA World Factbook may no longer be updated | **CONFIRMED (stronger)** | Discontinued 2026-02-04. The official site and archives now redirect to a farewell notice. Use a Wayback or third-party archive of the 2025 edition. |
| tippecanoe can thin points by a fixed random rate per zoom | **PARTLY** | A fixed rate per zoom, yes (`-r`, default 2.5, with `-B`). It is **not random**: it is a deterministic systematic sample along the spatial index. It is group-blind, and shuffling input has no effect. True randomness needs per-feature `tippecanoe.minzoom` with `-r1` (GeoJSON only). |
| A thinning factor of 2.5 per zoom looks right | **COULD NOT VERIFY** | Needs real data. Note that 2.5 is tippecanoe's default. |
| Other section 13 facts (US DHC-A, China, Indonesia, Kenya, Russia, South Africa, Germany, India, 1,000–2,000 leaves) | not in scope | Country-level or taxonomy checks, not covered by this global verification. |
| Open decision "Population grid: WorldPop constrained, GHS-POP fallback" | **Feasible** | Both open, CC BY 4.0. GHS-POP 100 m is R2023A (not residential-constrained). |

### Section 6: Global datasets table

| Brief claim (row) | Verdict | Detail |
|---|---|---|
| WorldPop: population grid at 100 m | **CONFIRMED** | R2025A, 3 arc-sec, constrained |
| GHS-POP: alternative grid; check latest epoch | **CONFIRMED** | R2023A, epochs to 2030 (2025 modelled), 100 m |
| GHS-SMOD: same release as GHS-POP | **PARTLY** | Same release (R2023A), but **1 km only**. A newer WUP-DEGURBA R2025A (1 km) also exists. |
| geoBoundaries: per-country licence | **CONFIRMED** | v8.0. Mix of CC BY, IGO, PD, **ODbL and CC BY-SA (share-alike)**. ADM2 missing for 54 entities (none in the top 51). |
| GADM: licence restricts redistribution | **CONFIRMED** | v4.1, non-commercial, no redistribution without permission. v5 due January 2027. |
| IPUMS-I: ethnicity, language and religion by second-level unit for many Tier 2 countries; registration | **PARTLY** | Registration and review confirmed. Per-sample GEO2 and variable availability not checked. |
| UN DESA migrant stock: latest revision | **CONFIRMED** (S) | 2024 revision. un.org returns 403 from here. |
| EPR/GeoEPR: politically relevant groups only | **CONFIRMED** | Latest EPR 2021 (to 2021). **CC BY-NC-SA 4.0**, not mentioned in the brief. |
| GREG: from a 1964 Soviet atlas | **CONFIRMED** (the atlas is F, the year is M) | No licence stated. |
| Murdock map digitised, dates from 1959 | **CONFIRMED** | Nunn v2 (Feb 2025) on the UBC site. No licence stated. |
| DHS: registration; clusters displaced a few km | **CONFIRMED** | Up to 2 km urban and 5 km rural (1% up to 10 km). GPS data needs an extra terms acceptance. Publications must not identify communities; no redistribution in tools or dashboards. |
| SIDE: ready-made ethnic share rasters from DHS | **CONFIRMED** | ~1 km rasters. See coverage. |
| Afrobarometer: geocoded versions access | **CONFIRMED (restricted)** | Request form. Geocoded only for R1–6 (1999–2015). |
| LEDA: still maintained | **WRONG** (effectively) | Last commit June 2024, v0.2. Usable but dormant. |
| Joshua Project: licence check | **CONFIRMED as a problem** | Non-commercial, revocable, no substantial reproduction without permission, attribution required. |
| Glottolog: open licence | **CONFIRMED** | CC BY 4.0, v5.4 |
| Wikidata: no constraints | **CONFIRMED** | CC0 |
| CIA World Factbook: may not be published; use an archived edition | **CONFIRMED** | Discontinued Feb 2026. Official archive removed. |
| Natural Earth, Protomaps: no constraints | **PARTLY** | Natural Earth is public domain (v5.1.2). Protomaps tiles need **OpenStreetMap attribution** (ODbL Produced Work). The planet is about 140 GB, so extract and self-host. |

### Sections 7–8 (tool claims)

| Claim | Verdict | Detail |
|---|---|---|
| Python with geopandas, rasterio, numpy, pyarrow, DuckDB | **CONFIRMED** | All install from wheels on Python 3.13 |
| tippecanoe writing a single PMTiles file | **CONFIRMED** | v2.82.0 (main). `-o x.pmtiles` |
| Random, group-blind dropping keeps proportions; avoid density-based dropping | **PARTLY** | Built-in `-r` is group-blind and proportion-preserving (verified) but not random. Avoid `-as`, `-g`, `--drop-denser`. |
| No tile may hit the size or feature limit and be truncated | **Actionable** | tippecanoe silently lowers detail first, then exits with code 100 and a partial file. Use `-m 12` and check the exit code. Raise `-M`. |
| Shuffle all dots, or the last group is drawn on top | **PARTLY** | Not needed for tiles (draw order within a tile is spatial unless `-pi`). Harmless. |
| Constrained grid puts no people on water or empty land | **CONFIRMED** | WorldPop constrained mask plus water NoData |
| MapLibre GL JS with the PMTiles protocol | **CONFIRMED** | maplibre-gl **6.20.0** (ESM-only, WebGL2) and pmtiles 4.5.0 |
