exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
S='./'
sub('scripts/make_regional_subgroups.py',[('-122.443, 37.657, 5.5)','-122.443, 37.658, 5.7)'),
("""# (B05006). In Alameda each area's circles hold 93-98% of its immigrants. San Mateo's
# hold 95% and Santa Clara's 86-89%. In Los Angeles the areas interlock, so they hold 82%, 93% and 61%. The rest get the base share or a neighbour's.
""","""# (B05006). They hold 93-98% of each area's immigrants in Alameda, 95-96% in San Mateo and 86-90% in Santa
# Clara. In Los Angeles the areas interlock, so they hold 82%, 93% and 61%. The rest get the base share or a
# neighbour's.
""")])
sub(S+'w/geobay.py',[('(-122.443,37.657,5.5)','(-122.443,37.658,5.7)')])
sub('docs/reports/regional_subgroups_2026_12.md',[
('Alameda and Los Angeles counties are split, because their parts differ too much for one share\n(`scripts/cantonese_pums_areas_2020_2024.csv`). Alameda:','Alameda, Los Angeles, San Mateo and Santa Clara counties are split, because their parts differ too\nmuch for one share (`scripts/cantonese_pums_areas_2020_2024.csv`). Alameda:'),
('immigrants in Orange, San Bernardino or Ventura counties.\n','''immigrants in Orange, San Bernardino or Ventura counties.

San Mateo and Santa Clara:

| Area | Chinese speakers | Cantonese (90% margin) | How it is placed | Average on a test grid |
|---|---:|---:|---|---:|
| Daly City, Pacifica, South San Francisco, San Bruno | 28,501 | 0.88 (±0.03) | circle | @A |
| Millbrae, Burlingame, north San Mateo | 12,549 | 0.51 (±0.08) | circle | @B |
| Rest of San Mateo County, with Foster City, Redwood City and Menlo Park | 26,259 | 0.27 (±0.04) | county row | @C |
| Milpitas, Berryessa, East San Jose, Evergreen, with Morgan Hill and Gilroy | 44,192 | 0.47 (±0.05) | two circles | @D |
| Sunnyvale, Santa Clara, central and north San Jose | 54,431 | 0.27 (±0.04) | two circles | @E |
| Rest of Santa Clara County, with Cupertino, Palo Alto and Almaden | 86,054 | 0.18 (±0.03) | county row | @F |

The circles hold 96% and 95% of the first two San Mateo areas' immigrants and 90% and 86% of the first
two Santa Clara areas'. On the test grid San Mateo averages @G and Santa Clara @H. The Daly City circle
crosses the San Francisco line by about 170 m. No San Francisco tract centre is inside it. Gilroy and
Morgan Hill are outside the circles and get 0.18.
'''),
('| California/Santa Clara | 184,677 | 0.28 (±0.02) | 0.28 | 0.00 | 0.72 |','| California/Santa Clara (split, see above) | 184,677 | 0.28 (±0.02) | 0.18 to 0.47 | 0.00 | 0.53 to 0.82 |'),
('| California/San Mateo | 67,309 | 0.60 (±0.04) | 0.60 | 0.00 | 0.40 |','| California/San Mateo (split, see above) | 67,309 | 0.60 (±0.04) | 0.27 to 0.88 | 0.00 | 0.12 to 0.73 |')])
sub('DECISIONS.md',[('    (Alameda and Los Angeles counties CA split into four areas each, 0.21 to 0.76 and 0.26 to 0.65);\n','    (four California counties split into areas: Alameda 0.21 to 0.76, Los Angeles 0.26 to 0.65, San\n    Mateo 0.27 to 0.88, Santa Clara 0.18 to 0.47);\n')])
