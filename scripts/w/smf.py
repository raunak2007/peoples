exec(open('sm.py').read().split("if __name__")[0])
Zp=json.load(open('drez.json'))
z=lambda s:add(*[[Zp.get(k,{}).get(q,0) for q in S] for k in s.split()])
A={'SM north: Daly City, S San Francisco, San Bruno, Pacifica':((8101,8102),'94014 94015 94017 94044 94080 94066 94005 94083'),
'SM middle: Millbrae, Burlingame, N San Mateo':((8103,),'94030 94010 94011 94401'),
'SM south: S San Mateo, Foster City to Menlo Park':((8104,8105,8106),'94402 94403 94404 94019 94002 94070 94061 94062 94063 94064 94065 94025 94026 94027 94028 94303'),
'SM all':((8101,8102,8103,8104,8105,8106),None),
'SC Cupertino, Saratoga, W San Jose, Los Gatos':((8507,8508),'95014 95015 95070 95071 95030 95032 95033 95129 95130 95117 95128 95008 95009 95031'),
'SC Palo Alto, Mountain View, Los Altos':((8515,8522),'94301 94302 94304 94305 94306 94022 94023 94024 94040 94041 94043 94042 94039'),
'SC Sunnyvale, Santa Clara':((8516,8517),'94085 94086 94087 94088 94089 95050 95051 95054 95052 95055'),
'SC Almaden, Cambrian, S San Jose':((8511,8512),'95120 95124 95118 95123 95136'),
'SC central and N San Jose':((8510,8519),'95110 95112 95113 95125 95126 95134 95131 95002'),
'SC Milpitas, Berryessa, E San Jose, Evergreen':((8518,8521,8505,8520),'95035 95036 95132 95133 95127 95116 95122 95148 95121 95135 95138 95111'),
'SC Morgan Hill, Gilroy, far S San Jose':((8506,),'95037 95038 95020 95021 95046 95119 95139 95193 95141'),
'SC all':(tuple(p for p in N if p>8500),None)}
al=[]
for k,(ps,zz) in A.items():
    print('##',end=' '); line(k,ps)
    if zz: y=z(zz); al.append(y); go('   ',pu(*ps),y,None,False)
    else: go('   ',pu(*ps),add(*al),None,False); al=[]
