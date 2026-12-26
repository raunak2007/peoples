import json,glob,csv,numpy as np,pandas as pd
from collections import Counter,defaultdict
ns={}; src=open('six.py').read(); exec(src[:src.index("D=json.load")],ns); fit=ns['fit']; S=ns['S']
R=[f'PWGTP{i}' for i in range(1,81)]
d=pd.concat([pd.read_pickle(f) for f in glob.glob('st/*.pkl')]); d['P']=d.STATE.astype(int)*100000+d.PUMA.astype(int)
C=defaultdict(Counter)
for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig')): C[int(r['STATEFP']+r['PUMA5CE'])][r['STATEFP']+r['COUNTYFP']]+=1
d['c']=d.P.map({p:c.most_common(1)[0][0] for p,c in C.items()})
def cant(x):
    a=x[x.LANP==2050];b=x[x.LANP.isin([2000,2050])]; e=a.PWGTP.sum()/b.PWGTP.sum(); r=a[R].sum().values/b[R].sum().values; return e,1.645*np.sqrt(4/80*((r-e)**2).sum()),len(b)
co=lambda *f:d[d.c.isin(f)]; pu=lambda *p:d[d.P.isin([600000+q for q in p])]
D=json.load(open('dre.json')); K,Y=D['county'],D['city']; n1=json.load(open('npi.json')); a=json.load(open('npi2.json')); b=json.load(open('npi3.json')); tx=json.load(open('../sn/tx.json')); ck=json.load(open('cook.json'))
v=lambda t,k:[t[k].get(s,0) for s in S]; add=lambda *x:[sum(i) for i in zip(*x)]
bos=[62,416,213,531,504,305,250,421,141,114,49,33,17,17,125,126,52,46]
sgv=add(*[v(Y,c) for c in('ARCADIA','MONTEREY PARK','SAN GABRIEL','ALHAMBRA','ROWLAND HEIGHTS','TEMPLE CITY','SAN MARINO')])
# name: speakers rows, names, homeowner Fujian share of non-Cantonese (or None)
T={'Queens':(co('36081'),n1['check Queens'],.632),'Philadelphia':(co('42101'),n1['check Philadelphia'],.774),
'Boston (Suffolk)':(co('25025'),bos,.029),'Chicago (Cook)':(co('17031'),ck['last'],.113),
'Los Angeles Co':(co('06037'),v(K,'LOS ANGELES'),None),'San Gabriel Valley':(pu(3709,3717,3714,3736,3737),sgv,None),'Orange Co':(co('06059'),v(K,'ORANGE'),None),'Irvine':(pu(5921,5922,5923,5924),v(Y,'IRVINE'),None),
'San Diego Co':(co('06073'),add(a['San Diego'][:8]+b['San Diego'],v(K,'SAN DIEGO')),None),'Santa Clara Co':(co('06085'),v(K,'SANTA CLARA'),None),'Cupertino':(pu(8507),v(Y,'CUPERTINO'),None),
'Alameda Co':(co('06001'),v(K,'ALAMEDA'),None),'San Francisco':(co('06075'),v(K,'SAN FRANCISCO'),None),'San Mateo Co':(co('06081'),v(K,'SAN MATEO'),None),
'Seattle (King)':(co('53033'),n1['Seattle+Eastside'],None),'Houston (Harris+FtBend)':(co('48201','48157'),[tx[s].get('HARRIS',0)+tx[s].get('FORT BEND',0) for s in S],None),
'Montgomery MD':(co('24031'),n1['MD Montgomery'],None),'Howard/Baltimore':(co('24027','24005','24510'),n1['MD Howard/Baltimore'],None),
'Edison (Middlesex+Somerset)':(co('34023','34035'),n1['NJ Middlesex/Somerset'],None),'Atlanta (Fulton/DeKalb/Gwinnett)':(co('13121','13089','13135'),n1['Atlanta area'],None),'Pittsburgh (Allegheny)':(co('42003'),a['Pittsburgh'][:8]+b['Pittsburgh'],None)}
for k,(x,y,f) in T.items():
    c,m,n=cant(x); g=fit(np.array(y,float))[:,[0,3,4,5]]; g=np.median(g/g.sum(1,keepdims=True),0); g/=g.sum()
    if f is not None: g[1:]*=(1-f)/g[1:].sum(); g[0]=f
    o=np.array([c,*(g*(1-c))])*100; print(f"{k:34s} C moe {m*100:.0f} n={n:5d} names={sum(y):5d} | "+' '.join(f'{q:3.0f}' for q in o))
print('--- fujian only')
for k,x,f in(('Lehigh',co('42077'),.45),('Orange FL',co('12095'),.24),('SE Houston uses Harris',co('48201'),.04)):
    c,m,n=cant(x); print(k,'Cant %.0f±%.0f n=%d Fuj %.0f'%(c*100,m*100,n,f*(1-c)*100))
