# Lithuania (LTU) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

The register's ethnicity series replaces EPR sizes plus UN stock (Russian 7.8% on the map). Census 2021 for comparison: Lithuanian 84.6, Polish 6.5, Russian 5.0, Belarusian 1.0, Ukrainian 0.5, other/not stated 2.3; the 2025 register includes Ukrainian refugees and recent Belarusian arrivals. Two auditors quoted the same register figures (2025 and 2026); osp.stat.gov.lt blocks automated access, so they were not re-opened. Small groups (Latvians, Tatars, Roma, Germans …) are inside 'other' (2.18%) and spread to the area's mix; Jews are set by the Jewish overlay.

Confidence: high.

## Sources

- State Data Agency (Statistics Lithuania), resident population by ethnicity, 1 January 2025, as reproduced by the Department of National Minorities
- Statistics Lithuania, Population and Housing Census 2021 (range)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| eeu.lithuanian | 81.58 | eeu.lithuanian | 82.26 |
| eeu.russian | 7.77 | eeu.polish | 6.24 |
| eeu.polish | 6.53 | eeu.russian | 4.99 |
| eeu.ukrainian | 1.31 | eeu.ukrainian | 2.21 |
| eeu.belarusian | 1.14 | unk.no_response | 2.18 |
| nwe.english | 0.17 | eeu.belarusian | 2.12 |
| eeu.latvian | 0.14 |  |  |
| tms.kazakh | 0.13 |  |  |
| nwe.norwegian | 0.09 |  |  |
| tms.tatar.unspecified | 0.07 |  |  |

## Census adapter (city detail, 4 Dec 2026)

`adapter.py` replaces the Tier 4 model. `national_targets.csv` is kept: it now sets the national
totals that the census geography is raked to.

- **Units:** 60 municipalities, census 2021 (SDMX S3R778_GBS010301; 7 groups). IPF to the register
  shares (Lithuanian 82.26, Polish 6.24, Russian 4.99, Ukrainian 2.21, Belarusian 2.12, other + not
  stated 2.18%) with each municipality's census population kept. Raking factors: LT 0.972, PL 0.956,
  RU 0.994, BY 2.114, UA 4.384, other/not stated 0.93.
- **Other** (16,116): split by the national 60-ethnicity table (Jews 2,256 -> `mena.ashkenazi`,
  Tatars 2,251, Roma 2,142, Germans 1,977, Latvians 1,572, Armenians 1,125 ...), `crosswalk.csv`.
- **Inside municipalities** (`refine_fine`, after overlays): 553 populated elderships / city
  municipalities of the LT-Data layer CENSUS2021_SEN_GYV_SAV. Vilnius county's 105 elderships use
  the eldership x 7-group table (S3R778_GBS010504; two town elderships matched by population);
  elsewhere Lithuanians follow NAC_LT and every other group NAC_OTH.
- **Not used yet:** towns x 7 groups (S3R778_GBS010507; no town polygons) and the 1 km grid with
  Lithuanian / other (values < 10 published as 9).

### Verification (build 4 Dec 2026)
- Final totals vs the model build: Lithuanian +1.5%, Polish -0.9%, Russian -0.6%, Ukrainian -1.4%,
  Belarusian -2.4% (stage counts equal the targets; the final differences come from `resolve`
  spreading the not-stated 1.7% over municipal mixes instead of homeland classes; and the
  second-generation overlay no longer applies the UN DESA stock as a floor once the country has an
  adapter: 41,400 people added in the model build, 600 now). Model artefacts
  gone: English 0.18%, Norwegian 0.12%, Kazakh 0.14% (UN-stock / homeland residue) -> ~0.
- Vilnius city, 21 elderships: Polish share 7.4% (Žvėrynas) to 25.0% (Naujoji Vilnia), census 7.3
  to 26.4%; D across elderships, counts after overlays vs census: Poles 0.16 / 0.18, Russians 0.12 /
  0.13, Belarusians 0.18 / 0.18. From dots, the model build had Polish D 0.57 (Poles bunched on the
  edge of a homeland polygon) and 11.5% Poles in the city (census 15.4%); now 0.16 and 15.1%.
- Šalčininkai eldership 70% Polish, Medininkai 75%, Visaginas 38% Russian, Klaipėda city 16% Russian.
- Build 26 s, peak RSS 1.2 GB.
