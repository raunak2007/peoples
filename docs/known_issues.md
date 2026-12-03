# Known issues and deliberate choices

For reviewers of the World Ancestry Dots data (`docs/compositions.csv`). Please do not report
items listed here; do report anything that is still wrong in the data despite being marked fixed.

## Deliberate choices (not errors)

- **Ancestry, not nationality.** "American", "Canadian", "Australian", "New Zealand European",
  "White, no origin reported" are shown as European ancestries (English, Irish, German, French …),
  taken from the same census area's stated ancestries. White Latin Americans are shown by
  European origin (mostly Spanish; Italian/Spanish in Argentina and Uruguay; Portuguese/Italian
  in Brazil). English-speaking white South Africans are English.
- **Ashkenazi Jews** are under European; Sephardi, Mizrahi and other Jewish groups under Middle
  Eastern and North African. Jews worldwide are set to DellaPergola's 2024 core Jewish population.
- **Malagasy** are under African.
- **Immigrants' children** count as their parents' origin (second generation), where an official
  count by origin exists (Germany, France, Austria, Switzerland, Belgium, Sweden, Italy, Spain;
  already in the Netherlands and Nordic sources).
- **Vague census answers** ("not stated", "Arab", "African", "Black", "foreign", "Indian" abroad)
  are split by the area's stated mix, the origin country's mix or the country's migrants by
  origin. "Unknown" is near zero by design.
- **Mixed-race categories** are kept where the census uses them (Coloured, Pardo, Métis, mixed).
- **Sampling.** At zoom 12 and closer the website shows every dot (1 dot = 100 people); zoomed
  out it shows a random sample (1 in 10 or fewer). Groups under about 100 people in an area may
  show no dot.
- **Placement inside areas** is random among populated 100 m cells of the area the count comes
  from. In modelled countries the areas are 1960s homeland polygons, so local placement there is
  approximate by design.

## Fixed in the current build (report if still wrong)

- Jews: totals per country, Ashkenazi/Sephardi/Mizrahi split, metro and neighbourhood placement
  (Borough Park, Williamsburg, Lakewood, Rockland, Boca Raton, Miami Beach, London, Toronto …).
- Israel (Palestinian, Druze), Kuwait and the Gulf (Arab nationals by origin), UK Arabs.
- Census corrections for 33 modelled countries: Indonesia, Sudan, Turkey, Uzbekistan, Kyrgyzstan,
  Tajikistan, Belarus, Turkmenistan, Mongolia, Albania, Croatia, Serbia, Montenegro, North
  Macedonia, Bosnia, Lebanon, Iran, Afghanistan, Sri Lanka, Somalia, Guinea-Bissau, Angola,
  Bolivia, Ecuador, Guatemala, Peru, Paraguay, Panama, Venezuela, Costa Rica, Honduras,
  Nicaragua, El Salvador.
- Latin American white shares revised toward census or commonly cited figures (Honduras ~8%,
  Mexico ~10%, El Salvador ~13%, Paraguay ~20%).
- Migrant origins where birthplace ≠ ethnicity (Russian-German resettlers, Pontic Greeks,
  Kazakh returnees, Rohingya in Bangladesh, Croats from Bosnia, Serbs from Croatia …) and Indian
  diaspora languages (Malayali-heavy Gulf, Tamil Malaysia, Gujarati/Punjabi UK, Punjabi Canada).
- Post-census arrivals in census countries (Venezuelans in Colombia, Ukrainians in Poland …).
- US "Black, no origin written in" → African American; UK/Ireland Black Africans no longer
  labelled Afro-Caribbean.
- Malaysia's "other Bumiputera" by state; Réunion, New Caledonia, Mayotte, Guadeloupe,
  Martinique from census or flagged estimates.
- Belgium (Flemish/Walloon by region) and Switzerland (Swiss German/Romand/Italian/Romansh by
  canton).
- Small countries from census or flagged estimates: Seychelles, São Tomé, Kiribati, Tuvalu, Palau,
  Nauru, Marshall Islands, Micronesia, Guam, Northern Mariana Islands, American Samoa, Tokelau,
  Wallis and Futuna, Sint Maarten, Luxembourg, Malta, Bhutan, Brunei, Suriname, Belize, Jordan,
  Western Sahara.
- Pakistani, Bangladeshi and Nepali migrants in the Gulf by home region.
- Clearer legend names (Yao (Malawi) / Yao (Mien), Hmong and Miao, Dongxiang (Santa) …).

- White Latin Americans and White-alone US Hispanics shown by nationality (White Mexican, White
  Colombian …) under Iberian; Iranian, Anatolian and Caucasian peoples as their own top-level group.
- Israel and Palestine by CBS statistical area, settlement and Palestinian community; Gaza by its
  2026 displacement sites, nobody east of the Yellow Line.
