import sys
exec(open('rm.py').read().split("\nif __name__=='__main__'")[0])
d.P=d.P.astype(int); J=lambda f:json.load(open(f))
def nm(D,zs): return [sum(D.get(z,{}).get(s,0) for z in zs.split()) for s in S]
KD,SF,DR=J('kc.json'),J('sfn.json'),J('drez.json')
K={'Seattle: SE + West (Beacon Hill, Rainier Valley)':((12,13),'98108 98118 98144 98106 98116 98126 98136 98146'),
'Seattle: Downtown, Capitol Hill, Queen Anne':((14,15),'98101 98104 98121 98109 98119 98122 98102 98112 98134'),
'Seattle: North (U District, Ballard, Northgate)':((16,17,18),'98103 98105 98107 98115 98117 98125 98133 98199 98177'),
'Bellevue':((4,),'98004 98005 98006 98007 98008 98039'),'Redmond, Kirkland':((3,),'98052 98033 98034'),
'Sammamish, Issaquah, Mercer, Newcastle':((5,),'98074 98075 98029 98027 98040 98059 98056'),
'Shoreline, Bothell, Woodinville':((1,2),'98011 98028 98155 98072 98077 98053 98065 98019 98024 98045'),
'Renton, Tukwila, Burien':((10,11),'98055 98057 98058 98178 98168 98188 98148 98166'),
'Kent, Auburn, Federal Way':((6,7,8,9),'98030 98031 98032 98042 98038 98010 98022 98001 98002 98092 98003 98023 98198 98047')}
F={'Chinatown, North Beach, Nob Hill':((7509,),'94133 94108 94109 94111 94104'),'Richmond':((7508,),'94118 94121 94129'),'Sunset':((7512,),'94122 94116'),
'Bayview, Visitacion Valley, Portola':((7507,),'94124 94134'),'Ingleside, Excelsior, Lake Merced':((7513,),'94112 94132 94127'),
'SoMa, Mission, Mission Bay':((7510,),'94103 94107 94105 94158 94110 94102'),'Castro, Noe, Marina, Western Addition':((7511,7514),'94114 94131 94115 94117 94123')}
if __name__=='__main__':
  if sys.argv[1]=='k':
    for n,(p,z) in K.items(): run(n,d[d.P.isin([5323300+q for q in p])],nm(KD,z),corr=False)
    allz=' '.join(z for _,z in K.values()); c='98108 98118 98144 98106 98116 98126 98136 98146 98101 98104 98121 98109 98119 98122 98102 98112 98134 98103 98105 98107 98115 98117 98125 98133 98199 98177'
    run('Seattle city',d[d.P.between(5323312,5323318)],nm(KD,c),corr=False); run('King County',co('53033'),nm(KD,allz),corr=False)
  else:
    for n,(p,z) in F.items():
        x=d[d.P.isin([600000+q for q in p])]; run(n,x,nm(SF,z),homes=True,corr=False)
    allz=' '.join(z for _,z in F.values()); x=co('06075')
    run('SF business owners',x,nm(SF,allz),homes=True,corr=False); run('SF real estate licences',x,nm(DR,' '.join(z for z in DR if z[:3]=='941')),homes=False,corr=False)
