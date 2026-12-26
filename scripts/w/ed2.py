def sub(p,prs,q=None):
    t=open(p,encoding='utf-8').read()
    for a,b in prs:
        assert t.count(a)==1,(p,a[:60],t.count(a)); t=t.replace(a,b)
    open(q or p,'w',encoding='utf-8').write(t)
sub('scripts/cantonese_pums.py',[('              "Rest of Los Angeles County": None},\n','''              "Rest of Los Angeles County": None},
    "06081": {"Daly City to San Bruno": (8101, 8102),   # with Pacifica, South San Francisco
              "Millbrae, Burlingame, north San Mateo": (8103,),
              "Rest of San Mateo County": None},
    "06085": {"Milpitas, East San Jose, Evergreen": (8505, 8506, 8518, 8520, 8521),   # with Gilroy, Morgan Hill
              "Sunnyvale, Santa Clara, central San Jose": (8510, 8516, 8517, 8519),
              "Rest of Santa Clara County": None},
''')])
sub('scripts/make_regional_subgroups.py',[
('AREA_BASE = {"06001": "Berkeley, Albany", "06037": "Rest of Los Angeles County"}\n','''AREA_BASE = {"06001": "Berkeley, Albany", "06037": "Rest of Los Angeles County",
             "06081": "Rest of San Mateo County", "06085": "Rest of Santa Clara County"}
'''),
('In Los Angeles the areas\n# interlock, so the circles hold 82%, 93% and 61%.','San Mateo\'s\n# hold 95% and Santa Clara\'s 86-89%. In Los Angeles the areas interlock, so they hold 82%, 93% and 61%.'),
('"Arcadia and Temple City", -118.058, 34.140, 4.3)],\n','''"Arcadia and Temple City", -118.058, 34.140, 4.3)],
    "06081": [("Daly City to San Bruno", "Daly City, Pacifica and South San Francisco", -122.443, 37.657, 5.5),
              ("Millbrae, Burlingame, north San Mateo", "Millbrae and Burlingame", -122.371, 37.573, 5.2)],
    "06085": [("Milpitas, East San Jose, Evergreen", "Milpitas, Berryessa and East San Jose", -121.830, 37.419, 8.2),
              ("Milpitas, East San Jose, Evergreen", "Evergreen", -121.766, 37.296, 5.9),
              ("Sunnyvale, Santa Clara, central San Jose", "Sunnyvale and Santa Clara", -121.996, 37.369, 5.4),
              ("Sunnyvale, Santa Clara, central San Jose", "Central San Jose", -121.892, 37.310, 4.6)],
'''),
('''    circles = AREA_CIRCLES[fips]
    for i, (_, n1, x1, y1, r1) in enumerate(circles):
''','''    circles = AREA_CIRCLES[fips]
    everywhere = [c for cs in AREA_CIRCLES.values() for c in cs]   # neighbouring counties' circles count too
    for i, (_, n1, x1, y1, r1) in enumerate(everywhere):
'''),
('in circles[:i]:','in everywhere[:i]:')])
