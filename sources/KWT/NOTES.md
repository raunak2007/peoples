# Kuwait (KWT) — notes

Census 2021 (CSB/PACI) via the GLMM database (CSB and PACI hosts reset or time out from here).
Kuwaiti/non-Kuwaiti by governorate (table 9764) and nationality group by governorate (9766).
Non-Kuwaiti GCC = "GCC countries" minus Kuwaitis. Groups are continental aggregates → aggregate
leaves (Asian → `unk.asian_unspecified`, Arab and other GCC → `mena.arab_unspecified`, ...).
"Not stated" governorate (4,578) dropped. Six governorates placed with model_regions.
Check: Kuwaiti 33.97 vs 33.97, Asian 36.50 vs 36.8, Arab+GCC 27.82 vs 27.6.
The census fell in a low point (2.90 M non-Kuwaitis vs 3.32 M in 2024); the grid rescaling keeps
the 2021 shares. Upgrade: PACI publishes population by nationality (country) — not reachable here.

## Audit 5 (2026-12-01): crosswalk split by nationality

The census aggregates were resolved with the UN DESA stock, which gave Egyptians 18.5% (register 13.2%), Saudis 0.06% (2.9%),
Yemenis 3.1% (not in the register's top ten), Nepalis 0.26% (2.8%), Sri Lankans 0.7% (3.4%), Filipinos 2.8% (4.5%).
`crosswalk.csv` now splits the census 2021 groups by the PACI register, end-December 2024 (Arab Times 8 Feb 2025):
Kuwaiti 1,567,983, Indian 1,007,961, Egyptian 657,280, Bangladeshi 292,810, Filipino 223,482, Syrian 183,103, Sri Lankan 170,251,
Saudi 142,760, Nepalese 140,441, Pakistani 94,749 (total 4,987,826).
- GCC non-Kuwaitis (census 146,484) → Saudi 97%.
- Arab nationals → Egyptian 657,280 (5.5% Copt), Syrian 183,103, the rest by UN DESA 2024 (Yemen, Jordan (60% Palestinian-origin),
  Sudan, Palestine, Lebanon, Morocco, Tunisia). Yemenis come out at ~1.7%, still probably high (PACI ranks Jordanians 10th).
- Asian nationals → the six PACI nationalities plus Indonesia, Thailand, Afghanistan from UN DESA, as national-origin leaves
  (resolved with the Gulf overrides KWT,IND/BGD/NPL/PAK).
- European nationals → UK, France, Netherlands by UN DESA 2024 (the only European origins in the table).
Still open (adapter change, see taxonomy/proposed/mena_central_asia_notes.md): the Kuwaiti share stays at the census 2021 low point
(34.0%; register 30.4-31.4%). The UN table has no Iran or China row, so Iranians (~30,000-50,000) are still absent.
