# Burundi (BDI) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file (the country used EPR 2021 sizes before). Burundi has no ethnic census; Hutu and Tutsi share the
  leaf Barundi.
- **Twa**: 0.97% of the 2008 census population (UNIPROBA 2008 survey: 78,071 Batwa against the census total
  8,053,574; table reproduced in the World Bank Indigenous Peoples Planning Framework, verified). The map had 860
  Twa (0.006%); Rwanda already shows 0.97%.
- **Immigrants**: UN DESA 2024 foreign-born (351,242, 2.47%) via `unk.foreign_unspecified`. Their origin mixes
  are corrected in taxonomy/proposed/africa_overrides.csv: DR Congo-born -> South Kivu peoples (Shi, Bembe,
  Fuliiru, Banyarwanda/Banyamulenge, Lega ...) instead of DR Congo's national mix (Kongo, Luba-Kasai, Mongo);
  Tanzania-born -> Barundi (returnees' children). Until the owner merges those overrides the old mixes apply.

Confidence: medium (Twa share 2008; Barundi remainder).

## Sources

- UNIPROBA 2008 / World Bank IPPF table 1: https://documents1.worldbank.org/curated/en/099245009072237966/pdf/P1729880982d520010915a0e067e874c9bf.pdf#page=14
- UN DESA International Migrant Stock 2024 (Our World in Data republication)
- UNHCR Refugee Data Finder (Congolese refugees in Burundi 88,199 end-2024)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| bnt.barundi | 97.51 | bnt.barundi | 96.58 |
| bnt.banyarwanda | 0.64 | unk.foreign_unspecified | 2.47 |
| bnt.kongo | 0.15 | ksf.twa | 0.95 |
| bnt.luba_kasai | 0.14 |  |  |
| bnt.mongo | 0.09 |  |  |
