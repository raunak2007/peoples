exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
sub('scripts/cantonese_pums.py',[('              "Rest of Santa Clara County": None},\n','''              "Rest of Santa Clara County": None},
    "06059": {"Little Saigon": (5912, 5913, 5916),   # Westminster, Garden Grove, Stanton, west Santa Ana
              "Rest of Orange County": None},
''')])
sub('scripts/make_regional_subgroups.py',[
('"06085": "Rest of Santa Clara County"}','"06085": "Rest of Santa Clara County",\n             "06059": "Rest of Orange County"}'),
('"Central San Jose", -121.892, 37.310, 4.6)],\n','"Central San Jose", -121.892, 37.310, 4.6)],\n    "06059": [("Little Saigon", "Little Saigon", -117.960, 33.762, 5.0)],\n'),
('so they hold 82%, 93% and 61%. The rest','so they hold 82%, 93% and 61%. Little\n# Saigon\'s circle holds 70%. The rest'),
('                         confidence="medium", note=f"{TAG}: {a}: {say(a)}.','                         confidence="low" if float(areas[a]["moe"]) >= 0.10 else "medium",\n                         note=f"{TAG}: {a}: {say(a)}.')])
sub('docs/reports/regional_subgroups_2026_12.md',[
('Alameda, Los Angeles, San Mateo and Santa Clara counties are split, because their parts differ too\nmuch for one share (`scripts/cantonese_pums_areas_2020_2024.csv`). Alameda:','Alameda, Los Angeles, San Mateo, Santa Clara and Orange counties are split, because their parts differ\ntoo much for one share (`scripts/cantonese_pums_areas_2020_2024.csv`). Alameda:'),
('Hill are outside the circles and get 0.18.\n','''Hill are outside the circles and get 0.18.

Orange County gets one circle, for Little Saigon (Westminster, Garden Grove, Stanton, west Santa Ana).
Its 5,183 Chinese speakers are 0.58 (±0.12) Cantonese against 0.22 (±0.03) in the rest of the county. The
row is low confidence because only 129 sample records name a variety. About 43% of its Cantonese speakers
were born in Vietnam, so their share says little about Hong Kong or Guangdong migration. The circle holds
70% of the area's immigrants from China and Hong Kong and about 70 people from outside it. The other
parts of the county are too close to each other for the survey to separate.
'''),
('| California/Orange | 91,026 | 0.24 (±0.03) | 0.24 | 0.00 | 0.76 |','| California/Orange (split, see above) | 91,026 | 0.24 (±0.03) | 0.22 to 0.58 | 0.00 | 0.42 to 0.78 |')])
sub('DECISIONS.md',[('(four California counties split','(five California counties split'),('Santa Clara 0.18 to 0.47);','Santa Clara 0.18 to 0.47, Orange 0.22 and 0.58 in Little Saigon);')])
sub(S+'body7.md',[('(124 rows)','(125 rows)'),('Four California counties are split','Five California counties are split'),
('That rest includes Cupertino and Palo Alto.','That rest includes Cupertino and Palo Alto. In Orange County, Little Saigon gets 0.58 and the rest 0.22.'),
('the 79 Chinese','the 80 Chinese'),('for all 79 rows','for all 80 rows'),
('San Mateo and Santa Clara pass the same conversion test.','San Mateo, Santa Clara and Orange pass the same conversion test.'),('I estimate their averages at','I estimate the San Mateo and Santa Clara averages at'),
('although the survey puts them higher.\n','although the survey puts them higher.\n- The Little Saigon row is low confidence. Its margin is 0.12 and about 43% of the Cantonese speakers there were born in Vietnam. Its circle holds 70% of the area\'s immigrants from China and Hong Kong.\n')],S+'body8.md')
