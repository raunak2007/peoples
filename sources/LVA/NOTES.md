# Latvia (LVA) notes
- IRE031 via PxWeb API, TIME=2021 (1 January 2021 = census reference date), every ethnicity
  and territorial unit. Units: 7 State cities (LV000x000) + 36 municipalities (LV00xx000), with
  Madona "before 01.07.2025" and Varakļāni separate. Towns inside municipalities (codes ending
  010) not used. Groups sum to unit totals; units sum to Latvia (1,893,223).
- geoBoundaries LVA ADM1 has a duplicated ISO code (Preiļu/Rēzeknes LV-073), so matching is by
  name (NAME2CODE).
- Verification (build 2026-12-01): Latvians 63.0% (62.7%), Russians 24.3% (24.5%), Belarusians
  3.1% (3.1%), Ukrainians 2.2% (2.2%), Poles 1.9% (2.0%).

## Neighbourhoods, towns and pagasti (city detail, 3 Dec 2026)
- IRE071 (experimental statistics, 1 January 2021) gives Latvian / Russian / other for Riga's 58
  apkaimes and every town and rural territory. `pipeline.finesplit.disaggregate` splits each
  municipality's IRE031 counts over these: Latvians by Latvians, Russians by Russians, every other
  ethnicity (Belarusians, Ukrainians, Poles ...) by "other". Municipal totals are unchanged;
  rescale_group = municipality. 643 fine units in 37 municipalities (Riga + 36 novadi); the six
  other State cities stay whole (their neighbourhoods have table rows but no polygons found).
- Riga's "unknown neighbourhood" row (2,029 people) is ignored (shares among known apkaimes).
- Polygons: `riga_apkaimes.gpkg` (data.gov.lv) matched by name ("Centrs (Riga)" -> "Centrs");
  towns and pagasti from `territorial_units_lv_1.2m_2026.zip` (L1 types 6 and 7), parent
  municipality by representative point, clipped to the geoBoundaries 2021 municipality.
- Check (build 2026-12-03): stage counts by group within 0.03% of before. Russian share of dots by
  apkaime vs IRE071: correlation 0.996 (before: -0.21); Centrs 19.4% (19.4), Avoti 22.2 (20.3),
  Pļavnieki 52.4 (48.0), Bolderāja 52.1 (49.6), Zolitūde 50.0 (47.6).
