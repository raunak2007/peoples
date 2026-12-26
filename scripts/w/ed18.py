exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
sub('docs/reports/regional_subgroups_2026_12.md',[
("Another 18% of the Renton area falls in a neighbour's circle.\n","""Another 18% of the Renton area falls in a neighbour's circle.

Honolulu and Clark County NV are split too, without the correction:

| Area | Chinese speakers | Cantonese (90% margin) | Foochow | Average on map, Cantonese / Foochow |
|---|---:|---:|---:|---:|
| Waikiki, Makiki, Manoa | 8,555 | 0.35 (±0.12) | 0.05 | 0.36 / 0.06 |
| Rest of Oahu | 25,519 | 0.63 (±0.08) | 0.08 | 0.62 / 0.08 |
| Spring Valley NV, with the Las Vegas Chinatown | 13,557 | 0.55 (±0.13) | 0 | 0.52 / 0 |
| Rest of Clark County NV | 18,504 | 0.34 (±0.08) | 0 | 0.35 / 0 |

Foochow in Honolulu comes from 2,300 owner names in the county's property tax records. I counted only
owners with a Hawaii mailing address. A smaller list of health providers gives about 2% for the county
against 7% here. Foochow stays at 0 in Clark County because owner names there give about 2% with a range
that includes zero. Three circles hold 96% of the immigrants from China and Hong Kong on the rest of Oahu.
One circle holds 84% of those in Spring Valley.
"""),
('about 471,000 Foochow','about 475,000 Foochow'),('fourteen counties, plus','fifteen counties, plus'),
('| Hawaii/Honolulu | 34,074 | 0.57 (±0.07) | 0.57 | 0.00 | 0.43 |','| Hawaii/Honolulu (split, see above) | 34,074 | 0.57 (±0.07) | 0.35 to 0.63 | 0.05 to 0.08 | 0.29 to 0.60 |'),
('| Nevada/Clark | 32,061 | 0.42 (±0.07) | 0.42 | 0.00 | 0.58 |','| Nevada/Clark (split, see above) | 32,061 | 0.42 (±0.07) | 0.34 to 0.55 | 0.00 | 0.45 to 0.66 |')])
sub('DECISIONS.md',[('Renton 0.64, Kent 0.48, the rest 0.24);\n','Renton 0.64, Kent 0.48, the rest 0.24;\n    Honolulu split into Waikiki to Manoa 0.35 and 0.05, the rest 0.63 and 0.08;\n    Clark NV split on Cantonese only, Spring Valley 0.55, the rest 0.34);\n'),('owners in fourteen counties','owners in fifteen counties'),('(about 471,000\n','(about 475,000\n')])
sub(S+'body13.md',[('(154 rows)','(158 rows)'),
('- National Han splits:','- Honolulu gets 0.35 Cantonese from Waikiki to Manoa and 0.63 on the rest of Oahu. Owner names from the county\'s tax records give 5% and 8% Foochow. In Clark County NV, Spring Valley gets 0.55 Cantonese and the rest 0.34. I left Foochow at 0 there because its range includes zero.\n- National Han splits:'),
('about 471,000 people','about 475,000 people'),('the 109 Chinese','the 113 Chinese'),('for all 109 rows','for all 113 rows'),
('King and the two Massachusetts counties pass','King, Honolulu, Clark and the two Massachusetts counties pass'),
('- The Little Saigon row','- Honolulu\'s Foochow share rests on homeowners. A smaller list of health providers gives about 2% for the county against 7%.\n- The Little Saigon row')],S+'body14.md')