- 2026 region populations for Ukraine, Sudan, Syria, Lebanon, Haiti, Yemen, South Sudan, Myanmar;
  248 refugee and displacement camps; 2026 refugee stocks by host and origin.
- National minorities and descent communities (Sorbs, Frisians, Sámi, South Tyroleans, Roma,
  Pomaks, Japanese and Lebanese Brazilians, Mennonites, Palestinians in Chile and Honduras …).
- 1,493 rows from two outside audits (audit 5): see docs/reports/audit_5/*_resolution.csv.
- Regional identities from self-identification surveys: Catalans, Basques, Galicians, Sardinians,
  Friulians, Corsicans, French Basques and Catalans, Ryukyuans, Ainu; Han Chinese sub-groups
  (Cantonese, Hakka, Shanghainese, Teochew, Hokkien …) in their core areas.
- Placement inside modelled countries (taxonomy/overlays/relocate*.csv): Serbia by municipality,
  Syrians in Turkey by province, Moroccan Amazigh by region, Kurds, Druze, Alawites, Yazidis,
  Assyrians, Kabyles, Nubians, Beja, Fur, Afro-Latin Americans, Hazaras in west Kabul, Azad
  Kashmir and Gilgit-Baltistan, Philippine, Thai and Myanmar regional groups.
- Round 3: multiracial groups (US race combinations by tract, UK mixed write-ins and White and
  Asian split by area, Canada, New Zealand); legend regrouping (one node per people: Tamil,
  Bengali, German, Maya …); Russians and other expats abroad; European origins of White South
  Americans; regional identities outside their home regions; city mixing in modelled countries.
- Round 2: Han sub-groups by county; Bretons, Alsatians, Valencians, Canarians, Andalusians;
  Syrian Christians and Ismailis; Indonesia by census province; North Macedonia and Serbia by
  municipality; Rohingya camps; 21 country totals; Svalbard.
- Canada's visible minorities and Indigenous peoples by metro area; Serbia's Roma; 2026 totals
  for small territories (Niue, Wallis and Futuna, Cayman, Marshall Islands …); ~190 cited migrant
  mixes.

## Known and pending (no need to report)

- Placement shares marked `low` confidence in convert*/relocate*.csv are judgement from where
  sources say a group lives (Syrian Christians and Ismailis, Copts, Zaza, Kurds in Turkey, Libya,
  Sudan, Lebanon, Honduras, Ecuador, Algeria): no official count by area could be retrieved.
- Han sub-groups are still "not reported" for Northern and Central Min (Fujian), Leizhou, Tibet,
  Taiwan, Hong Kong and Macao migrants, and for a share of big-city migrants by design.
- Indonesia: a few groups are still under-placed where their home areas have little room
  (Chinese Indonesians in Jakarta, Sangir, Muna, Gayo, Batak sub-groups).
- Countries where national and UN population figures disagree keep the UN figure (Gabon's
  contested 2026 census, Egypt, Iran, Ethiopia, Afghanistan, Thailand, Bosnia).
- Survey-based African countries are fitted to the 2025 grid rather than the survey's national
  shares (deliberate).
- Displacement figures are estimates: Ukraine's occupied areas (low confidence), Gaza outside the
  displacement sites (modelled), approximate camp counts where noted in camps.csv.
- Indians in Myanmar use the 1931 census language mix (the last with a breakdown); Indians in
  Kenya a low-confidence community split.
- Post-census migrants are added only where an official 2026 stock was found (Ukraine, Venezuela,
  Hong Kong origins everywhere; 13 other host–origin pairs).
- Multiracial: the UK "White and Asian" split is modelled (couple rates by area, calibrated to an
  England and Wales estimate); Scotland's split is modelled from England and Wales; New Zealand's
  combinations are national only; Australia, Ireland and Singapore publish no usable combinations.
  US Hispanic multiracial people stay with their Hispanic origin.
- White South Americans' European origins are reconstructions from immigration statistics (no
  census asks); within Argentina the White share is spread evenly across provinces.
- Expat figures in the Gulf, Thailand, Bali and Mexico are often community or press estimates
  (low confidence, conservative end); departures after the 2026 Iran war are not counted.
- Bangkok's Isan migrants, Kampala, Luanda, Dar es Salaam, Yangon, Sana'a and Khartoum have no
  citable city composition and keep the model's mix.
- Missing small peoples: about 40 of ~900 peoples of 100,000+ were missing and are now added; the
  20,000–100,000 band is only checked where a census or survey names them. DR Congo, South Sudan,
  Chad, Papua New Guinea and Myanmar have no source that separates small groups. Mbara has a
  legend entry but no citable count.
- Roma estimates are Council of Europe averages (ranges are wide: Turkey 0.5–5M, Moldova
  14k–200k); Brazil's Calon figure is the low end of estimates.
- Regional identities abroad are applied at the home identity rate to people of that regional
  origin (no survey measures descendants abroad).

