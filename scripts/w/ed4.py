exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
sub('scripts/make_regional_subgroups.py',[('-122.443, 37.658, 5.7)','-122.443, 37.657, 6.0)'),('-122.371, 37.573, 5.2)','-122.368, 37.574, 4.8)'),
('in Alameda, 95-96% in San Mateo and 86-90% in Santa\n# Clara.','in Alameda, 95% and 87% in San Mateo and 89% and\n# 83% in Santa Clara (these two with each tract spread over its area).')])
sub(S+'w/geobay.py',[('(-122.443,37.658,5.7),(-122.371,37.573,5.2)','(-122.443,37.657,6.0),(-122.368,37.574,4.8)')])
R='docs/reports/regional_subgroups_2026_12.md'
sub(R,[('| county row | @C |','| county row | 0.27 |'),('| circle | @A |','| circle | 0.85 |'),('| circle | @B |','| circle | 0.49 |'),('| two circles | @D |','| two circles | 0.44 |'),('| two circles | @E |','| two circles | 0.26 |'),('| county row | @F |','| county row | 0.18 |'),
('San Mateo and Santa Clara:\n\n| Area | Chinese speakers | Cantonese (90% margin) | How it is placed | Average on a test grid |','San Mateo and Santa Clara:\n\n| Area | Chinese speakers | Cantonese (90% margin) | How it is placed | Average on map |'),
('''The circles hold 96% and 95% of the first two San Mateo areas' immigrants and 90% and 86% of the first
two Santa Clara areas'. On the test grid San Mateo averages @G and Santa Clara @H. The Daly City circle
crosses the San Francisco line by about 170 m. No San Francisco tract centre is inside it. Gilroy and
Morgan Hill are outside the circles and get 0.18.
''','''The averages spread each tract's immigrants over a disc of the tract's area, because Daly City's tracts
sit right on the county line. The circles hold 95% and 87% of the first two San Mateo areas' immigrants
and 89% and 83% of the first two Santa Clara areas'. San Mateo averages 0.55 (0.57 if every tract had its
area's share) and Santa Clara 0.26 (0.27). The Daly City circle crosses the San Francisco line by about
350 m. That raises about 1,500 of San Francisco's 94,000 immigrants from 0.81 to 0.97. Gilroy and Morgan
Hill are outside the circles and get 0.18.
''')])
B='Alameda and Los Angeles counties have four areas each because one share hid a big difference.'
sub(S+'body6.md',[('(118 rows)','(124 rows)'),(B,'Four California counties are split into areas because one share hid big differences.'),
('Each county row carries the lowest share','In San Mateo, Daly City to San Bruno gets 0.88, Millbrae and Burlingame 0.51 and the rest 0.27. In Santa Clara, Milpitas and East San Jose get 0.47, Sunnyvale and central San Jose 0.27 and the rest 0.18. That rest includes Cupertino and Palo Alto. Each county row carries the lowest share'),
('the 73 Chinese','the 79 Chinese'),('for all 73 rows','for all 79 rows'),
("doesn't change the neighbouring counties.","doesn't change the neighbouring counties. San Mateo and Santa Clara pass the same conversion test. I estimate their averages at 0.55 and 0.26 against 0.57 and 0.27 if every tract had its area's share."),
("including San Gabriel city.\n","including San Gabriel city.\n- The Daly City circle crosses the San Francisco line by about 350 m. It raises about 1,500 of the 94,000 immigrants from China and Hong Kong in San Francisco from 0.81 to 0.97. Gilroy and Morgan Hill are outside every circle and get 0.18 although the survey puts them higher.\n")],S+'body7.md')
