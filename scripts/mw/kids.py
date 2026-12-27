import pandas as pd,numpy as np,json,csv
from collections import Counter,defaultdict
m=pd.read_pickle('cam.pkl'); T=pd.read_pickle('cat.pkl'); P={int(z)-600000:v[0] for z,v in json.load(open('../ci/pu.json')).items() if 600000<int(z)<700000}
Q=defaultdict(Counter)
for r in csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')):
    if r[0]=='06': Q[int(r[3])][r[1]]+=1
cs={k:'/'.join(sorted(c)) for k,c in Q.items()}; m['c']=m.PUMA.map(cs); w='PWGTP'
R={'IE':'065 071','Bay':'001 013 041 055 075 081 085 095 097','CV':'107 031 019 039 047 099 077 029 067 113 101 115 007 021 103 089 011'}
N=dict(zip('065 071 001 013 041 055 075 081 085 095 097 029 107 031 019 039 047 099 077 067 113'.split(),'Riverside,San Bernardino,Alameda,Contra Costa,Marin,Napa,San Francisco,San Mateo,Santa Clara,Solano,Sonoma,Kern,Tulare,Kings,Fresno,Madera,Merced,Stanislaus,San Joaquin,Sacramento,Yolo'.split(',')))
def med(d): d=d.sort_values('YOEP'); return int(d.YOEP.to_numpy()[np.searchsorted(d[w].cumsum().to_numpy(),d[w].sum()/2)])
def row(n,d,t):
    k=d[d.NOP.between(1,8)]; W=k[w].sum(); ne=W**2/(k[w]**2).sum()/2; f=lambda s:100*k[w][k.NOP.isin(s)].sum()/W; q=f([1,5,7])/100; a=d[d.AGEP>=25]; F=d[d.POBP==303]
    print(f'{n[:80]:80} Mex {d[w].sum()/1e3:.0f}k {100*d[w].sum()/t:.0f}% kids {W/1e3:.0f}k n{len(k)} | allUS {100*q:.0f}±{164.5*np.sqrt(q*(1-q)/ne):.0f} mixed {f([2,3]):.0f} allIMM {f([4,6,8]):.0f} | twoparUS {f([1]):.0f} oneparUS {f([5,7]):.0f} | adMX {100*a[w][a.POBP==303].sum()/a[w].sum():.0f} med {med(F)} BA {100*a[w][a.SCHL>=21].sum()/a[w].sum():.0f}')
row('CA',m,T.sum())
for r,c in R.items():
    S=set(c.split()); g=lambda s:isinstance(s,str) and set(s.split('/'))<=S; pus=[p for p in cs if g(cs[p])]; print(); row(r,m[m.PUMA.isin(pus)],T[T.index.isin(pus)].sum())
    for u in sorted({cs[p] for p in pus}): pp=[p for p in pus if cs[p]==u]; row('  co '+'/'.join(N.get(x,x) for x in u.split('/')),m[m.PUMA.isin(pp)],T[T.index.isin(pp)].sum())
    for p in sorted(pus,key=lambda p:-m[w][m.PUMA==p].sum()): 
        if m[w][m.PUMA==p].sum()>(22000 if r=='Bay' else 38000): row(f'{p} '+str(P.get(p)),m[m.PUMA==p],T[p])
