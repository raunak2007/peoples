# Poland (POL) notes

## Source
- GUS NSP 2021 national-ethnic identification workbook (v2, Dec 2023), TABL. 4 by powiat (TERYT
  codes). Rows per powiat: Ogółem, Polska, "Inna niż polska" (persons with any non-Polish
  identification), the non-Polish identities with >= 10 people, Nieustalona.
- Method: all identifications (+ unlisted remainder) scaled to the powiat population.

## Boundaries
- geoBoundaries ADM2 (OSM 2017) mixes Polish and English names; 13 aliases (e.g. "Lipno County",
  "Colberg County", "powiat jeleniogórski" -> karkonoski). All 380 matched.

## Crosswalk
- 225 rows; national-origin answers to country leaves (low/medium confidence); "bez przynależności"
  -> unk.national_identity_only; supranational ("European") -> nwe.european_unspecified;
  Boyko and Hutsul -> eeu.ukrainian (low; leaves wanted); Wilamowian -> eeu.other.
- Leaves wanted: eeu.boyko, eeu.hutsul (currently eeu.ukrainian, low confidence).

## Verification (build 2026-12-01)
- Polish 96.6%, Silesian 1.37%, Kashubian 0.39%, German 0.35%, Ukrainian 0.21%. Source shares
  of identifications/population: Polish 98.8%, Silesian 1.57%, Kashubian 0.47%, German 0.38%.
  Differences come from splitting dual identities (rule: k groups get 1/k).
