# Eritrea (ERI) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file (EPR 2021 sizes before). No census. The two references disagree: the CIA 2021 estimate (the nine
  recognised groups) and the Eritrea Population and Health Survey 2010 (Table 3-1, women 15-49; men similar:
  Tigrigna 66.8, Tigre 19.6, Afar 1.8, Kunama 0.9, Hedarib 0.8). The survey missed inaccessible rural clusters,
  which under-counts pastoral Afar, Beja (Hedareb) and Rashaida; the CIA figures are rounded estimates. Targets
  are the midpoint of the two, normalised (low confidence; ranges per group in the source column).
- **Rashaida** (existing leaf `mena.rashaida`) 0 -> 0.55% (CIA 1%, EPHS 0.1%).
- Kunama 2.1 -> 2.6% (references 1.3-4), Afar 5.2 -> 3.0% (2.1-4), Beja 2.4 -> 1.5% (1.0-2), Tigrinya 49.1 ->
  55.6% (50-61), Tigre 31.6 -> 26.6% (23-30).
- UN DESA migrants (10,748, 0.3%) are left out.

Confidence: low (references disagree).

## Sources

- CIA World Factbook, Eritrea (final edition, factbook.json mirror), 2021 est.
- Eritrea Population and Health Survey 2010 (NSO/Fafo), Table 3-1: https://fafo.no/images/pub/2013/EPHS2010.pdf#page=70

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| horn.tigrinya | 49.13 | horn.tigrinya | 55.63 |
| horn.tigre | 31.57 | horn.tigre | 26.61 |
| horn.afar | 5.19 | horn.saho | 4.20 |
| horn.saho | 4.15 | horn.bilen | 3.10 |
| horn.bilen | 3.11 | horn.afar | 3.05 |
| horn.beja | 2.43 | nsa.nara | 2.70 |
| nsa.kunama | 2.08 | nsa.kunama | 2.65 |
| nsa.nara | 2.02 | horn.beja | 1.50 |
| horn.somali | 0.06 | mena.rashaida | 0.55 |
