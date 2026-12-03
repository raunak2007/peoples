# Estonia (EST) notes
- Source: PxWeb API POST (all ages, both sexes, all places, all ethnicities) saved as JSON with
  its metadata. Municipal rows: codes 00CCMMMM000001 (rural municipality / city with rural
  areas) or 00CCMMMM0000[LMV]4 (city); EHAK code = characters 5-8.
- EHAK changes after 2021: 0514->0515 Narva-Jõesuu, 0735->0736 Sillamäe, 0855->0857 Valga,
  0142->0145 Antsla.
- Verification (build 2026-12-01): Estonians 69.3% (census 69.1%), Russians 23.4% (23.7%),
  Ukrainians 2.1% (2.1%). Within 0.3 pp.

## City districts (city detail, 3 Dec 2026)
- Tallinn (0784) and Kohtla-Järve (0321) are split into their city districts (linnaosad): the
  district rows of RL21429 (place codes `00` + 10 digits + `L6/M6/V6`; district EHAK code =
  characters 9-12) replace the two city rows. Tallinn's 8 districts sum exactly to the city;
  Kohtla-Järve's 5 differ by up to 24 people per group (disclosure control), so the national total
  is 1,331,797 instead of 1,331,824. Unit ids `0784-0387` etc.; rescale_group = the city (D-014),
  every other municipality is its own group.
- Polygons: EHAK settlement units (`data/raw/est/city/asustusyksus_shp.zip`, export 2024-12-01),
  rows with TYYP 6 (linnaosa) in OKOOD 0784 / 0321.
- Check (build 2026-12-03): stage counts by group unchanged (max 0.24%, Jewish 1,918 -> 1,922).
  Russian share of dots by district, after (census): Lasnamäe 59.5% (57.5), Haabersti 40.8 (39.3),
  Põhja-Tallinn 36.2 (34.3), Mustamäe 32.2 (30.5), Pirita 21.4 (20.3), Kristiine 20.3 (19.4),
  Kesklinn 18.9 (17.0), Nõmme 10.4 (10.5). Before the split every district showed 30-41%.
- Not done: the cities inside rural municipalities (Kehra, Paldiski ...), which the table also has.
