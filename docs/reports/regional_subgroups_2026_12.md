# Regional sub-groups at home and abroad (D-051, December 2026)

Rows: `taxonomy/overlays/convert_regional_subgroups.csv` (88) and six `USA,BGD` / `CAN,BGD` rows
in `taxonomy/diaspora_overrides.csv`, all written by `scripts/make_regional_subgroups.py`
(its docstring lists the inputs and how to fetch them).

## What was wrong (docs/compositions.csv before this change)

| Country | Before |
|---|---|
| Bangladesh | Bengali 171.2 M, Sylheti 700, Chittagonian 200 |
| India | Bengali 105.1 M, Sylheti 0 |
| USA | Han unspecified 4.77 M, Cantonese 237k, Foochow 0; Bengali 448k, Sylheti 0 |
| Canada | Han unspecified 1.59 M, Cantonese 31k; Bengali 185k, Sylheti 283 |
| Australia / New Zealand | Han unspecified 1.20 M / 257k; Cantonese 101k / 12k |
| Malaysia / Thailand | Han unspecified 7.52 M / 8.30 M |

## Sylheti and Chittagonian abroad: Social Connectedness Index

Source: Meta's Social Connectedness Index (HDX, release covering 26 Dec 2025 to 25 Jan 2026,
CC0). The `gadm2` file pairs every Bangladeshi district with every US, Canadian and UK county.
Only the Bangladesh shard was read (by HTTP range request from the 5 GB zip). For each county, the
district SCIs are weighted by district population (BBS PHC 2022), and the share pointing to Sylhet
division and to Chattogram + Cox's Bazar is taken.

Raw shares understate regional origin because everyone has friends in Dhaka. Calibration (logit
scale, slope 1.43): a county with no special link keeps the national population share (Sylhet
6.7%, Chittagong + Cox's Bazar 5.6%), and the UK's Sylheti hubs (Oldham, Bradford, Luton; raw
0.68) map to 0.90, the share of British Bangladeshis from Sylhet already used for `GBR,BGD`.

| Hub | Raw Sylhet | Raw Chittagong | Sylheti | Chittagonian |
|---|---:|---:|---:|---:|
| Wayne County MI (Hamtramck, Detroit) | 0.661 | 0.033 | 0.89 | 0.03 |
| Macomb County MI (Warren, Sterling Heights) | 0.706 | 0.032 | 0.92 | 0.02 |
| Passaic County NJ (Paterson) | 0.673 | 0.035 | 0.90 | 0.03 |
| Essex County NJ (Newark, Irvington) | 0.338 | 0.048 | 0.54 | 0.05 |
| Atlantic County NJ (Atlantic City) | 0.140 | 0.231 | 0.19 | 0.38 |
| Bronx NY (Parkchester, Castle Hill) | 0.362 | 0.039 | 0.58 | 0.03 |
| Queens NY (Jackson Heights, Jamaica, Ozone Park) | 0.192 | 0.062 | 0.28 | 0.07 |
| Manhattan NY | 0.173 | 0.053 | 0.25 | 0.05 |
| Brooklyn NY (Kensington) | 0.090 | 0.114 | 0.10 | 0.15 |
| Erie County NY (Buffalo East Side) | 0.258 | 0.075 | 0.41 | 0.08 |
| Philadelphia PA | 0.270 | 0.102 | 0.43 | 0.13 |
| Gwinnett County GA | 0.193 | 0.068 | 0.29 | 0.07 |
| Suffolk County MA (Boston) | 0.096 | 0.117 | 0.11 | 0.16 |
| Middlesex County MA | 0.096 | 0.127 | 0.11 | 0.18 |
| Toronto ON | 0.379 | 0.053 | 0.61 | 0.05 |
| Montreal QC | 0.456 | 0.061 | 0.71 | 0.06 |

Non-hub counties come out near the national share (Los Angeles 0.09/0.10, Cook 0.11/0.08,
Harris 0.07/0.09, Dallas 0.08/0.12, Fairfax 0.08/0.13, Hudson 0.10/0.09), which sets the US
background at 10% / 10%. Peel (0.28) and York (0.14) set Canada's at 20% / 10%.

The hubs agree with what is known: Hamtramck's community came from Sylhet (Conant Avenue
settlement since the late 1990s), and Paterson, Buffalo's East Side, the Bronx and Toronto's
Danforth East are Sylheti-heavy. OpenStreetMap restaurant tags are too sparse to measure anything
(29 Bangladeshi-tagged restaurants in the sampled metros). They do cluster where the SCI points:
Toronto east 10, Bronx Parkchester 4, Buffalo 2, Kensington 2.

Two signals were found but not used: Brooklyn's strong ties to Noakhali (0.36 raw; there is no
Noakhailla leaf), and Atlantic City's Chittagong ties (0.38 after calibration; used).

Caveats: Facebook users are not a census. The calibration rests on one external anchor. Convert
rows act on all `sas.bengali` in a county, including West Bengal-origin Indians, which is why
hubs were limited to counties where Bengali speakers are mostly Bangladeshi (ACS 2009-2013 county
language table: Queens 50k, Kings 17k, Bronx 13k, Wayne 8k, Passaic 4k Bengali speakers).

## Cantonese and Foochow among Chinese Americans

Source: US Census Bureau, *Detailed Languages Spoken at Home*, 2009-2013 ACS (county and state
tables). The Cantonese share is Cantonese / (Cantonese + Mandarin + Wu + Hakka + Fuchow +
Kan-Hsiang) speakers. Formosan (Taiwanese Hokkien) is left out because Taiwanese are their own leaf.
Nationally the share is 0.483, and 0.342 outside the 62 counties with 5,000+ Chinese speakers. It is
applied to "Chinese, except Taiwanese" (`eas.han.unspecified`). The rest stays unspecified: mostly
Mandarin speakers from many provinces, which the ACS cannot place.

