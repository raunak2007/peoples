exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
sub('scripts/cantonese_pums.py',[('              "Rest of Riverside County": None},\n','''              "Rest of Riverside County": None},
    "41051": {"Southeast and East Portland, Gresham": (5102, 5103, 5116),
              "Rest of Multnomah County": None},
    "29189": {"West and inner central St. Louis County": (1904, 1905),
              "Rest of St. Louis County": None},
''')])
sub('scripts/foochow_surnames.py',[('    # same, county parcel layer\n','''    # same, county parcel layer
    "Franklin County, OH": (18, 62, 63, 98, 96, 62, 43, 78),            # same, auditor's parcels
    "Montgomery County, PA": (77, 162, 152, 251, 223, 138, 103, 230),   # same, county parcel layer
    "Hennepin County, MN": (42, 88, 57, 131, 167, 115, 54, 136),        # same, county parcel layer
    "Cuyahoga County, OH": (23, 77, 62, 121, 121, 75, 65, 109),         # same, county parcel layer
    "Miami-Dade County, FL": (40, 95, 62, 191, 138, 122, 66, 170),      # same, property appraiser's layer
'''),('    "Rest of Fort Bend County": (69, 315, 223, 552, 512, 329, 217, 370),\n','''    "Rest of Fort Bend County": (69, 315, 223, 552, 512, 329, 217, 370),
    # St. Louis County MO: county parcel layer, owners whose mail goes to the property, parcels placed in PUMAs
    "West and inner central St. Louis County": (13, 90, 44, 98, 114, 70, 50, 85),
    "Rest of St. Louis County": (24, 63, 37, 72, 66, 49, 34, 58),
''')])
sub('scripts/make_regional_subgroups.py',[('"06065": "Eastvale, Jurupa Valley"}','"06065": "Eastvale, Jurupa Valley", "41051": "Rest of Multnomah County",\n             "29189": "West and inner central St. Louis County"}'),
('"Palm Springs and Palm Desert", -116.381, 33.774, 14.98)],\n','''"Palm Springs and Palm Desert", -116.381, 33.774, 14.98)],
    "41051": [("Southeast and East Portland, Gresham", "East Portland and Gresham", -122.480, 45.516, 6.48),
              ("Southeast and East Portland, Gresham", "Southeast Portland", -122.599, 45.480, 3.52)],
    "29189": [("Rest of St. Louis County", "Maryland Heights, Bridgeton and Florissant", -90.425, 38.737, 7.41),
              ("Rest of St. Louis County", "Ballwin, Manchester and Fenton", -90.574, 38.515, 10.57),
              ("Rest of St. Louis County", "Webster Groves, Affton and Mehlville", -90.378, 38.545, 6.68)],
''')])
