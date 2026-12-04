# Kyrgyzstan (KGZ) notes

Until 4 Dec 2026 Kyrgyzstan was a Tier 4 model with national targets (`national_targets.csv`,
census 2022 Brief Handbook shares, kept for reference). It now has an adapter (city detail,
`docs/reports/city_detail/impl_g.md`).

## Source
- NSC Census 2022, Book III (one volume per oblast, Bishkek and Osh city), table 3.2: for each
  oblast, rayon and city of oblast significance, the largest ethnic groups (persons by sex,
  urban/rural for the oblast) and "other". Text extracted with `pdftotext -layout`
  (`data/raw/kgz/fine/census2022_book3_<id>.txt.gz`, sources and PDF hashes in `SOURCES.txt`).
- Parser (`parse_volume`): blocks start at "Все население" (name on the line before) or at a line
  "<name> район / г. <name>" with numbers (Bishkek); urban/rural sub-blocks and the "(без пгт)",
  "(без сел)" subsets are skipped; "корейлер" (a Kyrgyz word in one table) = Koreans.
- Checks: every oblast's rayons and cities add up to the oblast; national sum 6,936,156 (census
  resident population). Nookat and Uzgen lose 134 and 256 people to a page break; they go to "other".

## Units
- 40 rayons + Tokmok from geoBoundaries ADM2 (2010; Ait-Matov rayon was Kara-Buura). The other 12
  cities (Bishkek, Osh, Karakol, Balykchy, Jalal-Abad, Kara-Kul, Mailuu-Suu, Tash-Kumyr, Talas,
  Batken, Kyzyl-Kiya, Sulyukta, Naryn) are circles around their GeoNames points (radius from the
  census population at 4,000 per km²; Bishkek 9.4 km, Osh 5.3 km), drawn after the rayons.
- `rescale_group` = oblast (Bishkek with Chuy, Osh city with Osh): census counts are kept between
  units (D-014); only each oblast is scaled to the grid.

## Crosswalk
- As the national targets: Dungans -> `eas.hui`, Turks -> `iac.meskhetian_turk`, Koreans ->
  `eas.korean_people`. "Other": spread in rayons (see source.yaml), `unk.other_unspecified` in Bishkek/Osh.
- "Peoples of India and Pakistan" -> IND and PAK origin mixes, 2:1 (assumption; the census groups them).

## Overlays
- The 7 KGZ rows of `relocate_cities.csv` (Uyghurs, Kazakhs, Tatars, Koreans to Bishkek; Uzbeks to
  circles around the Osh, Jalal-Abad and Batken belts), written for the national model from the
  same census, were removed on 4 Dec 2026: with rayon counts they are redundant, and the Uzbek rows
  moved 237,286 Uzbeks into the circles (D across units 0.72 against the census's 0.63).
- As an adapter country KGZ gets the second-generation overlay only for post-census origins
  (17,400 added), not the 23 origins of the national model (42,700): Ukrainians -7%, Koreans -5%,
  Belarusians (9,502, all from that overlay) gone; the census counts these groups directly.

## Checks (build 4 Dec 2026)
- D across the 54 units equals the census's (Uzbeks 0.63, Russians 0.60, Dungans 0.83; the national
  model had 0.69, 0.64, 0.49). Tokmok 12.5% Dungan (census 12.4%), Bishkek 10.0% Russian (10.0%),
  Osh city 38.3% Uzbek (38.2%).
