# Latvia (LVA) notes
- IRE031 via PxWeb API, TIME=2021 (1 January 2021 = census reference date), every ethnicity
  and territorial unit. Units: 7 State cities (LV000x000) + 36 municipalities (LV00xx000), with
  Madona "before 01.07.2025" and Varakļāni separate. Towns inside municipalities (codes ending
  010) not used. Groups sum to unit totals; units sum to Latvia (1,893,223).
- geoBoundaries LVA ADM1 has a duplicated ISO code (Preiļu/Rēzeknes LV-073), so matching is by
  name (NAME2CODE).
- Verification (build 2026-12-01): Latvians 63.0% (62.7%), Russians 24.3% (24.5%), Belarusians
  3.1% (3.1%), Ukrainians 2.2% (2.2%), Poles 1.9% (2.0%).
