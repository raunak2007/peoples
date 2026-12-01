# Displacement overlay (2026)

These files place people where they live in 2026, after the wars and displacement that happened since the population grid's base data were collected. The map's grid is WorldPop Global2 R2025A, 100 m, constrained (`data/raw/worldpop/<iso3>_pop_2025.tif`). Everything here was compiled on 2026-12-01.

| File | What it holds |
|---|---|
| `region_population_2026.csv` | 2026 population per ADM1 region (geoBoundaries gbOpen `shapeName`) for 8 countries, plus optional national totals (`admin1_name = *`) |
| `camps.csv` | 248 refugee and IDP camps, settlements and site clusters with at least 5,000 residents, with coordinates, radius and origin ethnic mix |
| `refugees_by_country_2026.csv` | 158 host-origin pairs of refugees, asylum-seekers and others in need of protection (at least 20,000 people per pair) for flows that post-date most censuses |

Raw inputs are in `data/raw/displacement/`. `data/` is git-ignored, so every source URL is listed below and in the `url` column.

## 1. Does the WorldPop 2025 grid reflect war displacement? No.

The grid was summed by geoBoundaries ADM1 polygon using rasterio (`data/raw/displacement/zonal_*.json`). In every country checked, the regional split follows pre-war census-based projections scaled to a UN WPP 2024 national total:

- **Ukraine:** each oblast equals its 1 Jan 2022 Derzhstat figure times 0.88. That includes Donetsk 3.56M, Luhansk 1.84M and Crimea 1.72M. No IDP or occupation effects are in the grid.
- **Sudan:** Khartoum is 10.4M and West Darfur 1.3M, the pre-war pattern. The grid total is 50.8M.
- **Yemen:** Marib is 0.50M, close to the 2004-census level. The roughly 1.6M IDPs in Marib are missing.
- **Syria, Lebanon, Haiti and Myanmar:** the regional shares are pre-crisis.
- **Myanmar:** Rakhine still counts the Rohingya who fled in 2017.

## 2. `region_population_2026.csv`

The columns are `iso3, admin1_name, population_2026, date, source, url, note`. `admin1_name` is the exact `shapeName` from `data/raw/displacement/geoBoundaries-<ISO3>-ADM1.geojson`, the gbOpen ADM1 files downloaded from `https://www.geoboundaries.org/api/current/gbOpen/<ISO3>/ADM1/`. Each `note` gives the grid value and the inputs. `pipeline/cells.py::adjust_population` already reads this format: named regions are scaled to their row, and a `*` row sets the national total that unnamed regions absorb.

| Country | Method | Rows | National total, grid to 2026 |
|---|---|---|---|
| UKR | Model: Derzhstat oblast population on 1 Jan 2022, minus registered IDPs by oblast of origin (Ministry of Social Policy via IOM DTM API, 30 Sep 2026), times a uniform "stayed or returned" factor s = 0.79, plus IOM DTM GPS Round 24 IDP stock by oblast (Jun 2026). The factor is solved so that government-controlled areas total 28.7M (Derzhstat and Institute of Demography 29M in Jul 2026; Libanova 28.5M in Oct 2026). Front-line and occupied oblasts are set explicitly: Donetsk government-controlled area 93.6k (Donetsk OVA, 1 Sep 2026) plus occupied about 1.7M; Luhansk about 1.25M; Zaporizhzhia 0.78M controlled plus 0.45M occupied; Kherson 0.18M controlled plus 0.25M occupied. Occupied figures are derived from Russian CEC voter registers (Jan 2025, discounted). Crimea and Sevastopol use Krymstat/Rosstat 1 Jan 2025. | 27 + `*` | 38.28M to **34.81M** |
| SDN | UNFPA/CBS COD-PS 2025 (reference 1 Jul 2025, already displacement-adjusted with DTM June 2025), updated with IOM DTM: change in IDPs hosted and IDPs by state of origin, 25 Jun 2025 to 27 Oct 2026, plus 60% of DTM returnees from abroad | 18 (Abyei unchanged) | 50.85M to **48.2M** |
| SYR | IOM DTM Syria Baseline Round 20 (Sep 2026). Governorate shares of community-level totals (residents, IDPs, IDP returnees and arrivals from abroad) are applied to the grid total; the DTM's own sum of 28.4M looks high | 14 | unchanged (25.17M) |
| LBN | Grid, minus IDPs still displaced by district of origin (DTM R112, 12 Aug 2026), plus IDPs hosted (destination split assumed), plus the change in displaced Syrians (LRP 2025 1.50M to 0.953M in Jul 2026). Nabatieh uses the DRM "people remaining" count (16 Aug 2026) | 9 | 5.83M to **5.39M** |
| HTI | Grid plus net inter-department IDP flows (DTM Haiti baseline R14, June 2026, 1.49M IDPs) | 10 | unchanged |
| YEM | CSO 2025 district estimates including IDPs (the "current estimated population" in the HNRP 2025 dataset). Shares are applied to the grid total because CSO's 34.9M is far below UN WPP's 41.2M | 22 | unchanged (41.18M) |
| SSD | NBS/UNFPA COD-PS 2025, plus about 450k arrivals from Sudan in 2025-26 (UNHCR Sudan situation: 1.40M arrivals by 16 Nov 2026), allocated to Upper Nile, Unity, Northern Bahr el Ghazal and others | 10 | 12.07M to **13.75M** |
| MMR | Rakhine about 2.6M: 2014 enumerated 2.10M plus about 0.5M Rohingya remaining. A `*` row keeps the grid total so other states absorb the difference | 1 + `*` | unchanged |

