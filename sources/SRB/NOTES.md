# Serbia (SRB) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

Census 2022 (RZS), excluding Kosovo. Unknown (4.8%, administrative records), undeclared (2.0%), regional, other and unlisted small groups (Goranci, Muslims, Russians…) -> `unk.no_response` (8.0%). Bunjevci 11,104 from the RZS release (not in the Wikipedia table).

Confidence: high.

## Sources

- RZS Serbia, Census 2022, population by ethnicity (https://popis2022.stat.gov.rs/), as tabulated in Wikipedia 'Demographics of Serbia'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| eeu.serb | 82.43 | eeu.serb | 80.64 |
| eeu.bosniak | 4.51 | unk.no_response | 8.01 |
| eeu.croat | 4.49 | eeu.hungarian_people | 2.77 |
| eeu.hungarian_people | 3.45 | eeu.bosniak | 2.31 |
| seu.albanian_people | 0.99 | eeu.roma | 1.98 |
| eeu.montenegrin | 0.87 | seu.albanian_people | 0.93 |

## Audit 5 (1 Dec 2026)

- Added `eeu.muslim_nationality` 0.196% (Muslims 13,011) and `eeu.russian` 0.158% (Russians 10,486), census 2022, taken out of `unk.no_response` (now 7.65%).
  Both leaves already exist, so the named answers are kept instead of being spread to the area's mix.
- Source: RZS Serbia, 2022 Census, Population by ethnicity (https://publikacije.stat.gov.rs/G2026/pdfE/G202617019.pdf#page=28). Confidence: high.

## Census adapter (city detail, 4 Dec 2026)

`adapter.py` replaces the Tier 4 model. `national_targets.csv` is no longer read (the adapter uses the
same census, now by municipality); it is kept for reference.

- **Source:** RZS Popis 2022 Excel table 1 (ethnicity x sex by region, area, city and municipality,
  incl. Belgrade's 17 and Niš's 5 city municipalities), rows with sex 'С'. 24 ethnicities + other,
  regional affiliation, did not declare, unknown (the last four -> `unk.no_response`, as before).
  Goranci (7,700) now `eeu.gorani` (before inside `unk.no_response`).
- **Units:** the 168 GISCO LAU 2024 polygons matched by Latin name ('Belgrade - X' / 'Niš - X'
  inside that city; Užice/Sevojno, Vranje/Vranjska Banja, Požarevac/Kostolac as separate rows);
  Belgrade's 17 and Niš's 5 merged into two units, with their city municipalities as `refine_fine`
  sub-units (each group placed by its own census distribution after the overlays).
- **Why Belgrade and Niš are one unit each:** the minorities overlay raises Roma 4.5x (131,936 ->
  600,000) by district radius, taking the people from the donors in proportion to their counts. With
  city municipalities as units, the added Roma followed the Serbs and Belgrade's Roma D across city
  municipalities fell to 0.11 (census 0.29). Now the added Roma follow the census Roma; the other
  groups' placement weights are reduced where Roma are added (`anticipate_roma`; expected additions
  77,700 in Belgrade and 26,000 in Niš), so city-municipality populations stay within 0.92-1.03 of
  the census.

### Verification (build 4 Dec 2026)
- Final totals vs the model build: Serbs +1.3%, Roma 0.0% (overlay target), Hungarians -3.3%,
  Bosniaks +2.0%, Albanians +7.1%, Slovaks -7.7%, Croats -5.3%, Montenegrins -12.7%, Macedonians
  -28.6%, Germans -76% (2,573 in the census; the model's 13,000 came from GREG and the spread of
  non-answers), Goranci 0 -> 8,656. All are now census x (1 + share of non-answers in the
  municipality): `resolve` spreads the 7.4% non-answers over municipal mixes instead of homeland
  classes, and the second-generation overlay no longer applies the UN DESA 2024 stock as a floor
  (it does so only for countries without a census adapter): the model build added 85,400 people that
  way (Bosnia-, Croatia-, Montenegro-born ... already counted by the census), now 4,600 (Ukraine only).
- D across municipalities, dots (census): Hungarians 0.80 (0.79), Bosniaks 0.97 (0.97), Albanians
  0.93 (0.93), Slovaks 0.80 (0.80), Roma 0.33 (0.36). The model build had Albanians 0.86.
- Belgrade, D across 17 city municipalities, counts after overlays (census): Roma 0.34 (0.29),
  Montenegrins 0.16 (0.17), Croats 0.17 (0.20), Russians 0.33 (0.31). Niš (5): Roma 0.42 (0.38).
- Subotica Hungarian 36% (census 30% of all; non-answers spread), Kanjiža 87% (83%), Novi Pazar
  Bosniak 83% (80%), Preševo Albanian 94% (94%), Bački Petrovac Slovak 64% (61%).
- Build 46 s, peak RSS 1.5 GB.
