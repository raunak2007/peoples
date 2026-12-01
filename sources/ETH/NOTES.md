# Ethiopia (ETH)

## Source

CSA 2007 Population and Housing Census, regional Statistical Reports, Table 3.1
"Population by Urban-Rural Residence, Sex, and Ethnic Group: 2007". The table is printed for each
region and for every zone and special wereda (Addis Ababa: every sub-city). All reports were fetched
from the World Bank Microdata Library (catalog 2747, related materials); the CSA/ESS hosts
(statsethiopia.gov.et, ess.gov.et) are unreachable from this machine.

- Parsed with `pdftotext -layout`; the adapter regenerates `data/raw/eth/txt/*.txt` if missing.
  Panels are found by their "All Groups" line (panels begin mid-page). Every panel's rows add up
  to its "All Groups" total exactly; the adapter checks this on every run.
- 93 categories, including "Other Ethiopian National", "From different Parents" and six
  citizenship categories (Eritrean, Djiboutian, Somalian, Kenyan, Sudanese, Other Foreigners).
- **Tigray**: the World Bank file for the Tigray report (resource 39218) is 1.5 MB of zero bytes
  (checked twice, also via the pdf-stream URL). Tigray therefore comes from the regional panel of
  the national report (39211) as one unit; the Wayback Machine is blocked by the egress policy.
- The national report's "Especial Enumeration Area" panel (96,754 people with no region) is left
  out. Census population used: 73,654,178 of 73,750,932.

## Units and boundaries

88 units: 2007 zones and special weredas, Addis Ababa sub-cities, Tigray, Harari, Dire Dawa.
geoBoundaries ETH ADM2 (2016) has only 64 features with wrong names in places (Addis-area zones
labelled "Jimma", "West Arsi") and gaps in the south, so boundaries are rebuilt from the OCHA
COD-AB woredas (HDX, 2024/25, 1,148 woredas with parent zone codes) dissolved back to 2007 zones:

- Zones split after 2007 are merged back: North Gondar = North + Central + West Gondar; West Gojjam =
  West + North Gojam + rural Bahir Dar admin; Ilu Aba Bora = Ilu Aba Bora + Buno Bedele;
  Bale = Bale + East Bale; Gurage = Guraghe + East Guraghe + Kebena + Mareko special woredas;
  Kembata Timbaro = Kembata + Tembaro special; Sidama region (minus Hawassa) = Sidama zone;
  South Omo = South Omo + Ari; Gamo Gofa = Gamo + Gofa; Bench Maji = Bench Sheko + West Omo;
  Liben (Somali) = Liban + Daawa; Fik = Nogob + Erer (except Salahad -> Gode).
- East Borena and West Guji woredas are assigned back to Borena, Guji or Bale one by one (2016
  geoBoundaries overlap, which matched for these).
- Afar Mahi/Zone 6 woredas: Gerani -> Zone 1; Kilalu, Sibaybi, Yangudi -> Zone 3 (area overlap).
- Towns that were 2007 special zones/weredas are carved from current woredas: Bahir Dar, Adama,
  Jimma, Burayu, Pawe, Argoba, Hawassa.
- Shager City (2022) woredas other than Burayu: each goes to the 2007 Shewa zone it shares the
  longest border with (computed at run time).
- Merged 2007 units: Konso + Derashe special weredas (Alle special woreda was cut from both);
  Bole + Yeka sub-cities (Lemi Kura was cut from both).
- Contested areas 1-3 of the COD-AB (Western Tigray, Tselemti, Raya) were Tigray in 2007 and go to
  Tigray.

Zones are large, so counts are placed inside each zone by GREG homelands
(`model_regions`, D-020); zone totals are exact.

## Crosswalk

Self-identification ("ethnic group" coded from the list of nations and nationalities).
Uncertain small categories: Bacha, Qechem and Gedicho -> horn.other_omotic; Donga and Mashola
-> horn.other_cushitic_other (from their location; low confidence); Gebato, Mere, She, Werji,
Guagu (zero) -> horn.other. "From different Parents" (36,524) -> horn.ethiopian_unspecified
(a mixed-Ethiopian leaf would be better). Sudanese citizens (10,333, 2007, mostly refugees in
Benishangul-Gumuz and Gambella) -> nsa.unspecified (a `nsa.sudanese_unspecified` leaf would be
better). Other Foreigners -> unk.foreign_unspecified.

## Verification (build 2026-12-01)

1,337,624 dots; still_unlabelled_pop 0; IPF error 0.

| group | build share | census share | diff (pp) |
|---|---|---|---|
| Oromo | 38.2 | 34.4 | +3.8 |
| Amhara | 23.6 | 27.0 | -3.4 |
| Somali | 5.8 | 6.2 | -0.3 |
| Tigrayan | 6.0 | 6.1 | -0.0 |
| Sidama | 4.3 | 4.0 | +0.3 |
| Gurage | 1.9 | 2.5 | -0.6 |
| Wolaita | 2.0 | 2.3 | -0.3 |

The Oromo/Amhara differences come from rescaling each zone to the 2025 WorldPop grid: zone
totals are exact, but the grid grew the Oromia and SNNP zones faster than the Amhara zones and
Addis Ababa since 2007 (see the zone ratios below). This is the intended behaviour (counts are
scaled to the grid per unit), not a crosswalk error; the 2007 shares cannot be reproduced exactly
after 18 years of differential growth. Gurage's lower share follows from Addis Ababa's and the
Gurage zone's below-average grid growth.

2025 grid population / 2007 census population by region (units dissolved to regions):
Addis Ababa 1.67, Afar 1.55, Amhara 1.53, Benishangul-Gumuz 2.60, Dire Dawa 2.20, Gambella 2.21,
Harari 3.54, Oromia 2.00, SNNP 1.83, Somali 1.69, Tigray 1.80 (national 1.82). Extreme units:
Shinile (Siti) 0.63, Afar Zone 4 0.69, Fik 0.71, Yem 0.72 (grid below the 2007 count: the 2007 Somali
counts are disputed and some woredas moved); Mao-Komo 6.08, Warder 3.93, Harari 3.54, Kelem Welega
3.40 (refugee camps, mining areas and boundary drift). No unit lacks grid population.

## Stale

`stale: true`: 2007 data; displacement since 2020 (Tigray war, Amhara and Oromia conflicts,
Benishangul-Gumuz) and the 2019-2023 regional reorganisation are not reflected.
