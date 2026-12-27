import pandas as pd,numpy as np,json
p=pd.read_pickle('sc.pkl'); P={int(z)-600000:v[0] for z,v in json.load(open('../ci/pu.json')).items() if 600000<int(z)<700000}
p['M']=p.HISP==2; T=p.groupby('PUMA').PWGTP.sum(); TC=p.groupby('co').PWGTP.sum()
m=p[p.M].copy(); w='PWGTP'; m['r']=np.select([m.POBP==6,m.POBP<60,m.POBP==303],['CA','US','MX'],'AB'); m['F']=m.r=='MX'; m['A']=m.AGEP>=25; m['k']=m.NOP.between(1,8)
Y=['<70','70s','80s','90s','00s','10+']; m['yr']=pd.cut(m.YOEP,[0,1969,1979,1989,1999,2009,2030],labels=Y).astype(str)
def pc(d,c): return 100*d[w][c].sum()/max(d[w].sum(),1)
def med(d):
    d=d.sort_values('YOEP'); return int(d.YOEP.to_numpy()[np.searchsorted(d[w].cumsum().to_numpy(),d[w].sum()/2)])
def row(n,d,t):
    a=d[d.A]; f=d[d.F]; k=d[d.k]; q=pc(a,a.F)/100; ne=a[w].sum()**2/(a[w]**2).sum()/1.8
    print(f'{n[:88]:88} Mex {d[w].sum()/1e3:.0f}k {100*d[w].sum()/t:.0f}% | allMX {pc(d,d.F):.0f} | 25+ MX {100*q:.0f}±{164.5*np.sqrt(q*(1-q)/ne):.0f} CA {pc(a,a.r=="CA"):.0f} US {pc(a,a.r=="US"):.0f} | med {med(f)} '+' '.join(f'{y}:{pc(f,f.yr==y):.0f}' for y in Y)+f' | natz {pc(f,f.CIT==4):.0f} BA {pc(a,a.SCHL>=21):.0f} kidsNat {pc(k,k.NOP.isin([1,5,7])):.0f} mixed {pc(k,k.NOP.isin([2,3])):.0f} n{len(a)}')
row('SoCal',m,TC.sum()); x=m[m.co!='San Diego']; row('SoCal ex SD',x,TC.sum()-TC['San Diego'])
for c in ['LA','Orange','Riverside','San Bernardino','Ventura','Imperial','San Diego']: row(c,m[m.co==c],TC[c])
for lo,hi in((0,17),(25,44),(45,64),(65,99)): q=x[x.AGEP.between(lo,hi)]; print(lo,hi,round(pc(q,q.F)))
f=x[x.F]; print('natz by',{y:round(pc(f[f.yr==y],f.CIT==4)) for y in Y},'BA by',{y:round(pc(f[(f.yr==y)&f.A],f.SCHL>=21)) for y in Y})
for c in ['LA','Orange','Riverside','San Bernardino','Ventura','Imperial']:
    print('\n',c); d=m[m.co==c]; o=d.groupby('PUMA')[w].sum()/T.reindex(d.PUMA.unique()); 
    for u in o.sort_values(ascending=False).index:
        if o[u]>.12 or c!='LA': row(f'{int(u)} '+str(P.get(int(u),'?')).replace('Los Angeles County','LAC').replace('LA City','LAcity'),d[d.PUMA==u],T[u])
