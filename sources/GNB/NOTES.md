# Guinea-Bissau (GNB) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- Rebuilt directly from the census table (INE, RGPH 2009, Caracteristicas Socioculturais, Quadro 2: Guinean
  nationals by ethnic group) instead of the CIA rounding used in audit 3.
- **Mansoanca** (20,456, 1.4%) gets its own proposed leaf `waf.mansoanca` (taxonomy/proposed/africa_new_leaves.csv);
  it was folded into Balanta. **Nalu** (13,420, 0.9%) now gets its census count (was 9 people on the map).
- **Balanta Mane** (14,460, 1.0%) is counted separately by the census but is a Balanta sub-group (Islamised
  Balanta of Oio); kept in Balanta.
- Cape Verdean (1.8% in audit 3, from splitting 'other' by the previous model) is dropped: the census 'other'
  rows are Nalu, Saracule and Sosso, which together are exactly that 1.8%. Creole-identifying people are in
  'sem etnia' (2.2%), resolved to the area's mix.
- Foreign nationals (1,933, 0.1%) -> `unk.foreign_unspecified` (UN DESA mix).

Confidence: high (census 2009).

## Sources

- INE Guinea-Bissau, RGPH 2009, Caracteristicas Socioculturais, Quadros 1-2: https://www.stat-guinebissau.com/Menu_principal/IV_RGPH/rgph1/caracteristicas_socio_cultural.pdf

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| waf.fula | 28.93 | waf.fula | 28.43 |
| waf.balanta | 25.53 | waf.balanta | 23.43 |
| waf.mandinka | 15.12 | waf.mandinka | 14.70 |
| waf.papel | 9.32 | waf.papel | 9.05 |
| waf.manjak | 8.53 | waf.manjak | 8.30 |
| waf.biafada | 3.61 | waf.biafada | 3.50 |
| waf.mancanha | 3.20 | waf.mancanha | 3.10 |
| waf.bijago | 2.17 | unk.no_response | 2.31 |
