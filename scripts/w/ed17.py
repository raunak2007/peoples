exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
sub('scripts/cantonese_pums.py',[('              "Rest of King County": None},','''              "Rest of King County": None},'''),
('Shoreline and the rest of Seattle\n','''Shoreline and the rest of Seattle
    "15003": {"Waikiki, Makiki, Manoa": (304,),
              "Rest of Oahu": None},
    "32003": {"Spring Valley": (410, 411),
              "Rest of Clark County": None},
''')])
sub('scripts/foochow_surnames.py',[('   # 27 towns, with Cambridge, Newton, Lexington\n','''   # 27 towns, with Cambridge, Newton, Lexington
    # Honolulu: City and County OWNALL table, owners with a Hawaii mailing address, by tax map zone (2 = Waikiki to Manoa)
    "Waikiki, Makiki, Manoa": (34, 79, 151, 220, 174, 166, 133, 178),
    "Rest of Oahu": (49, 107, 219, 331, 169, 154, 110, 254),
''')])
sub('scripts/make_regional_subgroups.py',[('"53033": "Rest of King County"}','"53033": "Rest of King County",\n             "15003": "Waikiki, Makiki, Manoa", "32003": "Rest of Clark County"}'),
('"Kent, Auburn and Federal Way", -122.268, 47.347, 10.32)],\n','''"Kent, Auburn and Federal Way", -122.268, 47.347, 10.32)],
    "15003": [("Rest of Oahu", "Nuuanu, Kalihi and Kaneohe", -157.868, 21.389, 9.18),
              ("Rest of Oahu", "Pearl City, Mililani and Ewa", -158.072, 21.399, 12.0),
              ("Rest of Oahu", "East Honolulu", -157.722, 21.256, 10.12)],
    "32003": [("Spring Valley", "Spring Valley", -115.312, 36.079, 7.01)],
''')])
