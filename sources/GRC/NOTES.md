# Greece (GRC)

Until 4 Dec 2026 Greece had no source directory: the Tier 4 model (EPR 2021 sizes + UN DESA 2024
migrant stock, placed by GREG homelands) built it.

## Method (city detail, 4 Dec 2026)
- Eurostat Census 2021 grid V3 (ELSTAT cells): NAT / EU_OTH / OTH per 1 km cell (31,085 populated
  cells, 10.44 M people, 11.0% born abroad); cells < 50 people take their 10 km cell's shares.
- Foreign-born: `pipeline.nuts3mix` splits each NUTS 3 region's EU-born and non-EU-born into countries
  by its own census table `cens_21cob_r3` (IPF to the region's grid totals and the national table).
  Each country's ethnic mix: `crosswalk.csv` blocks `EL|C|<ISO3>` (origin_mix, destination GRC, i.e.
  with the diaspora overrides: Albania-born 72% Albanian / 25% Greek / 3% Aromanian, Georgia-born 70%
  Pontic Greek, Russia-born 75%, Kazakhstan-born 95%).
- Born in Greece: split between Greeks, Roma, Macedonians, Turks and Pomaks by the Tier 4 model's
  composition of each cell's WorldPop cells (EPR + GREG, as before), rescaled so that the national
  shares among the Greece-born are the EPR shares (the model's classes also held Turkey-born migrants).
- `python3 sources/GRC/adapter.py crosswalk` regenerates the blocks after origin countries change.
- ELSTAT table A02 (citizenship by regional unit) is downloaded (`data/raw/grc/fine/`) but not used:
  country of birth matches the UN birthplace stock the model used and the overrides.

### Verification (build 4 Dec 2026)
- Dots vs the model build: Greeks +3.0%; Roma, Macedonians, Pomaks within 5%; Albanians -14%, Pontic
  Greeks -23%, Turks -14%, Bulgarians -56%, Romanians -45%, Syrians -58%, Iraqis -71%, Punjabi +177%,
  Bengali +295%. These follow the census 2021 country of birth (Albania 425,066, Bulgaria 36,536,
  Pakistan 34,717, Bangladesh 16,732) instead of the UN DESA 2024 stock, which the model used as a
  floor and which no longer applies now that Greece has an adapter. The 2026 UNHCR / Eurostat rows
  (Afghans, Syrians, Ukrainians) still raise those origins: +37,000 people.
- D across the 52 NUTS 3 regions vs the census table (model -> now): Albanians 0.21 -> 0.04,
  Bulgarians 0.38 -> 0.13, Romanians 0.27 -> 0.14, Pakistanis 0.45 -> 0.16, Georgians 0.49 -> 0.11,
  Bangladeshis 0.69 -> 0.11.
- Open: Pomaks are almost absent from Xanthi (0.5% of dots) in the model's native composition, which
  this adapter keeps.
- Build 58 s (model 8.6 s), peak RSS 4.1 GB.
