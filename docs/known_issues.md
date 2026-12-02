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

## Known and pending (no need to report)

- Regional peoples of Spain, Italy and France (Catalan, Basque, Galician, Sardinian, Breton …)
  are not shown separately (open question for the owner).
- Audit 5 deferred items (151; see the *_resolution.csv files and taxonomy/proposed/*_notes.md):
  placement inside modelled countries (Indonesian provinces, Kabul, Syrian Druze/Alawite areas),
  Azad Kashmir and Gilgit-Baltistan, survey-based African countries fitted to the 2025 grid
  rather than the survey's national shares (deliberate), Canada's multiple-origin scaling.
- Displacement figures are estimates: Ukraine's occupied areas (low confidence), Gaza outside the
  displacement sites (modelled), approximate camp counts where noted in camps.csv.
- Indians in Myanmar and Kenya use India's national language mix (no cited split found).
- Post-census migrants are added only for people born in Ukraine, Venezuela and Hong Kong.