**Biggest corrections (grid to 2026):**

| Country | Region | Grid | 2026 |
|---|---|---|---|
| SDN | Khartoum | 10.41M | 7.44M (COD-PS Jul 2025: 5.41M; about 1.6M returned since) |
| SDN | West Darfur | 1.31M | 0.43M (Masalit exodus to Chad) |
| SDN | South Darfur | 4.81M | 3.87M |
| SDN | North Darfur | 2.48M | 3.14M (Tawila holds 710k IDPs) |
| UKR | Donetsk | 3.56M | 1.79M (government-controlled part only 94k) |
| UKR | Luhansk | 1.84M | 1.25M |
| UKR | Kherson | 0.88M | 0.43M |
| UKR | Kharkiv / Zaporizhzhia | 2.28M / 1.44M | 2.01M / 1.23M |
| UKR | Dnipropetrovsk | 2.71M | 2.88M (587k IDPs) |
| YEM | Marib | 0.50M | 2.09M |
| SYR | Rural Damascus | 3.49M | 5.35M (2.2M IDPs) |
| SYR | Idleb | 1.69M | 2.35M |
| SYR | Aleppo | 4.39M | 5.21M |
| SYR | Damascus | 2.38M | 1.69M |
| SYR | Al-Hasakeh | 1.84M | 1.23M |
| MMR | Rakhine | 3.27M | 2.60M |
| HTI | Ouest | 4.37M | 3.69M (672k left for other departments) |
| LBN | Nabatieh | 0.40M | 0.28M |
| LBN | Bekaa | 0.40M | 0.26M (Syrian returns) |
| SSD | Upper Nile | 1.44M | 1.90M |

Some Sudan, Syria and South Sudan differences, such as North Kordofan 2.19M to 3.26M and East Darfur 1.50M to 2.48M, come from a different baseline distribution (CBS/UNFPA versus WorldPop), not only from displacement. The official humanitarian baseline was preferred.

**Countries with no region rows, and why:**

- **DR Congo:** displacement in North Kivu, South Kivu and Ituri (about 5.4M IDPs) is mostly within provinces. Provincial totals change by less than 5%. Use `camps.csv` for sites.
- **Somalia:** the 2026 HRP district estimates (OCHA/UNFPA, 19.44M) match the grid region by region. The exception is Banadir (planning 3.29M, grid 1.92M) against Lower Shabelle (planning 1.66M, grid 3.02M). Their sums are identical, so the gap is a boundary artefact: the 2015 OSM Banadir polygon excludes Mogadishu's peri-urban IDP belt (Kahda, Dayniile, Garasbaley). Use the Mogadishu sites in `camps.csv` instead.
- **Ethiopia:** Tigray and Amhara displacement (about 1M IDPs) is within regions. The CSA 2026 COD-PS also sits 22M below UN WPP nationally, which is not a war effect. The gbOpen ETH ADM1 file is defective: it has 6 of 11 or more units, and Oromia absorbs Afar, SNNP and others.
- **Gaza (PSE):** handled elsewhere.

