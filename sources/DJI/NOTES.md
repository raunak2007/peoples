# Djibouti (DJI) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file (EPR 2021 sizes before). No census by ethnicity: CIA shares (Somali 60, Afar 35, other 5 'mostly
  Yemeni Arab, also French, Ethiopian, Italian').
- **Yemeni** 0.5% -> 4.0% (most of the CIA 'other 5%'; UNHCR 2006, cited by audit 5 but not re-checked (unhcr.org blocks this machine), gives 5-8% of Yemeni origin, which includes
  settled Djiboutians of Yemeni descent; 4% is the low end of the combined range).
- Ethiopians 1.1% (UN DESA 2024 Ethiopia-born) as Oromo/Amhara/Tigrayan; French 0.2% (judgement).
- Somalia-born migrants (UN DESA 99,940) are inside the CIA's Somali 60%, so `unk.foreign_unspecified` is not used.

Confidence: low (CIA estimate).

## Sources

- CIA World Factbook, Djibouti (final edition, factbook.json mirror)
- UNHCR, Djibouti Country Operations Plan 2006, p. 2: https://www.unhcr.org/sites/default/files/legacy-pdf/432193082.pdf
- UN DESA International Migrant Stock 2024

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| horn.somali | 63.12 | horn.somali | 59.70 |
| horn.afar | 35.23 | horn.afar | 35.00 |
| mena.yemeni | 0.51 | mena.yemeni | 4.00 |
| horn.oromo_people | 0.48 | horn.oromo_people | 0.50 |
| horn.amhara | 0.30 | horn.amhara | 0.48 |
| horn.tigrayan | 0.08 | nwe.french_people | 0.20 |
