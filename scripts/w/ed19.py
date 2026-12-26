exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
sub('scripts/cantonese_pums.py',[('              "Rest of Clark County": None},\n','''              "Rest of Clark County": None},
    "06071": {"Chino, Chino Hills": (7119,),
              "Rest of San Bernardino County": None},
    "48157": {"Katy side, Cinco Ranch, Fulshear": (4904, 4906),
              "Rest of Fort Bend County": None},
''')])
sub('scripts/foochow_surnames.py',[('   # City of Boston only\n','''   # City of Boston only
    "Maricopa County, AZ": (61, 277, 332, 543, 495, 403, 268, 388),    # Assessor parcels, mail goes to the property
'''),('    "Rest of Oahu": (49, 107, 219, 331, 169, 154, 110, 254),\n','''    "Rest of Oahu": (49, 107, 219, 331, 169, 154, 110, 254),
    # Fort Bend County TX: FBCAD public parcel data, owners whose mail goes to the property, by ZIP
    "Katy side, Cinco Ranch, Fulshear": (51, 309, 128, 290, 391, 265, 130, 324),
    "Rest of Fort Bend County": (69, 315, 223, 552, 512, 329, 217, 370),
''')])
sub('scripts/make_regional_subgroups.py',[('"32003": "Rest of Clark County"}','"32003": "Rest of Clark County",\n             "06071": "Chino, Chino Hills", "48157": "Katy side, Cinco Ranch, Fulshear"}'),
('"Spring Valley", -115.312, 36.079, 7.01)],\n','''"Spring Valley", -115.312, 36.079, 7.01)],
    "06071": [("Rest of San Bernardino County", "Rancho Cucamonga, Upland and Fontana", -117.557, 34.177, 13.76),
              ("Rest of San Bernardino County", "Ontario", -117.613, 34.017, 4.6),
              ("Rest of San Bernardino County", "San Bernardino, Loma Linda and Redlands", -117.242, 34.144, 14.98),
              ("Rest of San Bernardino County", "Victorville and Hesperia", -117.37, 34.457, 11.18)],
    "48157": [("Rest of Fort Bend County", "Sugar Land, Missouri City and Richmond", -95.637, 29.527, 14.98)],
'''),
('**mix((s - base) / left, (fz[a] - fbase) / left),','**mix((s - base) / left, max(0, fz[a] - fbase) / left),')])
