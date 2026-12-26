exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
sub('docs/reports/regional_subgroups_2026_12.md',[
("China and Hong Kong outside Chino in San Bernardino and 97% of those outside the Katy side in Fort Bend.\n","""China and Hong Kong outside Chino in San Bernardino and 97% of those outside the Katy side in Fort Bend.

Riverside County CA is split on Cantonese only, without the correction:

| Area | Chinese speakers | Cantonese (90% margin) | Average on map |
|---|---:|---:|---:|
| Eastvale, Jurupa Valley | 8,342 | 0.12 (±0.10) | 0.12 |
| Rest of Riverside County | 15,697 | 0.31 (±0.08) | 0.28 |

Five circles hold 87% of the immigrants from China and Hong Kong outside Eastvale and Jurupa Valley.
Real estate licensees and health providers there suggest 6% to 8% Foochow. I left it at 0 because licence
lists disagree with owner names elsewhere. Snohomish County WA is not split but gets 4% Foochow from about
1,800 owner names in the county's parcel layer (range 1% to 7%). I counted only owners who get their mail
at the property.
"""),
('about 478,000 Foochow','about 479,000 Foochow'),('seventeen counties, plus','eighteen counties, plus'),
('| California/Riverside | 24,039 | 0.25 (±0.07) | 0.25 | 0.00 | 0.75 |','| California/Riverside (split, see above) | 24,039 | 0.25 (±0.07) | 0.12 to 0.31 | 0.00 | 0.69 to 0.88 |'),
('| Washington/Snohomish | 11,812 | 0.36 (±0.09) | 0.36 | 0.00 | 0.64 |','| Washington/Snohomish | 11,812 | 0.36 (±0.09) | 0.36 | 0.04 | 0.61 |')])
sub('DECISIONS.md',[('Chino 0.18, the rest 0.32;\n','Chino 0.18, the rest 0.32;\n    Riverside split on Cantonese only, Eastvale and Jurupa Valley 0.12, the rest 0.31;\n'),('owners in seventeen counties','owners in eighteen counties'),('(about 478,000\n','(about 479,000\n')])
sub(S+'body15.md',[('(163 rows)','(168 rows)'),
('- National Han splits:','- Riverside County CA gets 0.12 Cantonese in Eastvale and Jurupa Valley and 0.31 elsewhere. Snohomish County WA gets 4% Foochow from owner names.\n- National Han splits:'),
('about 478,000 people','about 479,000 people'),('the 118 Chinese','the 123 Chinese'),('for all 118 rows','for all 123 rows'),
('San Bernardino, Fort Bend and the two','San Bernardino, Riverside, Fort Bend and the two'),
('- The Little Saigon row','- Licence lists suggest 6% to 8% Foochow in Riverside County. I left it at 0 because those lists disagree with owner names elsewhere.\n- The Little Saigon row')],S+'body16.md')
