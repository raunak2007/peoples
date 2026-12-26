exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
sub('docs/reports/regional_subgroups_2026_12.md',[
('''None in Boston do.
''','''None in Boston do.

King County WA is split on Cantonese only, without the correction:

| Area | Chinese speakers | Cantonese (90% margin) | Average on map |
|---|---:|---:|---:|
| Southeast and West Seattle | 9,939 | 0.77 (±0.09) | 0.75 |
| Renton, Tukwila, Burien | 8,712 | 0.64 (±0.11) | 0.61 |
| Kent, Auburn, Federal Way | 6,772 | 0.48 (±0.12) | 0.42 |
| Rest of the county, with Bellevue, Redmond and the rest of Seattle | 83,239 | 0.24 (±0.03) | 0.24 |

The rest includes Shoreline, Bothell and Woodinville, which have 0.40 (±0.10) on their own. They are too
spread out for a circle. Foochow stays at 0 here. The latest buyer names in the county assessor's sales
file (about 14,300 with one of the eight surnames) give 1% and every area's range includes zero. The circles hold 96%, 74% and 69%
of the three areas' immigrants from China and Hong Kong. Another 18% of the Renton area falls in a neighbour's circle.
'''),
('| Washington/King | 108,662 | 0.35 (±0.03) | 0.35 | 0.00 | 0.65 |','| Washington/King (split, see above) | 108,662 | 0.35 (±0.03) | 0.24 to 0.77 | 0.00 | 0.23 to 0.76 |')])
sub('DECISIONS.md',[('Malden and Medford at 0.60 and 0.06);\n','Malden and Medford at 0.60 and 0.06;\n    King WA split on Cantonese only, Southeast and West Seattle 0.77, Renton 0.64, Kent 0.48, the rest 0.24);\n')])
sub(S+'body12.md',[('(151 rows)','(154 rows)'),
('- National Han splits:','- King County WA had one share for very different areas. Southeast and West Seattle get 0.77 Cantonese, Renton 0.64, Kent to Federal Way 0.48 and the rest 0.24. The rest includes Bellevue, Redmond and North Seattle. Foochow is still 0 there because buyer names in the county\'s sales file give about 1% with a range that includes zero.\n- National Han splits:'),
('the 106 Chinese','the 109 Chinese'),('for all 106 rows','for all 109 rows'),
('Manhattan and the two Massachusetts counties pass','Manhattan, King and the two Massachusetts counties pass'),
('- The Little Saigon row','- Shoreline, Bothell and Woodinville get King County\'s 0.24 although the survey puts them at 0.40. They are too spread out for a circle.\n- The Little Saigon row')],S+'body13.md')
