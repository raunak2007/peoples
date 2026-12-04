# Russia (RUS) notes

## Source and mirror
- Rosstat VPN-2020 (census held Oct-Nov 2021), volume 5, table 1 "Национальный состав
  населения", one sheet per federal subject (`Tom5_tab1_VPN-2020.xlsx`).
- rosstat.gov.ru, web.archive.org, archive.ph and demoscope.ru are unreachable from this
  machine (TLS chain from the Russian Trusted Root CA / connection resets). The file was taken
  from a public GitHub repository (advaitsridhar/DemographicMap, `data/raw/russia/`) that
  checked in the Internet Archive capture 20250105165828 of the Rosstat URL (its fetch script
  documents the capture). Labelled `mirror`; publisher remains Rosstat.
- Authenticity checks: workbook metadata (Rosstat staff, created 2022-10-21, modified
  2023-04-21); 88 sheets (RF, 85 subjects, Arkhangelsk and Tyumen with their AOs); national
  totals 147,182,123 all / 130,587,364 stated / 16,594,759 not stated; Russians
  105,579,179 = 80.85% of stated, matching the verification notes. Every sheet passes:
  groups sum to "stated", stated + not stated = total.
- If the owner can download the file from Rosstat directly, compare the SHA-256.

## Table structure
- Indent-1 rows are nationalities; indent-2 rows are sub-groups **included** in the row above
  (e.g. Cossacks and Pomors inside Russians, Kryashens inside Tatars, Andi peoples inside
  Avars). Verified on the national sheet: indent-1 rows + other + "no nationality" = stated
  exactly. The adapter subtracts listed sub-groups from their parent.
- Two sheets (Ingushetia, Krasnoyarsk) have an extra OLAP-code column; detected automatically.

## Units
- 83 federal subjects (geoBoundaries RUS ADM1 = OSM 2017, matched on ISO 3166-2). Arkhangelsk
  and Tyumen use the "без АО" sheets; Nenets, Khanty-Mansi and Yamalo-Nenets are read
  separately. Crimea (1,934,630) and Sevastopol (547,820) are not used because WorldPop places
  them in Ukraine's grid; total used 144,699,673.
- Placement inside each subject is modelled (`model_regions`, D-020). Municipal tables exist
  only on ~85 regional Rosstat sites (unreachable).

## Residuals (decision 6 default)
- Not stated (16,594,759; 11.3%; includes 7,004,052 refusals) -> `unk.no_response`.
- "Other answers, not listed" (1,393,685) -> `unk.unclassifiable_response`.
- "No nationality" (542,201) -> `unk.national_identity_only`.

## Crosswalk choices
- Andic and Tsezic sub-groups of Avars -> `iac.avar` (Avar alt names include Andi, Tsez);
  Archi, Bezhta, Ginukh, Hunzib -> `iac.other_north_caucasian` (named there).
- Mishars -> `tms.tatar.unspecified` (no leaf); Nagaibaks -> `tms.tatar.kryashen` (a Kryashen
  community counted separately); Karagash (Nogai sub-group) -> `tms.tatar.astrakhan` (alt name).
- Jews -> `mena.jewish_unspecified` (no split); Krymchaks -> `mena.other_jewish`.
- Eskimos -> `ind.yupik`; Aleuts -> `ind.unangan`; Central Asian Gypsies -> `eeu.dom` (low).
- Cubans -> `edn.blanco_cub` (majority L1, low); national-origin answers (Americans, Afghans,
  Indians, Pakistanis, Chinese) to the country's unspecified leaves.
- Leaves wanted: `tms.tatar.mishar`, `tms.tatar.nagaibak`, Andic/Tsezic peoples as L4 under Avar.

## Build memory
Russia's WorldPop grid is 48,924 x 432,000 cells (it spans the antimeridian), so the
pipeline's 2,048-row blocks in `load_cells` and `rasterize_labels` allocate ~3.5 GB each; the
first two builds were OOM-killed while loading cells. The adapter uses `lean_regions.py` (same
file as sources/CHN; see CHN/NOTES.md) with 256-row blocks, which also writes the cell cache
that `build_country` then reads. Pipeline fix: make `BLOCK_ROWS` depend on raster width.

## Audit 5 (1 Dec 2026)

Census 'Turks' (115,654 incl. Crimea) now map 97.4% to Meskhetian Turk and 2.6% to Turkish: Rosstat 2021 vol. 5 table 1 by subject puts them in the Meskhetian (Ahiska) settlement areas (Rostov 40,450, Kabardino-Balkaria 16,860, Stavropol 12,724, Krasnodar 8,070, Volgograd 5,063, Kalmykia 3,949 …), with 3,034 in Moscow, Moscow Oblast and St Petersburg (kept as Turkish citizens). Rejected: separate leaves for Andi (16,758), Tsez (14,881) and Hill Mari (14,077), below the 50,000 / 0.5% bar (they stay inside Avar and Mari). Proposed: rename `tms.tatar.unspecified` to 'Volga-Ural Tatar'.

## City detail (impl F, 4 Dec 2026): municipal and city-district units

`run()` now builds Russia from municipal tables (`municipal.py`); the subject-level GREG model is kept as
`run_subjects()`. See `docs/reports/city_detail/impl_f.md`.

- Source: VPN-2020 volume 5 municipal tables, compiled by pop-stat.mashke.org from the regional Rosstat
  sites (unreachable here). Re-fetched with each row's level kept from the HTML markup
  (`data/raw/rus/fine/popstat_vpn2021_levels/`, SHA-256 of every page in `sha256_html.txt`).
- Check against Rosstat: all 83 subject totals and "stated" totals equal table 1 of volume 5 exactly;
  nationality columns are within 0.0-0.6% of table 1 (the compilation counts two-nationality answers
  twice; each unit is scaled to its stated total). Independent city checks: Makhachkala (Dagestanstat via
  Wikipedia) total 623,254 equal, Avars 148,466 vs 148,244; Kazan Tatars 609,921 vs 608.5k (Tatarstanstat).
- Sub-groups (Kryashens, Siberian Tatars, Andi peoples, Cossacks ...) are not in the compilation: each
  nationality is split with its subject's table 1 sub-group shares (`subject_mix`).
- Units (2,798): municipal raions/okrugs (OSM admin_level 6 via Kontur Boundaries 2023-06-28; geoBoundaries
  ADM2 2017 for 30 leftovers; 3 tiny unmatched okrugs pooled), Moscow's 146 districts and poseleniya and
  St Petersburg's 109 of 111 municipal okrugs and towns (OSM admin_level 8; Kronstadt and okrug No. 75 stay in
  the city's rest unit), 266 city districts of 58 cities (OSM admin_level 9); the rest of a city okrug that its districts do not cover keeps the remainder.
- No GREG placement inside units any more: units are small enough that the census composition is used
  as is. Rescale group = federal subject (D-014), so subject totals before resolve equal the subject build.
- National totals after resolve move (Russians +0.7%, Komi -20%, Ukrainians -10%, Kazakhs -9%): the 16.4 M
  non-responses are now spread by their own municipality's stated mix. They are concentrated in big
  (Russian-majority) cities, so fewer of them become minority people than when they were spread by
  subject-wide classes. Before resolve, every group is within 0.4% of the subject build (Ukrainians +1.3%,
  Germans +1.8%: two-nationality answers).
