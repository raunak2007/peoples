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
import sys; sys.path.insert(0,'~/oss/peoples/scripts'); import foochow_surnames as fs
import re
P=ns['P']; X=S[8:]; M=json.load(open('more.json')); own=json.load(open('../sn/own.json')); th=json.load(open('three.json')); hc=json.load(open('hc.json')); n4=json.load(open('npi4.json')); col=json.load(open('collin.json'))
m10=lambda k,b=None:[(sum(M[f'{k}|{s}'].values()) if b is None else M[f'{k}|{s}'].get(b,0)) for s in X]
FC='Bethel Bridgeport Brookfield Danbury Darien Easton Fairfield Greenwich Monroe New_Canaan New_Fairfield Newtown Norwalk Redding Ridgefield Shelton Sherman Stamford Stratford Trumbull Weston Westport Wilton'.replace('_','~').split()
NH='Ansonia Beacon~Falls Bethany Branford Cheshire Derby East~Haven Guilford Hamden Madison Meriden Middlebury Milford Naugatuck New~Haven North~Branford North~Haven Orange Oxford Prospect Seymour Southbury Wallingford Waterbury West~Haven Wolcott Woodbridge'.split()
cl=lambda L:{t.replace('~',' ').upper() for t in L}
ctn=lambda L:[sum(n for t,n in M[f'ct|{s}'].items() if t.upper().strip() in cl(L)) for s in S]
mh=[own['NYC'].get('1',{}).get(s,0) for s in S[:8]]
def go(name,x,y,f,homes):
    c,m,n=cant(x); keep=[i for i in range(18) if not(homes and S[i]=='SUN')]; y=np.array(y,float)[keep]
    r=np.random.default_rng(0); A=P[:,keep]*np.exp(r.normal(0,.2,(400,6,len(keep)))); g=ns['nn'](A,r.poisson(np.maximum(y,.3),(400,len(y)))+.3); g=g/g.sum(1,keepdims=True); tw=np.median(g[:,2]); g=g[:,[0,3,4,5]]
    if f is not None: h=g[:,1:]/np.maximum(g[:,1:].sum(1,keepdims=True),1e-9); g=np.hstack([np.full((400,1),f/(1-c)),h*(1-f/(1-c))])
    else: g=g/g.sum(1,keepdims=True)
    md=np.median(g,0); 
    if f is None: md/=md.sum()
    else: md[1:]*=(1-md[0])/md[1:].sum()
    q=np.percentile(g,[5,95],0)*(1-c)*100; md=md*(1-c)*100
    print(f"{name:28s} n={n:5d} names={int(y.sum()):6d} | {c*100:3.0f}±{m*100:.0f} "+' '.join(f'{md[i]:3.0f}({q[0,i]:.0f}-{q[1,i]:.0f})' for i in range(4)))
import math
re8=[17,30,34,53,37,23,21,28]; np8=json.load(open('nas.json')); tot=add(np8,re8); print('Nassau counts',tot)
c=cant(co('36059'))[0]
for n,v in(('npi',np8),('re',re8),('both',tot)): print(n,[round(z,2) for z in fs.fit(v)[1]],'share',fs.foochow_share(v,round(c,3)))
G={'Oakland':[111,112,113,123],'Oakland flats (111,123,113)':[111,113,123],'Oakland Hills':[112],'San Leandro/Alameda/Emeryville/Piedmont':[114],'Castro V/Ashland/Hayward':[115,116,122],'Berkeley/Albany':[101],'Fremont/Newark/Union City':[117,118,121],'Pleasanton/Dublin/Livermore':[119,120]}
for k,v in G.items():
    x=pu(*v); b=x[x.POBP.isin([207,209,240])]; w=b.PWGTP.sum(); print(f"{k:42s} Cant {'%.2f±%.2f n=%d'%cant(x)} speakers {x[x.LANP.isin([1970,2000,2050])].PWGTP.sum()} born: PRC {b[b.POBP==207].PWGTP.sum()/w:.2f} HK {b[b.POBP==209].PWGTP.sum()/w:.2f} TW {b[b.POBP==240].PWGTP.sum()/w:.2f} n={len(b)} w={w}")
rest=[p for p in(101,117,118,121,119,120,115,116,122,114)]
print('rest of county','%.2f±%.2f n=%d'%cant(pu(*rest)))
ct=lambda *L:add(*[[Y[c].get(s,0) for s in S] for c in L])
inner=('OAKLAND','ALAMEDA','SAN LEANDRO','EMERYVILLE','PIEDMONT')
go('Oakland',pu(111,112,113,123),ct('OAKLAND'),None,False)
go('Oakland+Alam+SanLeandro',pu(111,112,113,123,114),ct(*inner),None,False)
go('Hayward/CastroV/SanLorenzo',pu(115,116,122),ct('HAYWARD','CASTRO VALLEY','SAN LORENZO'),None,False)
go('Fremont/Newark/UnionC',pu(117,118,121),ct('FREMONT','NEWARK','UNION CITY'),None,False)
go('Tri-Valley',pu(119,120),ct('PLEASANTON','DUBLIN','LIVERMORE'),None,False)
go('Whole county',co('06001'),[K["ALAMEDA"].get(s,0) for s in S],None,False)
r={x['GEO_ID'][-5:]:x for x in csv.DictReader(open('../dl2/al.txt'),delimiter='|')}
def g(n,zs):
    zs=[z for z in zs if z in r]; e=lambda i:sum(int(r[z][f'B05006_E{i:03d}']) for z in zs); m=lambda i:math.sqrt(sum(int(r[z][f'B05006_M{i:03d}'])**2 for z in zs)); T=e(49)
    print(n,T,round(m(49)),[(k,round(100*e(i)/T),round(100/T*math.sqrt(max(m(i)**2-(e(i)/T*m(49))**2,0) or m(i)**2+(e(i)/T*m(49))**2))) for k,i in(('PRC',50),('HK',51),('TW',52))])
g('Oakland zips',[str(z) for z in(94601,94602,94603,94605,94606,94607,94609,94610,94611,94612,94618,94619,94621)]); g('Chinatown 94607',['94607']); g('94606',['94606']); g('Fremont',['94536','94538','94539','94555']); g('TriV',['94566','94568','94588','94550','94551']); g('County',['06001'])
