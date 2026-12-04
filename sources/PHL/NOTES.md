# Philippines (PHL) — notes (census adapter, Tier 2a, 4 Dec 2026)

Until 4 Dec 2026 the Philippines was a Tier 4 model: national shares from `national_targets.csv`
(the PSA 2020 ethnicity release via the World Bank 2024 report) placed on GREG homeland polygons,
then moved by the `relocate_asia.csv` PHL rows. The owner has now downloaded the PSA workbook itself
(`data/raw/phl/fine/psa2020_ethnicity.xlsx`), so `adapter.py` builds the country from the census by
province and highly urbanised city. `national_targets.csv` is kept: the build only uses it if the
adapter leaves populated cells without a unit (fill_rest_with_model). The earlier notes are at the
end.

## Source

PSA, 2020 Census of Population and Housing, *Household Population by Ethnicity, Region, Province
and Highly Urbanized City* (sheet `Table`, 289 ethnicity columns after merging the duplicated
`Buhid Mangyan`) and *Table D. Household Population by Foreign Country of Citizenship* (sheet
`Country of Citizenship_w PH`, 256 countries + Philippines + not reported). Both sheets have the
same 135 rows: Philippines, 17 regions, 117 provinces/cities. Every row sums exactly to its
household population and the provinces/cities sum exactly to their region rows and to the national
108,667,043 (checked in `check_sheet`). The citizenship sheet calls Puerto Princesa "City of
Palawan" (same position and total).

## Units

116 units, from geoBoundaries PHL ADM3 (1,647 municipalities and cities, 2020) assigned to their
ADM2 province by representative point:

- the 16 NCR cities and Pateros (Manila = its 14 district polygons);
- 17 highly urbanised cities outside NCR plus Isabela City (listed separately in the table);
- 81 provinces = their ADM3 polygons minus those cities. Names that differ: Davao de Oro =
  "Compostela Valley"; Samar (Western Samar) = "Samar"; Maguindanao includes the "Cotabato City"
  ADM2 polygon, as the table's row does; Basilan excludes Isabela City (its own ADM2).
- The Special Geographic Area of BARMM ("Interim Province", 215,348 people in 63 barangays of six
  Cotabato municipalities) has no polygon; it is merged with Cotabato (the 2020 polygons put those
  barangays in Cotabato).

No rescale group: units average 0.94 M people, so each is matched to its own 2025 grid population.
PSA publishes municipal ethnicity tables only for some regions (CAR, MIMAROPA, Bicol), not in hand,
so there is no finer placement: inside a unit the dots follow the population grid.

## Crosswalk

`crosswalk.csv` is written by `python3 sources/PHL/adapter.py --crosswalk` from the tables in
`adapter.py` (`ETH`, `ETH_PREFIX`, `ETH_SUFFIX`, `SCOPED`, `FOREIGN_ETH`, `CITIZEN_ISO`):

- `ETH|<label>`: the default mapping of an ethnicity column. Sub-groups go to their existing leaf
  (Kalinga-*, Itneg/Tinguian-*, Manobo-*/Aromanen-*, Aeta/Agta/Dumagat-*, Mangyan groups,
  Ayangan/Tuwali -> Ifugao, Applai -> Kankanaey, Sama groups and Jama Mapun -> Sama-Bajau,
  Kolibugan -> Subanen, Tagakaulo -> B'laan and Malaueg -> Itawes (alt names in groups.yaml),
  Caviteño -> Tagalog, the Chavacano variants -> Zamboangueño).
- `ETH|<label>@<unit>`: overrides for one unit (see below).
- `CIT|<ISO3>`: the origin mix of each citizenship (pipeline.origin.origin_mix with PHL diaspora
  overrides), used for foreign ethnicities as below. Rewrite the crosswalk when the foreign mixes
  should follow newer builds of the origin countries.
- `dots validate` reports the three proposed leaf ids as unknown until they are merged.

Decisions worth knowing:

