# Libya (LBY) — notes (national targets only, Tier 4)

`national_targets.csv` (new, audit 5) replaces EPR 2021 + a pre-2011 UN DESA migrant table (Palestinians 306k,
Somalis 120k, Iraqis 64k, Saudis 26k; almost no Sudanese, Nigeriens or Chadians).

- Migrants: IOM DTM Libya Migrant Report round 59 (Aug-Oct 2025; Libya Herald, Jan 2026): 928,839 migrants; Sudan 36%, Egypt 20%,
  Niger 19%, Chad 9%, Nigeria 3%, other 13%. Sudanese split by Sudan's targets; Egyptians 5.5% Copt; Nigeriens, Chadians and Nigerians
  as national-origin leaves (resolved with each origin's mix); 'other 13%' → `unk.no_response`.
- Palestinians 50,000 (pre-2011 estimate 50,000-70,000, Fiddian-Qasmiyeh/UNHCR; IOM 2024 counted 6,706 Palestinian migrants).
- Natives: EPR 2021 sizes as before (Libyan Arab 84.4, Nafusi 6, Tuareg 5, other Amazigh 4, Toubou 0.6), scaled to the non-migrant
  population. The Tuareg share is unverified (published estimates 17,000-250,000); left as is for lack of a census.
Confidence: medium for migrants, low for natives.

## Before and after

| Before (docs/compositions.csv) | % | After (national_targets.csv, before resolution of unk.* and national-origin leaves) | % |
|---|---|---|---|
| mena.libyan_arab | 74.47 | mena.libyan_arab | 73.25 |
| mena.nafusi | 5.30 | mena.nafusi | 5.21 |
| mena.tuareg | 4.41 | mena.tuareg | 4.34 |
| mena.palestinian | 4.12 | mena.other_amazigh | 3.47 |
| mena.other_amazigh | 3.53 | mena.sudanese_arab | 3.23 |
| horn.somali | 1.62 | waf.nigerien_unspecified | 2.38 |