**Boundary file defects:** gbOpen MMR ADM1 has only 12 units. It lacks Chin, Kayah and Nay Pyi Taw, and its Kayin polygon is broken (1.4 km²). Only Rakhine plus a `*` total are given, so the rest scale uniformly. gbOpen ETH ADM1 has the defect described above.

## 3. `camps.csv`

The columns are `iso3, camp_name, lon, lat, radius_km (1-5), population, date, origin_iso3, origin_group_ids, source, url, note`.

- `origin_iso3` is blank for IDP sites. It is pipe-separated where a site mixes nationalities. ESH means Western Sahara.
- `origin_group_ids` are taxonomy leaves with shares that sum to 1, for example `nsa.masalit:0.75|...`. All 248 rows were checked against `groups.yaml` leaves.
- Populations are rounded to the nearest 10.

**Data quality, from strongest to weakest:**

1. **Exact (UNHCR Operational Data Portal, settlement level, 31 Oct 2026):**
   - Bangladesh: the 32 Cox's Bazar camps and Bhasan Char (1.16M Rohingya)
   - Kenya: Kakuma, Kalobeyei and the Dadaab camps
   - Ethiopia: Dollo Ado, Jijiga, Bokh and Alemwach
   - Tanzania: Nyarugusu
   - Rwanda camps (Mahama coordinates are approximate)
   - Burundi camps
   - DRC: Lusenda and Mulongwe
   - Niger: Intikane, Abala and Ayourou
   - Mauritania: Mbera (118,722)
   - South Sudan refugee camps: Maban, Pamir, Ajuong Thok, Yida, Wedweil, Gorom, Makpandu and North Renk
   - Jordan: Za'atari (43k) and Azraq (30k)
   - Uganda: settlements use the portal's district totals, which match settlements one to one (Bidibidi 211k, Rhino Camp plus Imvepi 282k, Nakivale 276k, Adjumani split into 3 clusters, Kiryandongo 165k, Kyangwali 159k, Kyaka II, Rwamwanja, Palorinya and Palabek)

   The crawl is saved in `data/raw/displacement/camps/unhcr_portal_sublocations_2026-12-01.json`.
2. **Locality data:**
   - Sudan IDP concentrations come from DTM locality totals (27 Oct 2026): Tawila 710k, the Kalma/Beliel area, Otash/Dereige and Zalingei camps.
   - Syria IDP tent concentrations: 38 communities in north-west, north and Raqqa with at least 5,000 IDPs in tents (DTM Baseline R20, Sep 2026, exact coordinates).
   - Somalia IDP clusters (Mogadishu, Baidoa, Kismayo and others) take an assumed share of UNHCR's regional IDP stock (Oct 2026).
   - Gambella, Benishangul and Afar camps in Ethiopia, and the White Nile camps in Sudan, split UNHCR regional totals by approximate camp shares.
3. **Approximate (best recent published figure, about ±30%; flagged in `note`):**
   - eastern Chad camps (Adré, Farchana, Gaga, Ourang, Metché, Arkoum, Alacha, Aboutengué, Treguine, Bredjing, Kouchaguine-Moura, Iridimi, Touloum, Am Nabak, Milé, Kounoungou, Oure Cassoni, Goz Amer, Djabal) and southern Chad CAR camps. Camp-level Chad data was not retrievable; the total of about 1.06M is consistent with 1.37M Sudanese refugees in Chad, some of whom are outside camps.
   - Cameroon: Minawao and the CAR refugee sites
   - Tindouf Sahrawi camps: UNHCR planning figure 173,600, dated 2018
   - Kurdistan Iraq Syrian-refugee camps, and Duhok Yazidi IDP camps (2024 figures; closures are under way)
   - Palestinian camps in Lebanon, Jordan and Syria (UNRWA camp profiles)
   - Thailand border camps (The Border Consortium)
   - South Sudan IDP and PoC sites (Bentiu, Malakal, Juba)
   - Myanmar: Sittwe Rohingya camps
   - Yemen: Al-Jufainah
   - DRC: Ituri sites
   - Ethiopia: Shire IDP sites
   - Syria: al-Hol

