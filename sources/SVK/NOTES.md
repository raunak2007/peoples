# Slovakia (SVK) notes

## Source
- scitanie.sk's download pages have no municipal nationality file (the "Štatistický lexikón obcí"
  CSVs lack nationality; the extended results are SAS VA reports; data.statistics.sk is
  unreachable from here). The census ArcGIS portal (gis.scitanie.sk) serves the same results as
  feature layers: layer 34 = nationality by LAU2 with polygons. Fetched as GeoJSON in two pages
  (2,000 + 927 features). Categories sum to the total in every unit; total 5,449,270.
- National table `narodnost_materinsky_jazyk_SK.xlsx` (same census) gives the composition of
  "Other": nezistená 295,558 + 19 small nationalities 23,296.

## Verification (build 2026-12-01)
- Slovak 83.84% (census 83.82%), Hungarian 7.75% (7.75%), not identified 5.42% (5.42%),
  Roma 1.22% (1.23%), Czech 0.53% (0.53%), Rusyn 0.43% (0.44%).
