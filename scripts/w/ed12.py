exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
sub('docs/reports/regional_subgroups_2026_12.md',[
('''share. It is not applied elsewhere.

Two other places with many "Chinese" answers were checked and left alone:

- Manhattan (32% name a variety): the correction gives 0.36 (±0.07). The map already has 0.37, because
  its row scales Cantonese down to make room for the published Foochow share.
- Philadelphia (30%): the''','''share. It is also used for Manhattan (below), where 32% name a variety, and nowhere else.

Philadelphia (30%) was checked and left alone. The'''),
('evidence does not support that rate. In the four','evidence does not support that rate. In the four'),
('with one mix per borough it was 16%.'.capitalize(),'''With one mix per borough it was 16%.

Manhattan is split in two, with the same correction:

| Area | Chinese speakers | Cantonese, survey | Cantonese, corrected (90% margin) | Foochow |
|---|---:|---:|---:|---:|
| Chinatown, Lower East Side, East Village (community district 3) | 30,219 | 0.67 | 0.41 (±0.08) | 0.50 |
| Rest of Manhattan | 48,831 | 0.37 | 0.33 (±0.09) | 0.02 |

The borough still totals 20% Foochow, from published estimates. The rest of Manhattan gets the 2% its
owners' surnames give and district 3 gets what is left of the 20%. Owner surnames in district 3 point the
same way but give only 24%, because its Fuzhounese mostly rent. Three circles hold 93% of the district's
immigrants from China and Hong Kong.'''),
('- Manhattan stays at 20% from published estimates.','- Manhattan stays at 20% overall from published estimates, nearly all of it in community district 3.'),
('| New York/New York | 79,050 | 0.46 (±0.06) | 0.37 | 0.20 | 0.43 |','| New York/New York (split, see above) | 79,050 | 0.46 (±0.06) | 0.33 to 0.41 | 0.02 to 0.50 | 0.09 to 0.65 |')])
import re
p='docs/reports/regional_subgroups_2026_12.md'; t=open(p).read(); i=t.index('Philadelphia (30%) was checked'); j=t.index('\n\n',i)
import textwrap; t=t[:i]+textwrap.fill(' '.join(t[i:j].split()),104)+t[j:]; open(p,'w').write(t)
sub('DECISIONS.md',[('Bensonhurst 0.87 and 0.10);\n','Bensonhurst 0.87 and 0.10;\n    Manhattan split into Chinatown/Lower East Side 0.41 and 0.50, the rest 0.33 and 0.02);\n')])
sub(S+'body10.md',[('(144 rows)','(147 rows)'),
('Manhattan uses 20% from published estimates because its Fuzhounese mostly rent.','Manhattan uses 20% from published estimates because its Fuzhounese mostly rent. Nearly all of it goes to Chinatown and the Lower East Side.'),
('- National Han splits:','- Manhattan has two areas with the same correction. Chinatown and the Lower East Side get 41% Cantonese and 50% Foochow. The rest gets 33% and 2%. Owner surnames give the 2% and Chinatown gets what is left of the borough\'s published 20%.\n- National Han splits:'),
('the 99 Chinese','the 102 Chinese'),('for all 99 rows','for all 102 rows'),
('Queens and Brooklyn pass the same conversion test.','Queens, Brooklyn and Manhattan pass the same conversion test.'),
('- The Queens and Brooklyn correction assumes','- The New York City correction assumes'),
('I checked two other places where many people answer "Chinese". Manhattan wouldn\'t change because its row already gives 0.37 and the correction gives 0.36. Philadelphia would drop','I also checked Philadelphia where many people answer "Chinese". It would drop'),
('The circles hold 68 to 96%','The Queens and Brooklyn circles hold 68 to 96%'),
('- The Little Saigon row','- Chinatown\'s 50% Foochow assumes almost all of Manhattan\'s Fuzhounese live in community district 3. Owner surnames there give only 24%.\n- The Little Saigon row')],S+'body11.md')