Coordinates come from the portal, the DTM, or OpenStreetMap Nominatim (`data/raw/displacement/camps/nominatim_geocodes_2026-12-01.json`). Rows marked "Coordinates approximate" were placed by hand.

**Excluded on purpose:**

- Zamzam and Abu Shouk (Sudan): emptied or overrun in 2025.
- Goma IDP sites (DRC): dismantled after M23 took Goma in Jan-Feb 2025.
- Turkey's temporary accommodation centres: most closed; remaining population small and unclear.
- Pakistan's Afghan refugee villages: being closed or deported.
- Haiti IDP sites: within the same city and the same ethnicity. The Port-au-Prince sites hold 220k; the region file handles the inter-department moves.
- Maiduguri camps (Nigeria): closed by Borno State.
- Urban caseloads such as Kampala, Nairobi, Amman and Cairo: these belong to the refugees file.

## 4. `refugees_by_country_2026.csv`

The columns are `iso3_host, origin_iso3, people, date, source, url, note`.

- **Ukrainians in the EU and EFTA:** Eurostat `migr_asytpsm`, beneficiaries of temporary protection, latest month per country (Sep or Oct 2026; EU27 total 4.30M). Examples: Germany 1.27M, Poland 0.85M, Czechia 0.39M, Spain 0.27M.
- **All other pairs:** the UNHCR Refugee Data Finder API, mid-year 2026 (`year=2026`). The count is refugees plus asylum-seekers plus other people in need of international protection. That last category is how R4V and government counts for Venezuelans enter, for example Colombia 2.84M and Peru 1.63M. Origins: SDN, UKR, SYR, VEN, AFG, MMR, SSD, COD, SOM, CAF, ERI, BDI, MLI, NGA, BFA, ETH, HTI, NIC, IRQ, YEM and CMR.
- Notes flag known undercounts:
  - Sudanese in Egypt: about 0.85M registered, against the government's 1.5M claim, after large returns.
  - Afghans in Iran (1.55M counted against 3.42M of concern) and in Pakistan (1.07M): both countries deported or returned more than 1.5M Afghans in 2024-25.
  - Myanmar nationals in Thailand: 80k refugees, plus millions of migrant workers who are not counted.
  - Ukrainians in Russia: 80k per UNHCR, against much higher Russian claims.

The raw API dumps for 2025 and 2026 are in `data/raw/displacement/unhcr/`.

## 5. Recommended method

1. **Region reweighting** (already implemented in `pipeline/cells.py::adjust_population`): scale cells in each named ADM1 region to `population_2026`, and scale unnamed regions to the remainder of a `*` row. This uses the geoBoundaries files in `data/raw/displacement/`. Apply it before ethnic allocation, so that regional census or survey shares multiply the corrected totals.
2. **Camp placement:** run this after step 1, for each camp:
   1. Take the cells within `radius_km`, or the nearest populated cells if none exist (camps such as Tindouf may be missing from a constrained grid).
   2. Raise their population to `population`, spread in proportion to the existing cells (or evenly if empty).
   3. Remove the same number of people from the rest of the same ADM1 region, so the region total from step 1 is kept. For refugee camps that arrived after 2023 in a country with no region row (Chad, Uganda, Kenya, Ethiopia, Bangladesh), take them from the rest of the country instead.
   4. Treat Tindouf as additive. The Sahrawi camps are not in Algeria's census-based totals in a stable way.
   5. Colour the camp population by `origin_group_ids` instead of the host's regional mix.
   6. The camp clusters are larger than 5 km in reality (Bidibidi, Tawila, Baidoa, Mogadishu). Consider tapering the density with distance.