| Census category | People | Mapping | Why |
|---|---|---|---|
| Bisaya/Binisaya | 15,522,998 | aun.bisaya | census category, kept separate from Cebuano (8.68 M) |
| Other Local Ethnicity | 834,719 | Aklan → aun.aklanon (537,062 = 87.6% of Aklan); Zambales, Olongapo → aun.sambal (148,345 + 8,747); Butuan → aun.butuanon (13,040); elsewhere unk.no_response | the census lists no Aklanon, Sambal or Butuanon column; the residual sits where those groups live |
| Bukidnon | 135,839 | aun.bukidnon; Negros (59,374) → aun.negros_bukidnon (proposed); Panay (5,190) → aun.panay_bukidnon | three different peoples share the name |
| Ata | 34,553 | aun.manobo (Ata Manobo of Davao); Negros (7,783) → aun.aeta | Ata of Negros are Negritos |
| Batangan | 72,157 | aun.tagalog; in Mindoro (542) aun.mangyan | only 0.75% are in Mindoro; the rest are spread over Cavite, NCR, Rizal, Batangas: read as Batangueño Tagalogs, not Taubuid (low confidence) |
| Agta-Tabangnon | 92,571 | aun.aeta | Agta of Camarines Sur, Sorsogon, Albay |
| Yogad / Kamiguin | 35,777 / 23,649 | proposed aun.yogad / aun.kamigin | ≥ 20,000 and no leaf (`taxonomy/proposed/phl_new_leaves.csv`) |
| Swiss | 13,777 | unk.no_response | 1,304 Swiss citizens; spread over rural provinces (Bulacan 1,854): a coding slip |
| Spanish | 4,952 | seu.spanish | 1,391 Spanish citizens; the rest Filipinos of Spanish descent |
| Chinese | 102,577 | up to the unit's PRC/HK/Macao citizens (24,760 in all): CIT mixes; rest eas.han.unspecified | Chinese Filipinos: no cited dialect split found (mostly Hokkien by all accounts) |
| American, British, Indian, Japanese, South Korean … | 1,718–23,464 | CIT mix of that country | origin mix |
| Other Foreign Ethnicity | 25,129 | split by the unit's foreign citizens of countries without an ethnicity column (CIT mixes) | |
| Not Reported, Cotabateño | 18,590, 7,842 | unk.no_response | spread to the unit's mix |

Citizenship columns that cannot be real communities (Åland 7,345, American Samoa 2,726, British
Indian Ocean Territory 1,110, Akrotiri, Antarctica, Heard Island, French Southern Territories, US
Minor Outlying Islands, Turks and Caicos, St Vincent, Pitcairn, Cocos, Christmas, Svalbard, Norfolk,
Tokelau) are not used.