Facebook's SCI has no Hong Kong, Macau or mainland China rows in this release, so it could not
help here.

Foochow: the ACS "Fuchow" category is near zero (1,315 nationally) because speakers answer
"Chinese" or Mandarin. Queens (58k) and Brooklyn (19k) have large unnamed "Chinese" remainders,
consistent with that. Published estimates for New York City range from 70,000+ (older counts) to
150,000-200,000 (community estimates), centred on Sunset Park and East Broadway. Shares of 25%
(Brooklyn), 20% (Manhattan) and 10% (Queens) give about 100,000, the low end. OpenStreetMap has
Fuzhou restaurants in Manhattan's Chinatown, Queens and Staten Island (only 5 tagged nationally).

The data is from 2009-2013. Mainland (Mandarin-speaking) migration since then has lowered the
Cantonese share among recent arrivals. English-only Chinese Americans, who are not in the
language table, skew to the older Cantonese/Taishanese migration. The two effects pull in opposite
directions.

| County | Chinese speakers (ACS 2009-13) | Cantonese | Foochow | Left unspecified |
|---|---:|---:|---:|---:|
| California/Los Angeles | 174,385 | 0.44 | 0.00 | 0.56 |
| New York/Queens | 120,505 | 0.35 | 0.10 | 0.55 |
| New York/Kings | 91,845 | 0.52 | 0.25 | 0.23 |
| California/Santa Clara | 72,550 | 0.30 | 0.00 | 0.70 |
| California/San Francisco | 72,135 | 0.84 | 0.00 | 0.16 |
| California/Alameda | 69,165 | 0.64 | 0.00 | 0.36 |
| New York/New York | 54,690 | 0.46 | 0.20 | 0.34 |
| Illinois/Cook | 39,185 | 0.66 | 0.00 | 0.34 |
| California/Orange | 38,385 | 0.26 | 0.00 | 0.74 |
| Washington/King | 38,030 | 0.48 | 0.00 | 0.52 |
| Texas/Harris | 28,485 | 0.40 | 0.00 | 0.60 |
| California/San Diego | 27,495 | 0.38 | 0.00 | 0.62 |
| Massachusetts/Middlesex | 27,100 | 0.46 | 0.00 | 0.54 |
| California/San Mateo | 26,745 | 0.68 | 0.00 | 0.32 |
| Maryland/Montgomery | 26,460 | 0.25 | 0.00 | 0.75 |
| California/Sacramento | 19,540 | 0.80 | 0.00 | 0.20 |
| Pennsylvania/Philadelphia | 18,725 | 0.55 | 0.00 | 0.45 |
| California/Contra Costa | 17,545 | 0.55 | 0.00 | 0.45 |
| Hawaii/Honolulu | 16,790 | 0.62 | 0.00 | 0.38 |
| Virginia/Fairfax | 16,565 | 0.33 | 0.00 | 0.67 |
| Massachusetts/Norfolk | 16,000 | 0.65 | 0.00 | 0.35 |
| New Jersey/Middlesex | 15,725 | 0.37 | 0.00 | 0.63 |
| Nevada/Clark | 15,495 | 0.53 | 0.00 | 0.47 |
| Massachusetts/Suffolk | 14,645 | 0.63 | 0.00 | 0.37 |
| Texas/Fort Bend | 14,190 | 0.40 | 0.00 | 0.60 |
| New York/Suffolk | 8,400 | 0.42 | 0.00 | 0.58 |
| New York/Richmond | 8,270 | 0.89 | 0.00 | 0.11 |
| Rest of the US | 518,625 | 0.34 | 0.00 | 0.66 |

## Elsewhere

| Country | Rule | Source |
|---|---|---|
| Bangladesh | Sylhet division 90% Sylheti; Chattogram 85%, Cox's Bazar 90% Chittagonian | Language areas (Ethnologue via Wikipedia); BBS PHC 2022 |
| India | Barak Valley (Cachar, Karimganj, Hailakandi) 90% Sylheti | Census 2011 (3.62 M); Wikipedia "Barak Valley" |
| Canada | 46% Cantonese | 2021 Census: Toronto MT Mandarin 4.5%, Cantonese 4.3%; Vancouver home language 21% vs 18% |
| Australia | 30% Cantonese | ABS 2021: Mandarin 685,274, Cantonese 295,281 |
| New Zealand | 36% Cantonese | Stats NZ 2018: Northern Chinese 95,253, Yue 52,767 |
| Malaysia | Hokkien 34.2, Hakka 22.1, Cantonese 19.8, Teochew 12.4, Hainanese 4.7% | DOSM 1991 census (last with sub-groups) |
| Thailand | Teochew 56, Hakka 16, Hainanese 12, Hokkien 7, Cantonese 7% | Commonly cited; primary source not traced (low confidence) |

## Left for later

- Han, unspecified in Indonesia (3.46 M), Myanmar (1.67 M), South Africa (300k), the Philippines (88k).
- Malaysian regional patterns (Penang Hokkien, Klang Valley and Ipoh Cantonese, Sabah Hakka, Sibu Foochow).
- Noakhailla, if a leaf is wanted (Brooklyn).
- The UK's Chinese (556k unspecified) and Bangladeshis outside the Sylheti hubs.
- A newer ACS language vintage when the Census API is reachable (PUMS LANP codes 1970/2000/2030/2050).
