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
