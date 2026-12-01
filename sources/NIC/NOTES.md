# Nicaragua (NIC) — notes (national targets only, Tier 4)

`national_targets.csv` replaces the EPR 2021 sizes used by the homeland-map model (audit 3, 1 Dec 2026). Shares sum to 1, so groups not listed get no one.

No census race data (2005 census: 8.6% in Indigenous peoples/ethnic communities). CIA shares. Black 9% split Creole/Garífuna by the previous model; Amerindian 5% split by approximate 2005 census counts per people (not re-verified; low confidence). White people are not a separate row: they stay in the mestizo leaf and the white overlay (`taxonomy/overlays/latam_selfid.csv`, `white_share`) moves its cited share out (origin mix from `latam_white_origin.csv`).

Confidence: low-medium.

## Sources

- CIA World Factbook, Nicaragua: 'Mestizo 69%, White 17%, Black 9%, Amerindian 5%' (via Wikipedia 'Demographics of Nicaragua'

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| mix.mestizo_nic | 60.00 | mix.mestizo_nic | 86.00 |
| seu.spanish | 25.74 | afd.nicaraguan_creole | 7.65 |
| afd.nicaraguan_creole | 7.61 | ind.miskitu | 2.66 |
| ind.miskitu | 3.48 | afd.garifuna | 1.35 |
| afd.garifuna | 1.34 | ind.chorotega | 1.01 |
| ind.other_isthmo_caribbean | 1.29 | ind.sutiava | 0.44 |
