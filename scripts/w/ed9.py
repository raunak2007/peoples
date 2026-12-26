import json
exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
Z=json.load(open(S+'w/nyc_z.json'))
mp=[(.20,.50),(.38,.44),(.35,.35),(.33,.20),(.27,.51),(.52,.22),(.26,.59),(.53,.30),(.85,.10),(.71,.15),(.48,.07)]
tab='\n'.join(f"| {k} | {v['T']:,} | {v['sv']:.2f} | {v['C']:.2f} (±{v['moe']:.2f}) | {v['F']:.2f} | {m[0]:.2f} / {m[1]:.2f} |" for (k,v),m in zip(Z.items(),mp))
R='docs/reports/regional_subgroups_2026_12.md'
sub(R,[('other\nparts of the county are too close to each other for the survey to separate.\n','''other
parts of the county are too close to each other for the survey to separate.

Queens and Brooklyn are split into eleven areas made of community districts, for Cantonese and Foochow:

| Area | Chinese speakers | Cantonese, survey | Cantonese, corrected (90% margin) | Foochow | Average on map, Cantonese / Foochow |
|---|---:|---:|---:|---:|---:|
'''+tab+'''

Fujianese speakers often answer only "Chinese". In Sunset Park 85% of speakers do, so its survey share
of 0.65 comes from the other 15% and overstates Cantonese. In Bensonhurst and Sheepshead Bay, where few
owners have Fujianese surnames, 40% of speakers name a variety. The corrected share assumes Cantonese
speakers name theirs at that rate everywhere in the two boroughs, and never exceeds the survey share.
The correction does not use surnames, but it agrees better with them: across 17 neighbourhoods its
correlation with the Fujianese share fitted from surnames alone is -0.73, against -0.59 for the survey
share. It is not applied elsewhere. Philadelphia and Manhattan also have many "Chinese" answers and may
be overstated for the same reason.

Foochow is fitted to the same city property roll as before, with each block placed in its community
district by PLUTO. The county rows carry the lowest Cantonese and the lowest Foochow share of any area
and 19 circles raise them. Each area's circles hold 68 to 96% of its immigrants from China and Hong Kong.
People they miss mostly stay unspecified, so Queens averages 0.30 Cantonese and 0.40 Foochow on the map
(0.31 and 0.43 if none were missed) and Brooklyn 0.59 and 0.25 (0.62 and 0.28). An immigrant's place on
the map has on average 3% of its mix wrong. With one mix per borough it was 16%.
'''),
('about 442,000 Foochow nationally and 189,000 in New York City, near the\ntop of the published range for the city.','about 461,000 Foochow nationally and 208,000 in New York City, just\nabove the published range for the city.'),
('| New York/Queens | 213,990 | 0.40 (±0.03) | 0.40 | 0.38 | 0.22 |','| New York/Queens (split, see above) | 213,990 | 0.40 (±0.03) | 0.20 to 0.66 | 0.19 to 0.55 | 0.12 to 0.61 |'),
('| New York/Kings | 165,721 | 0.73 (±0.03) | 0.73 | 0.20 | 0.07 |','| New York/Kings (split, see above) | 165,721 | 0.73 (±0.03) | 0.25 to 0.87 | 0.06 to 0.67 | 0.02 to 0.68 |')])
sub('DECISIONS.md',[('Orange 0.22 and 0.58 in Little Saigon);\n','Orange 0.22 and 0.58 in Little Saigon;\n    Queens and Brooklyn split into eleven areas, corrected for Fujianese who answer only "Chinese":\n    Flushing 0.20 Cantonese and 0.55 Foochow, Sunset Park 0.25 and 0.67, Bensonhurst 0.87 and 0.10);\n'),('(about 442,000\n','(about 461,000\n')])
sub(S+'body8.md',[('(125 rows)','(144 rows)'),
('Queens gets 38%, Philadelphia 42%, Brooklyn 20%, Cook','Philadelphia gets 42%, Cook'),
('about 442,000 people nationally and 189,000 in New York City','about 461,000 people nationally and 208,000 in New York City'),
('- National Han splits:','- Queens and Brooklyn have eleven areas with their own Cantonese and Foochow shares. Flushing gets 20% Cantonese and 55% Foochow. Sunset Park and Borough Park get 25% and 67%. Bensonhurst gets 87% and 10%. In Sunset Park 85% of speakers told the ACS only "Chinese" and the raw share of 0.65 came from the other 15%. I corrected both boroughs with the rate at which speakers name a variety in Bensonhurst and Sheepshead Bay (40%). The correction doesn\'t use surnames but agrees with them better than the raw share does. The county rows carry the lowest shares and 19 circles raise them.\n- National Han splits:'),
('the 80 Chinese','the 99 Chinese'),('for all 80 rows','for all 99 rows'),
('San Mateo, Santa Clara and Orange pass the same conversion test.','San Mateo, Santa Clara, Orange, Queens and Brooklyn pass the same conversion test.'),
('Wenzhou also has many Zhengs, which could inflate Queens.','Wenzhou also has many Zhengs, which could inflate Queens. New York City\'s 208,000 is just above the published range.'),
('- The Little Saigon row','- The Queens and Brooklyn correction assumes Cantonese speakers name their variety at the same rate in every neighborhood. I didn\'t apply it to Philadelphia or Manhattan where many people also answer "Chinese". The circles hold 68 to 96% of each area\'s immigrants and the rest mostly count as unspecified.\n- The Little Saigon row')],S+'body9.md')
