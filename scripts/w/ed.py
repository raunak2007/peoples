def sub(p,prs,q=None):
    t=open(p,encoding='utf-8').read()
    for a,b in prs:
        assert t.count(a)==1,(p,a[:60],t.count(a)); t=t.replace(a,b)
    open(q or p,'w',encoding='utf-8').write(t)
sub('scripts/make_regional_subgroups.py',[('"Monterey Park, Alhambra and Rosemead"','"Monterey Park, Alhambra and San Gabriel"')])
sub('docs/reports/regional_subgroups_2026_12.md',[
('Alameda County CA is split, because its parts differ too much for one share\n(`scripts/cantonese_pums_areas_2020_2024.csv`):\n','Alameda and Los Angeles counties are split, because their parts differ too much for one share\n(`scripts/cantonese_pums_areas_2020_2024.csv`). Alameda:\n'),
('''outside every circle get the Berkeley share, so the county averages 0.54 on a test grid against 0.55
in the survey.
''','''outside every circle get the Berkeley share, so the county averages 0.54 on a test grid against 0.55
in the survey.

Los Angeles:

| Area | Chinese speakers | Cantonese (90% margin) | How it is placed | Average on a test grid |
|---|---:|---:|---|---:|
| Chinatown, Downtown, Northeast LA | 20,756 | 0.65 (±0.07) | circle | 0.58 |
| Monterey Park to West Covina, with Alhambra and El Monte | 123,625 | 0.56 (±0.03) | three circles | 0.53 |
| Arcadia, San Gabriel, Temple City, Pasadena | 68,114 | 0.38 (±0.04) | two circles | 0.39 |
| Rest of the county, with Diamond Bar, Rowland Heights and the Westside | 158,000 | 0.26 (±0.02) | county row | 0.27 |

These areas interlock, so the circles fit less well than in Alameda. They hold 82%, 93% and 61% of the
first three areas' immigrants from China and Hong Kong. Another 21% of the Arcadia and Pasadena area
falls in a neighbour's circle, San Gabriel city among them, and gets 0.56. The county averages 0.40
on the test grid against 0.41 in the survey. Weighted by those immigrants, a tract's share is on average
0.03 from its area's survey share. With one share for the whole county it was 0.13. No circle reaches
immigrants in Orange, San Bernardino or Ventura counties.
'''),
('| California/Los Angeles | 370,495 | 0.41 (±0.02) | 0.41 | 0.00 | 0.59 |','| California/Los Angeles (split, see above) | 370,495 | 0.41 (±0.02) | 0.26 to 0.65 | 0.00 | 0.35 to 0.74 |')])
sub('DECISIONS.md',[('    (Alameda County CA split into four areas, 0.21 to 0.76);\n','    (Alameda and Los Angeles counties CA split into four areas each, 0.21 to 0.76 and 0.26 to 0.65);\n')])
sub(S:='./body5.md',[
('(112 rows)','(118 rows)'),
('Alameda County CA has four areas because one share hid a big difference. Oakland to Hayward gets 0.76, Fremont 0.33, the Tri-Valley 0.40 and Berkeley 0.21. The county row carries the Berkeley share and four circles that don\'t overlap raise the rest.',
 'Alameda and Los Angeles counties have four areas each because one share hid a big difference. In Alameda, Oakland to Hayward gets 0.76, Fremont 0.33, the Tri-Valley 0.40 and Berkeley 0.21. In Los Angeles, Chinatown and Northeast LA get 0.65, Monterey Park to West Covina 0.56, Arcadia and Pasadena 0.38 and the rest 0.26. The rest includes Diamond Bar, Rowland Heights and the Westside. Each county row carries the lowest share and circles that don\'t overlap raise the other areas.'),
('I regenerated the 67 Chinese American rows','I regenerated the 73 Chinese American rows'),
('for all 67 rows and the shares','for all 73 rows and the shares'),
('No cell converts twice and the county averages 0.54 against 0.55 in the survey.','No cell converts twice and the county averages 0.54 against 0.55 in the survey. The same test on Los Angeles gives 0.40 against 0.41 and doesn\'t change the neighbouring counties.'),
('- Convert rows act on all `sas.bengali`','- The Los Angeles areas interlock so circles only approximate them. Only 61% of immigrants in the Arcadia and Pasadena area fall in its own circles. Another 21% fall in a neighbour\'s circle and get 0.56, including San Gabriel city.\n- Convert rows act on all `sas.bengali`'),
],'./body6.md')