Small categories with no clear home, all under 20,000 (Isinai, Parananum, Molbog, Eskaya, Imalawa,
Ibukid, Langilan, Kaunana, Magkunana, Kailawan), go to aun.other_philippine_highland; Agutaynen to
aun.cuyonon. Tagakaulo (152,604) follows groups.yaml (alt name of B'laan) although its language is
Kalagan (Mansakan); moving it to aun.kalagan would be a taxonomy decision.

Indians (23,464) take India's national mix; the community is known to be mostly Sindhi and
Punjabi (Sikh), but no PHL diaspora override with a cited split exists yet.

## Proposed leaves

`taxonomy/proposed/phl_new_leaves.csv`: aun.negros_bukidnon (84,177), aun.yogad (35,777),
aun.kamigin (23,649). Until they are merged, `FALLBACK` in the adapter sends them to
aun.other_philippine_highland, aun.gaddang and aun.other_philippine_highland; the build's meta
lists the fallbacks used. No crosswalk change is needed after the merge.

## Overlays

The `relocate_asia.csv` PHL rows (Ilocano, Bikol, Hiligaynon, Cebuano, Waray, Tausug, Maguindanao,
Maranao, Boholano, Masbateño, Capiznon, Karay-a, Surigaonon, Zamboangueño) were written for the
national-only model. With province counts they are redundant or move people against the census;
docs/reports/city_detail/impl_phl.md lists what they still move and proposes dropping them. They
are not deleted here.

## Sources

- Philippine Statistics Authority, 2020 Census of Population and Housing, ethnicity and country of
  citizenship tables (workbook downloaded by the owner; psa.gov.ph blocks scripts):
  https://psa.gov.ph/content/ethnicity-philippines-2020-census-population-and-housing
- geoBoundaries gbOpen PHL ADM3 and ADM2 (NAMRIA, PSA, OCHA Philippines 2020), CC BY 3.0 IGO:
  https://www.geoboundaries.org/api/current/gbOpen/PHL/ADM3/

---

## Earlier notes (Tier 4 national targets, 1 Dec 2026)

`national_targets.csv` replaces the EPR 2021 sizes / homeland-map composition used by the Tier 4 model (audit 5, 1 Dec 2026). Shares sum to 1, so groups not listed get no one. A `unk.foreign_unspecified` row is filled by the build from UN DESA 2024 migrant stock.

Replaces the EPR 2021 sizes (which had 'Filipino, unspecified' 4.3%, Han 1.5% and equal synthetic splits for many indigenous peoples) with the PSA 2020 census ethnicity table. PSA blocks scripts, so counts come from the World Bank (2024) report 'No Data No Story: Indigenous Peoples in the Philippines', Appendix A, which lists every census ethnicity as a percent of four categories (IP 8.21M, IP-and-Muslim 1.25M, Muslim 5.87M, other 93.09M); category totals are derived from the counts the same report and the PSA release quote (Kankanaey 466,961; Sama Bangingi 124,635; Maguindanao 2,021,099; Tagalog 28,273,666). Sub-groups are folded into their existing leaf (Kalinga-*, Manobo-*, Itneg-*, Mangyan groups, Ayangan/Tuwali -> Ifugao, Applai -> Kankanaey, Agta/Dumagat -> Aeta, Sama groups, Kolibugan -> Subanen, Tagakaulo -> B'laan, Caviteño -> Tagalog, Chavacano variants -> Zamboangueño). Itawes, Bago, Bantoanon, Cagayanen, Davaweño and Panay Bukidnon use proposed leaves (taxonomy/proposed/east_se_asia_pacific_new_leaves.csv). 'Other local ethnicity' (0.77%, includes Aklanon, which the census does not list separately) and not reported go to `unk.no_response`. Foreign ethnicities 230,917: Chinese 102,577 to Han, the rest `unk.foreign_unspecified` (filled from UN stock). Chinese Filipinos who report a Philippine ethnicity are not shown as Han (EPR had 1.5%). Placement inside the country is unchanged (homeland map; see the audit 5 notes for the province-table request). The Philippine mix exported to Guam, Hong Kong etc. changes with this build.

Confidence: high (census counts), medium (sub-group folding). Rows marked 'estimate' in `source` are not from a published table. Ids from taxonomy/proposed/east_se_asia_pacific_new_leaves.csv need that proposal accepted before the build.

Sources:

- Philippine Statistics Authority (PSA), 2020 Census of Population and Housing, ethnicity (household population 108,667,043): https://psa.gov.ph/content/ethnicity-philippines-2020-census-population-and-housing (blocked to scripts)
- World Bank (2024), No Data No Story: Indigenous Peoples in the Philippines, Figures 5-6 and Appendix A Tables A1-A4 (based on PSA CPH 2020): https://thedocs.worldbank.org/en/doc/baa43cc91ec55266a538e9023c528bd7-0070062024/original/No-Data-No-Story-Indigenous-Peoples-in-the-Philippines.pdf
- PSA 2020 CPH, top ten foreign ethnicities (Chinese 102,577 of 230,917), via search extract of the PSA release

Before (docs/compositions.csv, 1 Dec 2026 build, after resolution) and after (targets, before resolution of unk.*/national-origin leaves):

| Before (docs/compositions.csv) | % | After (targets) | % |
|---|---|---|---|
| aun.tagalog | 25.75 | aun.tagalog | 26.48 |
| aun.bisaya | 13.74 | aun.bisaya | 14.28 |
| aun.cebuano | 7.73 | aun.ilocano | 8.05 |
| aun.ilocano | 7.73 | aun.cebuano | 7.99 |
| aun.hiligaynon | 6.87 | aun.hiligaynon | 7.92 |
| aun.bikol | 6.01 | aun.bikol | 6.51 |
| aun.filipino_unspecified | 4.29 | aun.waray | 3.78 |
| aun.waray | 3.43 | aun.kapampangan | 2.95 |
