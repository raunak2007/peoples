import pandas as pd,numpy as np,csv
from collections import Counter,defaultdict
import json
nm={int(k):v for k,v in json.load(open('pn.json')).items()}
Q=defaultdict(Counter)
for r in csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')):
    if r[0].isdigit(): Q[int(r[0])*100000+int(r[3])][r[0]+r[1]]+=1
cty={k:c.most_common(1)[0][0] for k,c in Q.items()}; w='PWGTP'
m=pd.concat([pd.read_pickle(f'nop/{s}.mx') for s in('tx','il','in')]); T=pd.concat([pd.read_pickle(f'nop/{s}.t') for s in('tx','il','in')]); m['c']=m.k.map(cty); tc=pd.Series({k:cty.get(k) for k in T.index})
def row(n,d,t):
    k=d[d.NOP.between(1,8)]; W=k[w].sum()
    if len(k)<50: return
    ne=W**2/(k[w]**2).sum()/2; f=lambda s:100*k[w][k.NOP.isin(s)].sum()/W; q=f([1,5,7])/100; a=d[d.AGEP>=25]; F=d[d.POBP==303].sort_values('YOEP'); med=int(F.YOEP.to_numpy()[np.searchsorted(F[w].cumsum().to_numpy(),F[w].sum()/2)])
    print(f'{n[:84]} Mex {d[w].sum()/1e3:.0f}k {100*d[w].sum()/t:.0f}% n{len(k)} | allUS {100*q:.0f}±{164.5*np.sqrt(q*(1-q)/ne):.0f} mix {f([2,3]):.0f} imm {f([4,6,8]):.0f} two {f([1]):.0f} | adMX {100*a[w][a.POBP==303].sum()/a[w].sum():.0f} med {med} 10+ {100*F[w][F.YOEP>=2010].sum()/F[w].sum():.0f} BA {100*a[w][a.SCHL>=21].sum()/a[w].sum():.0f}')
g=lambda n,s:row(n,m[m.c.isin(s.split())],T[tc.isin(s.split()).values].sum())
row('TEXAS',m[m.STATE==48],T[(T.index//100000)==48].sum())
M={'San Antonio':'48029 48091 48187 48493 48013','Houston':'48201 48157 48339 48039 48167','Dallas-FW':'48113 48085 48121 48439 48139 48257 48251','Austin':'48453 48491 48209','El Paso':'48141','RGV (Hidalgo,Cameron)':'48215 48061','Laredo':'48479','Corpus':'48355','Lubbock':'48303','Midland-Odessa':'48329 48135','Chicago metro IL':'17031 17043 17089 17097 17111 17197 17093','Cook':'17031','Lake IN':'18089'}
for n,s in M.items(): g(n,s)
for n in('San Antonio','Houston','Dallas-FW','Austin','El Paso','RGV (Hidalgo,Cameron)','Chicago metro IL'):
    print('\n--',n); S=M[n].split(); L=[(m[w][(m.k==k)&m.NOP.between(1,8)].sum(),k) for k in m.k[m.c.isin(S)].unique()]
    for _,k in sorted(L,reverse=True)[:22 if n[0] in 'C' else 20 if n[0] in 'HD' else 14]: row(nm.get(k,str(k)),m[m.k==k],T[k])
