exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
import sys; N=sys.argv[1]
S='./'
sub('docs/reports/regional_subgroups_2026_12.md',[
('''Three circles hold 93% of the district's
immigrants from China and Hong Kong.
''','''Three circles hold 93% of the district's
immigrants from China and Hong Kong.

Norfolk and Middlesex counties MA are split too, without the correction:

| Area | Chinese speakers | Cantonese (90% margin) | Foochow | Average on map, Cantonese / Foochow |
|---|---:|---:|---:|---:|
| Quincy | 15,439 | 0.69 (±0.11) | 0.24 | 0.68 / 0.23 |
| Braintree, Randolph, Weymouth, Norwood, Canton, Sharon | 10,542 | 0.75 (±0.11) | 0.08 | 0.68 / 0.08 |
| Rest of Norfolk County, with Brookline and Needham | 10,193 | 0.30 (±0.08) | 0.05 | 0.30 / 0.05 |
| Malden, Medford | 11,073 | 0.60 (±0.12) | 0.06 | 0.53 / 0.06 |
| Rest of Middlesex County, with Cambridge, Newton and Lexington | 49,323 | 0.24 (±0.04) | 0.04 | 0.24 / 0.04 |

Foochow comes from owner names by town in the state's assessor records (MassGIS L3_ASSESS). The Malden
and Middlesex ranges include zero. The circles hold 98% of
Quincy's immigrants from China and Hong Kong, 84% in the Braintree to Sharon area and 82% in Malden and
Medford. About 80 immigrants in Plymouth and Bristol counties fall inside a circle. None in Boston do.
'''),
('about 461,000 Foochow nationally',f'about {N} Foochow nationally'),
('including all of California and Texas and Massachusetts outside Suffolk, have no name data here and stay at 0,','including all of California and Texas, have no name data here and stay at 0,'),
('twelve counties, plus Connecticut and North Carolina\n','fourteen counties, plus Connecticut and North Carolina\n'),
('| Massachusetts/Middlesex | 60,396 | 0.31 (±0.04) | 0.31 | 0.00 | 0.69 |','| Massachusetts/Middlesex (split, see above) | 60,396 | 0.31 (±0.04) | 0.24 to 0.60 | 0.04 to 0.06 | 0.34 to 0.73 |'),
('| Massachusetts/Norfolk | 36,174 | 0.61 (±0.06) | 0.61 | 0.00 | 0.39 |','| Massachusetts/Norfolk (split, see above) | 36,174 | 0.61 (±0.06) | 0.30 to 0.75 | 0.05 to 0.24 | 0.07 to 0.65 |')])
sub('DECISIONS.md',[('0.41 and 0.50, the rest 0.33 and 0.02);\n','0.41 and 0.50, the rest 0.33 and 0.02;\n    Norfolk MA split with Quincy at 0.69 and 0.24, Middlesex MA with Malden and Medford at 0.60 and 0.06);\n'),('owners in twelve counties','owners in fourteen counties'),('(about 461,000\n',f'(about {N}\n')])
sub(S+'body11.md',[('(147 rows)','(151 rows)'),
('- National Han splits:','- Norfolk and Middlesex counties MA had no Foochow because I had no names there. I now use owner names from the state\'s assessor records. Quincy gets 69% Cantonese and 24% Foochow. Braintree to Sharon gets 75% and 8%. Malden and Medford get 60% and 6%. The rest of Norfolk gets 30% and 5% and the rest of Middlesex 24% and 4%.\n- National Han splits:'),
('about 461,000 people',f'about {N} people'),('the 102 Chinese','the 106 Chinese'),('for all 102 rows','for all 106 rows'),
('Queens, Brooklyn and Manhattan pass','Queens, Brooklyn, Manhattan and the two Massachusetts counties pass'),
('California or Texas or for the rest of Massachusetts. Those','California or Texas. Those'),
('- The Little Saigon row','- Malden\'s and Middlesex\'s Foochow ranges include zero.\n- The Little Saigon row')],S+'body12.md')
