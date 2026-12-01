# Hungary (HUN) notes

## Source
- KSH Census 2022 static tables. The only sub-national ethnicity table among the downloadable
  files is the parliamentary-constituency workbook (106 OEVK): population, and for residents
  aged 18+ the number belonging to each of the 13 recognised domestic nationalities "based on all
  questions". The settlement-level data are only in the interactive database
  (nepszamlalas2022.ksh.hu/adatbazis), not attempted.
- National table 1.1.6.2 (2022 block, column "belong to ethnicity"): Hungarians 8,438,129,
  domestic nationalities 492,377, no answer 1,086,239, population 9,603,634.

## Method
- Constituencies aggregated to counties by name prefix (Budapest 01-16 -> Budapest).
- Each nationality's all-age national total spread over counties by its 18+ county counts.
- County residual (population minus minorities) split Hungarian : no answer = 8,438,129 :
  1,086,239 (national). Dual Hungarian+minority identities: minority only (overlap not
  published by area) — a deviation from the 1/k split rule, stated in the source panel.
- County polygons: geoBoundaries ADM2 (járás, OSM 2017) assigned to ADM1 counties by
  representative point; ADM1 lacks Budapest, so the 23 "kerület" features form Budapest.

## Verification (build 2026-12-01)
- Roma 2.20% (all-questions census 2.19%), Germans 1.48% (1.48%), Slovaks 0.31% (0.31%),
  Hungarians 83.95% (published 87.9% incl. dual identities; residual by construction), no answer
  10.8% (11.3%). The Hungarian gap (>1 pp) is the dual-identity choice above.
