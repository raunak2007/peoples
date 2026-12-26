exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
sub('docs/reports/regional_subgroups_2026_12.md',[
("One circle holds 84% of those in Spring Valley.\n","""One circle holds 84% of those in Spring Valley.

San Bernardino County CA and Fort Bend County TX are split too, without the correction:

| Area | Chinese speakers | Cantonese (90% margin) | Foochow | Average on map, Cantonese / Foochow |
|---|---:|---:|---:|---:|
| Chino, Chino Hills | 19,531 | 0.18 (±0.06) | 0 | 0.18 / 0 |
| Rest of San Bernardino County | 24,863 | 0.32 (±0.08) | 0 | 0.31 / 0 |
| Katy side of Fort Bend (Cinco Ranch, Fulshear) | 12,840 | 0.12 (±0.10) | 0.05 | 0.12 / 0.05 |
| Rest of Fort Bend, with Sugar Land | 17,809 | 0.31 (±0.12) | 0.05 | 0.30 / 0.05 |

Fort Bend's Foochow comes from about 4,500 owner names in the appraisal district's public data. Maricopa
County AZ is not split but gets 4% Foochow from about 2,800 owner names in the assessor's parcel data. I
counted only owners who get their mail at the property. Both ranges come close to zero. San Bernardino
stays at 0 because I only have names from licence lists there. The circles hold 87% of the immigrants from
China and Hong Kong outside Chino in San Bernardino and 97% of those outside the Katy side in Fort Bend.
"""),
('about 475,000 Foochow','about 478,000 Foochow'),('fifteen counties, plus','seventeen counties, plus'),
('including all of California and Texas, have no name data here','including all of California and most of Texas, have no name data here'),
('| California/San Bernardino | 44,394 | 0.25 (±0.05) | 0.25 | 0.00 | 0.75 |','| California/San Bernardino (split, see above) | 44,394 | 0.25 (±0.05) | 0.18 to 0.32 | 0.00 | 0.68 to 0.82 |'),
('| Texas/Fort Bend | 30,649 | 0.23 (±0.10) | 0.23 | 0.00 | 0.77 |','| Texas/Fort Bend (split, see above) | 30,649 | 0.23 (±0.10) | 0.12 to 0.31 | 0.05 | 0.64 to 0.83 |'),
('| Arizona/Maricopa | 27,284 | 0.30 (±0.08) | 0.30 | 0.00 | 0.70 |','| Arizona/Maricopa | 27,284 | 0.30 (±0.08) | 0.30 | 0.04 | 0.66 |')])
sub('DECISIONS.md',[('Spring Valley 0.55, the rest 0.34);\n','Spring Valley 0.55, the rest 0.34;\n    San Bernardino split on Cantonese only, Chino 0.18, the rest 0.32;\n    Fort Bend TX split into the Katy side 0.12 and the rest 0.31, both 0.05 Foochow);\n'),('owners in fifteen counties','owners in seventeen counties'),('(about 475,000\n','(about 478,000\n')])
sub(S+'body14.md',[('(158 rows)','(163 rows)'),
('- National Han splits:','- San Bernardino County gets 0.18 Cantonese in Chino and Chino Hills and 0.32 elsewhere. In Fort Bend County TX the Katy side gets 0.12 and the rest 0.31. Owner names give Fort Bend 5% Foochow and Maricopa County AZ 4%.\n- National Han splits:'),
('about 475,000 people','about 478,000 people'),('the 113 Chinese','the 118 Chinese'),('for all 113 rows','for all 118 rows'),
('Honolulu, Clark and the two','Honolulu, Clark, San Bernardino, Fort Bend and the two'),
('the listed counties in California or Texas. Those','the listed counties in California or for those in Texas other than Fort Bend. Those'),
('- The Little Saigon row','- The Foochow ranges for Fort Bend and Maricopa come close to zero.\n- The Little Saigon row')],S+'body15.md')
