import csv,io,json,zipfile,time
from collections import Counter,defaultdict
K='../kc/'; S=set('ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()); t0=time.time()
def rd(z,n): return csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(K+z).open(n),encoding='latin-1'))
Z={}
for r in rd('r.zip','EXTR_ResBldg.csv'): Z[r['Major']+r['Minor']]=r['ZipCode'].strip()[:5]
cz={r['Major']:r['ZipCode'].strip()[:5] for r in rd('c.zip','EXTR_CondoComplex.csv')}
f=io.TextIOWrapper(zipfile.ZipFile(K+'s.zip').open('EXTR_RPSale.csv'),encoding='latin-1'); rr=csv.reader(f); h=next(rr); I=[h.index(x) for x in('Major','Minor','DocumentDate','BuyerName','SalePrice')]
L={}
for r in rr:
    if len(r)<15: continue
    a,b,dt,n,p=[r[i] for i in I]; k=a+b; y=dt[6:10]+dt[:2]+dt[3:5]
    if n.strip() and (k not in L or y>L[k][0]): L[k]=(y,n)
D=defaultdict(Counter); m=0; Y=Counter()
for k,(y,n) in L.items():
    t=n.upper().replace(',',' ').replace('+',' ').split()
    if not t or t[0] not in S: continue
    if any(w in t for w in('LLC','INC','CORP','CO','LP')): continue
    z=Z.get(k) or cz.get(k[:6])
    if not z: m+=1; continue
    D[z][t[0]]+=1; Y[y[:3]]+=1
json.dump(D,open('kc.json','w')); print('parcels',len(L),'no zip',m,'decades',dict(Y)); print({z:sum(c.values()) for z,c in sorted(D.items(),key=lambda x:-sum(x[1].values()))}); print(round(time.time()-t0),'s')
