import sys,csv,json,re; sys.argv=['x','none']; exec(open('fives.py').read().split("\nif k in(")[0])
from collections import defaultdict
Z=defaultdict(lambda:defaultdict(float))
for r in csv.DictReader(open('../ca/ca_FSA.csv')): Z[r['GEO_DESC'][-3:] if len(r['GEO_DESC'])>3 else r['GEO_DESC']][r['CHARACTERISTIC']]+=float(r['OBS_VALUE'] or 0)
F=json.load(open('../ca/ecn.json'))['F']; print(len(Z),list(Z)[:4],sum(z['670'] for z in Z.values()))
def go2(n,pat,cx=None):
    global cant
    k=[z for z in Z if re.match(pat,z)]; t=lambda q:sum(Z[z][q] for z in k); L={q:t(q) for q in('676','672','673','674','675','671')}; T=sum(L.values()); c=L['676']/T
    y=[sum(F.get(z,{}).get(s,0) for z in k) for s in S]; f=fs.fit(y[:8])[1]; o=cant; cant=lambda x:(c,0,int(t('670')))
    b=[t(q) for q in('1578','1579','1581')]; go(n,None,y,f[1]*(1-c),False); cant=o
    print('      MinDong/Nan %.1f Wu %.1f Hakka %.1f'%tuple(100*v/T for v in(L['673']+L['674'],L['675'],L['671'])),'born CN/HK/TW',[round(100*x/sum(b)) for x in b],'Fuj8 %.2f(%.2f-%.2f)'%(f[1],f[0],f[2]),y[:8])
A=[('CANADA','.'),('GTA','M|L[1346]'),('Toronto city','M'),('  Scarborough','M1'),('  North York','M[23]'),('  Downtown, east, west','M[4-9]'),('Markham','L3[PRST]|L6[BCEG]'),('Richmond Hill','L4[BCES]'),('Vaughan','L4[HJKL]|L6A'),('Mississauga','L4[T-Z]|L5'),('Oakville, Burlington','L6[HJKLM]|L7[LMNPRST]'),('Waterloo region','N2|N1[PRST]|N3[CEH]'),
('GVA (metro Vancouver)','V[34567]|V1M|V2[YZW]'),('Vancouver city','V5[K-Z]|V6[A-T]|V6Z'),('  East Side','V5[K-Z]|V6A'),('  West Side','V6[B-T]|V6Z'),('Richmond BC','V6[V-Y]|V7[A-E]'),('Burnaby','V5[A-JM]Q|V5[A-J]|V3N'),('Coquitlam, PoCo','V3[BCEJK]'),('Surrey','V3[RSTVWXZ]|V4[ANP]'),('North Shore','V7[GHJ-NPRSTVW]'),
('Calgary','T[123]'),('Edmonton','T[56]'),('Montreal metro','H|J4|J7V'),('Brossard, South Shore','J4'),('Ottawa','K1|K2')]
for n,p in A: go2(n,p)
