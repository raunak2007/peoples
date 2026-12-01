# Georgia (GEO) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces EPR 2021 + homeland map (Kist 100,381 = 2.6% from the GREG Chechen/Kist
polygon; Yazidis 150; no Indians or Arabs).

The map's Georgia includes Abkhazia and South Ossetia, so three counts are combined (total 4,223,818):
- Geostat, 2024 Population and Agricultural Census, Main Results (22 June 2026), Georgian-controlled territory, 3,929,581:
  Georgian 3,304,075, Azerbaijani 268,832, Armenian 169,296, Russian 42,545, Indian 23,996 (students, mostly Tbilisi),
  Ukrainian 14,443, Ossetian 12,611, Arab 12,533, Yazidi 11,324, Belarusian 4,558, Iranian 4,304, Abkhaz 907.
  Kists are not itemised in the main results: the 2014 census count (5,697) is used.
- Abkhazia 2011 census (de facto authorities, 240,705; contested): Abkhaz 122,069, Georgian 46,367, Armenian 41,864, Russian 22,077.
- South Ossetia 2015 census (de facto authorities, 53,532): Ossetian 48,146, Georgian 7.4%, Russian 610.
Indians → `sas.indian_unspecified`, Iranians → `iac.iranian_unspecified`, Arabs → `mena.arab_unspecified` (resolved by origin);
the remaining groups and 'other' in the three censuses → `unk.no_response`.

Confidence: high for the Geostat part, low for Abkhazia/South Ossetia. Mingrelians and Svans stay inside Georgian (census counts them as Georgians).

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| iac.georgian | 79.99 | iac.georgian | 79.42 |
| iac.azerbaijani | 5.83 | iac.azerbaijani | 6.36 |
| iac.armenian_people | 5.44 | iac.armenian_people | 5.00 |
| iac.abkhaz | 2.94 | iac.abkhaz | 2.91 |
| iac.kist | 2.64 | eeu.russian | 1.54 |
| iac.ossetian | 1.57 | unk.no_response | 1.51 |
