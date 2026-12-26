exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
sub('scripts/cantonese_pums.py',[('"Downtown and north Brooklyn": (4301, 4302, 4303, 4304, 4305, 4306, 4308, 4309, 4316)},\n','''"Downtown and north Brooklyn": (4301, 4302, 4303, 4304, 4305, 4306, 4308, 4309, 4316)},
    "36061": {"Chinatown, Lower East Side": (4103,),   # community district 3, with the East Village
              "Rest of Manhattan": None},
'''),('UNNAMED_FIX = ("36081", "36047")','UNNAMED_FIX = ("36081", "36047", "36061")')])
sub('scripts/foochow_surnames.py',[('AREAS = {   # parts of Queens and Brooklyn (community','AREAS = {   # parts of New York City (community'),
('    "Downtown and north Brooklyn": (43, 150, 164, 309, 208, 176, 127, 162),\n','    "Downtown and north Brooklyn": (43, 150, 164, 309, 208, 176, 127, 162),\n    "Rest of Manhattan": (65, 434, 289, 707, 705, 452, 266, 477),   # without community district 3\n')])
sub('scripts/make_regional_subgroups.py',[
('"06059": "Rest of Orange County"}','"06059": "Rest of Orange County",\n             "36061": "Rest of Manhattan"}'),
('"Cypress Hills", -73.899, 40.685, 0.84)],\n','''"Cypress Hills", -73.899, 40.685, 0.84)],
    "36061": [("Chinatown, Lower East Side", "Chinatown and Two Bridges", -73.990, 40.712, 1.01),
              ("Chinatown, Lower East Side", "Lower East Side", -73.972, 40.719, 0.6),
              ("Chinatown, Lower East Side", "East Village", -73.984, 40.728, 0.75)],
'''),
('    a0 = AREA_BASE.get(fips)\n','''    if county in FUZHOU:   # published borough total: the area with no surname fit gets what the others leave
        n = {a: int(r["speakers"]) for a, r in areas.items()}
        rest, = (a for a in areas if a not in SURNAME_AREAS)
        fz[rest] = round((FUZHOU[county] * sum(n.values()) - sum(fz[a] * n[a] for a in n if a != rest)) / n[rest], 3)
    a0 = AREA_BASE.get(fips)
'''),
('PUMS_CITE + ("; " + SURNAME_CITE if has_fz else "")','PUMS_CITE + ("; " + SURNAME_CITE if has_fz else "") + ("; " + FUZHOU_CITE if county in FUZHOU else "")'),
('Queens and Brooklyn count people a circle misses at the base, mostly unspecified.','Queens and Brooklyn count people a circle misses at the base, mostly unspecified.\n# Manhattan\'s circles hold 93%.')])
