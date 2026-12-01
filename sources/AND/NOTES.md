# Andorra (AND) — notes (national targets only, Tier 4)

`national_targets.csv` written in audit 5 (1 Dec 2026). Shares sum to 1, so groups not listed get no one. There is no `unk.foreign_unspecified` row, so the build adds no UN migrant stock on top (the shares already include immigrants).

Nationality from the statistics department replaces EPR sizes plus UN stock (Portuguese were 13.9% on the map against 9.8% of residents). Nationality is a proxy: Andorran citizens include naturalised people of Spanish, Portuguese and French origin. 'Other nationalities' (8,682 after Argentines, Colombians, Peruvians and Brazilians) are split by the UN DESA 2024 birthplace stock of the remaining origins (UK, Morocco, Italy, Philippines …).

Confidence: medium.

## Sources

- Departament d'Estadística d'Andorra, A001 Estimacions de població, desembre 2024 (87,097 residents), population by nationality (https://www.estadistica.ad; copy at altaveu.com/uploads/s1/19/32/05/0/nota-poblacio-2024.pdf)
- UN DESA International Migrant Stock 2024 (Our World in Data republication) for the 'other' block

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*/national-origin leaves)

| Before | % | After | % |
|---|---|---|---|
| seu.andorran | 44.74 | seu.andorran | 45.32 |
| seu.spanish | 27.35 | seu.spanish | 25.43 |
| seu.portuguese | 13.87 | seu.portuguese | 10.00 |
| nwe.french_people | 4.86 | nwe.french_people | 4.57 |
| seu.italian_people | 1.21 | seu.italian_people | 2.41 |
| nwe.english | 1.03 | nwe.english | 1.98 |
| mena.moroccan_arab | 0.84 | mix.mestizo_arg | 1.50 |
| nwe.german_people | 0.54 | mix.mestizo_col | 0.88 |
| eeu.romanian | 0.45 | nwe.german_people | 0.86 |
| mix.mestizo_arg | 0.39 | mena.moroccan_arab | 0.79 |
