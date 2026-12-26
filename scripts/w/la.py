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
N={int(x['attributes']['PUMA']):x['attributes']['NAME'].replace('Los Angeles County','').replace(' PUMA','') for x in json.load(open('lap.json'))['features']}
rows=[]
for p,n in N.items():
    x=pu(p); sp=x[x.LANP.isin([1970,2000,2050])].PWGTP.sum(); b=x[x.POBP.isin([207,209,240])]; w=max(b.PWGTP.sum(),1); nm=x.LANP.isin([2000,2050]).sum()
    if sp>=1500: rows.append((sp,p,n[:88],'%.2f±%.2f n=%d'%cant(x) if nm>10 else 'few','PRC %.2f HK %.2f TW %.2f'%tuple(b[b.POBP==q].PWGTP.sum()/w for q in(207,209,240))))
for r in sorted(rows,reverse=True): print(*r)
print('pumas',len(N),'shown',len(rows),'speakers shown',sum(r[0] for r in rows),'all',sum(pu(p)[lambda x:x.LANP.isin([1970,2000,2050])].PWGTP.sum() for p in N))
print({c:sum(Y[c].get(s,0) for s in S) for c in Y if sum(Y[c].get(s,0) for s in S)>=25})
