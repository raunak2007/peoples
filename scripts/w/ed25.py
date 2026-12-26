exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
R=lambda p,s,c,f,h,f2,h2:(f'| {p} | {s} | {c} | {f} | 0.00 | {h} |',f'| {p} | {s} | {c} | {f} | {f2} | {h2} |')
sub('docs/reports/regional_subgroups_2026_12.md',[
("1,800 owner names in the county's parcel layer (range 1% to 7%). I counted only owners who get their mail\nat the property.\n","""1,800 owner names in the county's parcel layer (range 1% to 7%). I counted only owners who get their mail
at the property.

Multnomah County OR and St. Louis County MO are split, without the correction:

| Area | Chinese speakers | Cantonese (90% margin) | Foochow | Average on map |
|---|---:|---:|---:|---:|
| Southeast and East Portland, Gresham | 6,180 | 0.81 (±0.08) | 0.00 | 0.78 / 0.00 |
| Rest of Multnomah | 3,797 | 0.54 (±0.17) | 0.00 | 0.54 / 0.00 |
| West and inner central St. Louis County | 5,293 | 0.11 (±0.09) | 0.03 | 0.12 / 0.04 |
| Rest of St. Louis County | 4,739 | 0.38 (±0.15) | 0.15 | 0.34 / 0.13 |
| City of St. Louis | 2,373 | 0.21 (±0.16) | no names | 0.21 / 0.03 |

The city is separate from the county but geoBoundaries calls both "St. Louis" so the county row covers both.
A circle gives the city its own survey share. That share rests on 31 sample records. The city has the
county row's 3% Foochow because I have no names there. The range for the west of the county (0% to 9%
of non-Cantonese speakers) includes zero.

Five more counties get Foochow from owners who get their mail at the property, counted in each county's
public parcel data:

| County | Owner names | Foochow | Range |
|---|---:|---:|---|
| Montgomery PA | 1,336 | 0.23 | 0.16 to 0.31 |
| Hennepin MN | 790 | 0.12 | 0.06 to 0.19 |
| Miami-Dade FL | 884 | 0.12 | 0.04 to 0.20 |
| Franklin OH | 520 | 0.11 | 0.07 to 0.18 |
| Cuyahoga OH | 654 | 0.06 | 0.03 to 0.11 |

Health provider lists give about 0% in Hennepin and St. Louis County and 2% in Miami-Dade. They also gave
lower shares than owner names in Queens and Philadelphia. In Franklin only about 37% of the parcels with
these surnames have an owner who gets mail there. Multnomah's owner names give 0%.
"""),
('about 479,000 Foochow','about 489,000 Foochow'),('eighteen counties, plus','twenty-four counties, plus'),
R('Ohio/Franklin','11,099','0.25 (±0.12)','0.25','0.75','0.11','0.64'),
R('Pennsylvania/Montgomery','10,860','0.24 (±0.10)','0.24','0.76','0.23','0.53'),
R('Minnesota/Hennepin','9,643','0.24 (±0.11)','0.24','0.76','0.12','0.64'),
R('Ohio/Cuyahoga','8,688','0.44 (±0.11)','0.44','0.56','0.06','0.50'),
R('Florida/Miami-Dade','8,534','0.24 (±0.08)','0.24','0.76','0.12','0.64'),
('| Missouri/St. Louis | 10,032 | 0.24 (±0.10) | 0.24 | 0.00 | 0.76 |','| Missouri/St. Louis (split, see above) | 10,032 | 0.24 (±0.10) | 0.11 to 0.38 | 0.03 to 0.15 | 0.47 to 0.86 |'),
('| Oregon/Multnomah | 9,977 | 0.70 (±0.10) | 0.70 | 0.00 | 0.30 |','| Oregon/Multnomah (split, see above) | 9,977 | 0.70 (±0.10) | 0.54 to 0.81 | 0.00 | 0.19 to 0.46 |')])
sub('DECISIONS.md',[('Eastvale and Jurupa Valley 0.12, the rest 0.31;\n','''Eastvale and Jurupa Valley 0.12, the rest 0.31;
    Multnomah OR split on Cantonese only, Southeast and East Portland 0.81, the rest 0.54;
    St. Louis County MO split into the west 0.11 and 0.03, the rest 0.38 and 0.15, the city 0.21 and 0.03;
'''),('owners in eighteen counties','owners in twenty-four counties'),('(about 479,000\n','(about 489,000\n')])
sub(S+'body16.md',[('(168 rows)','(174 rows)'),
('- National Han splits:','''- Portland and St. Louis County MO are split. Southeast and East Portland with Gresham get 0.81 Cantonese and the rest of Multnomah County 0.54. The west of St. Louis County gets 0.11 Cantonese and 3% Foochow and the rest 0.38 and 15%.
- Five more counties get Foochow from owner names in public parcel data. Montgomery PA gets 23%, Hennepin MN 12%, Miami-Dade FL 12%, Franklin OH 11% and Cuyahoga OH 6%.
- National Han splits:'''),
('about 479,000 people','about 489,000 people'),('the 123 Chinese','the 129 Chinese'),('for all 123 rows','for all 129 rows'),
('Riverside, Fort Bend and the two','Riverside, Fort Bend, Multnomah, St. Louis and the two'),
('- The Little Saigon row','''- Health provider lists give about 0% Foochow in Hennepin and St. Louis counties and 2% in Miami-Dade. I used owner names there. The range for the west of St. Louis County includes zero.
- geoBoundaries calls both St. Louis County and the City of St. Louis "St. Louis" so the county row covers both. I added a circle that gives the city its own 0.21. That number rests on 31 sample records.
- The Little Saigon row''')],S+'body17.md')