3. **Refugees outside camps:** for each host and origin pair, subtract the people of that origin already placed in camps in that host (match `camps.csv` `origin_iso3`). Distribute the remainder over the host's cells, weighted toward the urban areas where refugees actually live: Turkey's southeast provinces and Istanbul for Syrians; Cairo and Giza for Sudanese (UNHCR portal: Giza 563k, Cairo 324k); Tripoli and Kufra for Sudanese in Libya; Bogotá, Cúcuta and Lima for Venezuelans; the big German and Polish cities for Ukrainians. Use the origin country's national mix of groups. Also check `taxonomy/overlays/second_generation.csv` and `national_origin.csv` so the same people are not counted twice where a census already records foreign-born residents. Most European censuses date from 2021-22, so Ukrainians under temporary protection are new; Turkey has no ethnic census.
4. **Order:** region weights, then camps, then out-of-camp refugees, then the existing ethnic overlays. Record each step in the source panel. The UKR occupied-area figures and the approximate camps are low confidence and should say so.

## Caveats

- **Ukraine:** the "stayed or returned" factor is uniform across oblasts. Emigration was probably higher from the east and from Kyiv. Mobile-data claims of 3-3.5M for Kyiv city are higher than the model's 2.53M. Occupied-territory figures depend on Russian administrative data and are unverifiable.
- **Sudan:** the 60% share of returns from abroad that are counted after July 2025 is an assumption. COD-PS West Darfur (0.37M in Jul 2025) is very low. New refugee outflows after July 2025 (El Fasher to Chad, Kordofan to South Sudan) are not subtracted; they total under 0.2M.
- **Lebanon:** the destination split for the 329k IDPs still displaced is assumed. LRP's own district totals for South Lebanon look inconsistent with its 2025 baseline, so only deltas were used.
- **Syria and Yemen:** only shares are used, so if the true national total differs, the regional totals scale with it.
- **The 2026 escalations:** Lebanon (spring-summer 2026) and El Fasher (Oct 2025) change month to month. All dates are in the `date` column.

## Sources (main)

- geoBoundaries gbOpen ADM1 (William & Mary geoLab), current release (build Nov 2026)
- Ukraine:
  - Derzhstat, Чисельність наявного населення на 1 січня 2022 (data.gov.ua)
  - IOM DTM Ukraine GPS Round 24, IDP and returnee estimates (HDX `ukraine-idp-estimates`)
  - Registered IDPs (HDX `ukr-iom-dtm-from-api`)
  - Donetsk OVA via Radio Svoboda (29 Sep 2026)
  - Ukrainska Pravda / Libanova (28.5M, Oct 2026)
  - Verstka (Russian CEC voter counts, Jan 2025)
  - Krymstat
- Sudan: UNFPA/CBS COD-PS 2025 (HDX `cod-ps-sdn`); IOM DTM Sudan Mobility Update 19 (25 Jun 2025) and Displacement Snapshot 11 (27 Oct 2026), HDX `sudan-displacement-situation-countrywide-idps-iom-dtm`
- Syria: IOM DTM Syria Baseline Round 20, Sep 2026 (HDX `syrian-arab-republic-displacement-data-iom-dtm`)
- Lebanon: LRP 2027 Population Package, 15 Aug 2026 (HDX `lebanon-population-estimates-and-displacement-figures`), which bundles IOM DTM R112 and DRM
- Haiti: IOM DTM Haiti baseline (MSLA) Round 14, Jul 2026 (HDX `haiti-displacement-idps-baseline-assessment-iom-dtm`)
- Yemen: CSO and OCHA 2025 population estimates (HDX `yemen-population-estimates`)
- South Sudan: NBS/UNFPA COD-PS 2025 (HDX `cod-ps-ssd`)
- Somalia: OCHA/UNFPA 2026 HRP district estimates (HDX `cod-ps-som`)
- Ethiopia: CSA COD-PS 2026 (HDX `cod-ps-eth`)
- Myanmar: UN COD-PS 2023 (HDX `cod-ps-mmr-archived`)
- Camps and refugees: UNHCR Operational Data Portal (data.unhcr.org), UNHCR Refugee Data Finder API (api.unhcr.org, mid-2026), Eurostat `migr_asytpsm` (Oct 2026), UNHCR Eastern Chad Flash Update #44 (Feb 2026), UNRWA camp profiles, The Border Consortium, OpenStreetMap Nominatim (geocoding)
