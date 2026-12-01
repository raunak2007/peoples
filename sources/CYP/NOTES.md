# Cyprus (CYP) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces EPR 2021 shares over the whole island (Greek Cypriot 80%), which put
948,537 Greek Cypriots on the map (more than all Cypriot citizens counted in the south) and only 215k people in the north.

Two areas, combined into island shares (1,209,638):
- South: CYSTAT Census 2021 (government-controlled area, 923,381): Cypriot citizens 77.9%; ethnic/religious group Maronites 5,245,
  Armenians 3,434, Turks 1,617; foreign citizens Greece 43,438, Romania 20,375, UK 18,918, Bulgaria 16,186, Syria 13,096,
  Russia 12,250, Philippines 8,104, India 8,085, Nepal 6,949, Sri Lanka 6,654, Georgia 4,764, Ukraine 3,977, Poland 2,379,
  Germany 2,167 (census tables as reproduced in Wikipedia 'Demographics of Cyprus'). Greek Cypriots = Cypriot citizens less Maronites,
  Armenians and Turkish Cypriots (so UK-born Cypriot returnees and Pontic Greeks with Cypriot citizenship are Greek Cypriot, not English/Georgian).
  The census table by ethnic group (1891642E, audit 5) gives Greek 39,384, Romanian 20,926, Bulgarian 16,579: close to the citizenship counts used.
  British citizens split English/Scottish/Welsh/N. Irish by UK nation population shares (approximate). Other foreigners (~82,000, no
  breakdown at hand) → `unk.no_response`. Maronites use the Maronite leaf (under Lebanese; Cypriot Maronites are of Levantine origin).
- North: 2011 census de jure 286,257 (M. Hatay, Population and Politics in North Cyprus, PRIO/FES 2017): TRNC citizens 190,494, Turkish
  citizens 80,550, other 15,215; ~150,000 of native Turkish Cypriot heritage → Turkish Cypriot; the rest of the TRNC citizens and the
  Turkish citizens → Turkish; others → `unk.no_response`.

Result: Greek Cypriot 58.6%, Turkish Cypriot 12.5%, Turkish 10.0% (north = 23.7% of the island). The north's population is disputed:
TRNC projections reach 390,000-476,000 (2021-2023), which would make the north ~28-34%; the 2011 census is kept as the last count.
Confidence: medium (south), low (north).

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| seu.greek_cypriot | 69.52 | seu.greek_cypriot | 58.61 |
| iac.turkish_cypriot | 9.39 | iac.turkish_cypriot | 12.53 |
| iac.turkish | 6.36 | iac.turkish | 10.01 |
| nwe.english | 2.06 | unk.no_response | 4.29 |
| seu.greek_people | 1.61 | seu.greek_people | 3.59 |
| iac.georgian | 0.98 | eeu.romanian | 1.68 |
