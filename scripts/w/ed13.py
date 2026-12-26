import json
exec(open('./w/ed2.py').read().split("sub('scripts/cant")[0])
Z=json.load(open('./w/maz.json'))
cm={'Quincy':'','Braintree, Randolph, Norwood':'   # with Weymouth, Canton, Sharon, Stoughton','Rest of Norfolk County':'   # Brookline, Milton, Dedham, Needham, Westwood','Malden, Medford':'','Rest of Middlesex County':'   # 27 towns, with Cambridge, Newton, Lexington'}
sub('scripts/cantonese_pums.py',[('              "Rest of Manhattan": None},\n','''              "Rest of Manhattan": None},
    "25021": {"Quincy": (903,),
              "Braintree, Randolph, Norwood": (904, 905),   # with Weymouth, Canton, Sharon, Stoughton
              "Rest of Norfolk County": None},
    "25017": {"Malden, Medford": (609,),
              "Rest of Middlesex County": None},
''')])
sub('scripts/foochow_surnames.py',[('   # without community district 3\n','   # without community district 3\n    # Massachusetts: MassGIS L3_ASSESS, owner names by town\n'+''.join(f'    "{k}": {tuple(v["names"])},{cm[k]}\n' for k,v in Z.items())),
('AREAS = {   # parts of New York City (community districts), same DOF roll, blocks placed with PLUTO (64uk-42ks)','AREAS = {   # New York City by community district: same DOF roll, blocks placed with PLUTO (64uk-42ks)')])
sub('scripts/make_regional_subgroups.py',[('"36061": "Rest of Manhattan"}','"36061": "Rest of Manhattan",\n             "25021": "Rest of Norfolk County", "25017": "Rest of Middlesex County"}'),
('"East Village", -73.984, 40.728, 0.75)],\n','''"East Village", -73.984, 40.728, 0.75)],
    "25021": [("Quincy", "Quincy", -70.996, 42.274, 4.67),
              ("Braintree, Randolph, Norwood", "Braintree, Randolph and Weymouth", -70.994, 42.177, 5.95),
              ("Braintree, Randolph, Norwood", "Norwood, Canton and Sharon", -71.163, 42.133, 7.62)],
    "25017": [("Malden, Medford", "Malden and Medford", -71.081, 42.424, 2.9)],
'''),("# Manhattan's circles hold 93%.","# Manhattan's circles hold 93%, Quincy's 98%, and the other two Massachusetts areas' 84% and 82%.")])
