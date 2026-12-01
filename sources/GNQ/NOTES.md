# Equatorial Guinea (GNQ) — notes (national targets only, Tier 4)

`national_targets.csv` sets national shares for the homeland-map model (audit 5, 1 Dec 2026). Shares sum to 1,
so groups not listed get no one; `unk.foreign_unspecified` (where listed) is filled with UN DESA 2024 migrants by
origin, and `unk.no_response` is spread to the area's mix.

## What changed (audit 5)

- New file (EPR 2021 sizes before, close to the 1994 census: Fang 87.7%). Now the 2011 set (CIA, from EDSGE
  2011): Fang 78.1, Bubi 9.4, Ndowe 2.8, Annobonese 2.7 (was 0.5), Bisio 0.9 (new leaf `bnt.bisio`), foreigners
  5.3% (was 0.4%, mostly an odd 5,300 'French' from UN DESA), other 0.7 (Fernandino), unspecified 0.2.
- Foreigners: no table by nationality was found; split 60% Cameroonian / 30% Nigerian / 10% Chinese (judgement),
  each by its country's mix in this build. UN DESA (11,339 foreign-born, mostly France) is far below 5.3% and is
  not used.

Confidence: medium (2011 survey estimate); foreigners' origins low.

## Sources

- CIA World Factbook (final edition, factbook.json mirror), Equatorial Guinea: Fang 78.1%, Bubi 9.4%, Ndowe 2.8%, Nanguedambo 2.7%, Bisio 0.9%, foreigner 5.3%, other 0.7%, unspecified 0.2% (2011 est.)
- Government of Equatorial Guinea, 1994 census reported to the UN, and EDSGE-I 2011 table 3.1 (as cited by audit 5; Annobonese 1.64% in 1994, 2.7-2.8% in 2011; Bisio 1.14% in 1994, 0.6-1.0% in 2011)

## Before (data/stats, 1 Dec 2026 build) and after (targets, before overlays and resolution of unk.*)

| Before | % | After | % |
|---|---|---|---|
| bnt.fang | 87.74 | bnt.fang | 78.02 |
| bnt.bubi | 6.65 | bnt.bubi | 9.39 |
| bnt.ndowe | 3.68 | bnt.ndowe | 2.80 |
| afd.fernandino | 0.92 | mix.annobonese | 2.70 |
| mix.annobonese | 0.51 | bnt.bamileke | 1.03 |
| nwe.french_people | 0.28 | bnt.bisio | 0.90 |
| seu.spanish | 0.08 | afd.fernandino | 0.70 |
| mena.algerian_arab | 0.01 | waf.hausa | 0.58 |
| bnt.bamileke | 0.01 | waf.fula | 0.56 |
| waf.hausa | 0.01 | eas.han.unspecified | 0.53 |
