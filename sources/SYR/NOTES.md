# Syria (SYR) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces EPR 2021 + UN DESA migrants (Iraqis 171k, a 2006-2010 relic) and the even
split of EPR 'Christians' that gave 244k Armenians and 244k Assyrians.

- Alawite 9% (~1.7 million; EUAA Syria Country Focus 2025, 2.4.2; pre-war 10-12%), proposed new leaf `mena.syrian_alawite`.
- Kurd 8%, Druze 3%, Assyrian 1%: EPR 2021, unchanged.
- Armenian 50,000 (~100,000 before 2011, 15,000-60,000 remaining; LOW CONFIDENCE); the other EPR 'Christians' (Arabic-speaking
  Greek Orthodox/Catholic) stay in 'Syrian'.
- Circassian 0.45% and Syrian Turkmen 0.34%: kept from the previous homeland model.
- Palestinians 438,000 (UNRWA 2024 estimate, EUAA 2025); Iraqis 17,500 (UNHCR registered ~15-20k, not re-checked; LOW CONFIDENCE).
- Syrian (Sunni Arab, Christian Arab, Ismaili ...) = remainder 76.2%.
Placement: Druze (and the new Alawite leaf) have no homeland polygon of their own in the crosswalk, so they spread nationwide; see
proposals notes (GREG crosswalk change needed).

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| mena.syrian | 83.37 | mena.syrian | 76.20 |
| iac.kurd | 7.89 | mena.syrian_alawite | 9.00 |
| mena.druze | 2.91 | iac.kurd | 8.00 |
| mena.palestinian | 2.20 | mena.druze | 3.00 |
| iac.armenian_people | 0.97 | mena.palestinian | 1.74 |
| mena.assyrian | 0.97 | mena.assyrian | 1.00 |
