import json,re,sys,os,numpy as np,pandas as pd,contextlib,io
src=open('zip.py').read(); src=src[:src.index("O={}")] ; 
g={}
exec(src,g); sh=g['sh']
rest=open('zip.py').read(); blk=rest[rest.index("O={}"):rest.index("t2p=")]
exec(blk,g); sh=g['sh']
d=pd.read_csv('../rest/d/ny.gz',compression=None if open('../rest/d/ny.gz','rb').read(2)!=b'\x1f\x8b' else 'gzip',low_memory=False)
print(len(d),[c for c in d.columns if not c.startswith('PWGTP')][:40] if len(d.columns)<130 else len(d.columns))
w='PWGTP'
for c in('PUMA','CIT','YOEP','NOP','POBP','LANP','AGEP','RAC2P19','RAC2P24','HISP','SCHL','PWGTP','RAC1P'): d[c]=pd.to_numeric(d[c],errors='coerce')
tw=(d.RAC2P19==44)|(d.RAC2P24==4005); ch=(d.RAC2P19==43)|(d.RAC2P24==4000); d=d[(ch|tw)&(d.HISP==1)].copy(); d['tw']=tw
d['k']=d.PUMA.astype(int).map(lambda p:'36%05d'%p); pn={int(k):v for k,v in json.load(open('../rest/pn.json')).items()}
d['a']=d.k.map(lambda k:sh[k][0] if k in sh else None); d['nm']=d.k.map(lambda k:pn.get(int(k),k))
def wm(x):
    x=x.sort_values('YOEP'); W=x[w].sum(); ne=W**2/(x[w]**2).sum()/1.8; cu=x[w].cumsum().to_numpy()/W; Y=x.YOEP.to_numpy(); q=lambda z:int(Y[min(len(Y)-1,np.searchsorted(cu,z))]); h=min(.49,.8225/np.sqrt(ne)); return q(.5),q(.5-h),q(.5+h)
sv=lambda x,m:100*x[w][m].sum()/x[w].sum() if len(x) else np.nan
def S(x):
    c=x[~x.tw]; f=c[c.CIT>=4]; k=c[c.NOP.between(1,8)&(c.CIT<=3)]; a=c[c.AGEP>=18]; m=f[f.POBP.isin([207,209])]; l=x[x.LANP.isin([2000,2050])]; nn=len(k); W=k[w].sum(); ne=W**2/(k[w]**2).sum()/2 if nn else 1; q=sv(k,k.NOP.isin([4,6,8])); al=x[x.CIT>=4]
    y=wm(f) if len(f)>5 else (0,0,0)
    return dict(n=len(f),pop=x[w].sum()/1e3,med=y[0],lo=y[1],hi=y[2],p10=sv(f,f.YOEP>=2010),p80=sv(f,f.YOEP<1990),medM=wm(m)[0] if len(m)>5 else 0,kn=nn,imm=q,im=164.5*np.sqrt(max(q/100*(1-q/100),.25/ne)/ne) if nn else 0,usad=sv(a,a.CIT<=3),cant=sv(l,l.LANP==2050),twb=sv(al,al.POBP==240),hk=sv(al,al.POBP==209),vn=sv(al,al.POBP==247))
F=lambda r:f"med {r['med']} ({r['lo']}-{r['hi']}) mainl/HK {r['medM']} pre90 {r['p80']:.0f} 10+ {r['p10']:.0f} | imm {r['imm']:.0f}±{r['im']:.0f} k{r['kn']} | USadult {r['usad']:.0f} | cant {r['cant']:.0f} TW {r['twb']:.0f} HK {r['hk']:.0f} VN {r['vn']:.0f} | pop {r['pop']:.0f}k n{r['n']}"
NYC=d.nm.str.startswith('NYC'); print('sh keys',{k:(v[0],[round(float(q)*100) for q in v[1]]) for k,v in sh.items() if k[:2]=='36'})
d['bo']=d.nm.str.extract(r'NYC-(\w+)')[0]; print('NYC',F(S(d[NYC])))
for b,x in d[NYC].groupby('bo'): print(b,F(S(x)))
print('outside NYC',F(S(d[~NYC])))
dall=d; d=d[NYC].copy()
R=[]
for a,x in d.groupby('a'):
    s=[v for k,v in sh.items() if v[0]==a][0][1]; r=S(x); r['a']=a; r.update(zip(['gd','fj','shg','no','inl'],100*s)); R.append(r)
R=pd.DataFrame(R).sort_values('med')
for _,r in R.iterrows(): print(r.a[:44],F(r),'||',' '.join(f'{r[c]:.0f}' for c in('gd','fj','shg','no','inl')))
print('unmapped share',round(100*d[w][d.a.isna()].sum()/d[w].sum()))
P=[]
print('\nPUMAs')
for k,x in d.groupby('k'):
    r=S(x)
    if r['n']>=120: r['nm']=x.nm.iloc[0]; r['a']=x.a.iloc[0]; P.append(r)
P=pd.DataFrame(P).sort_values('med'); O=[(k,S(x),x.nm.iloc[0]) for k,x in dall[~NYC].groupby('k')]; [print('  out',n[:70],F(r)) for k,r,n in O if r['n']>=120]
for _,r in P.iterrows(): print(r.nm[:80],F(r))
def cor(T,x,y,ws):
    X,Y,W=T[x].to_numpy(float),T[y].to_numpy(float),T[ws].to_numpy(float); f=lambda i:np.cov(X[i],Y[i],aweights=W[i])[0,1]/np.sqrt(np.cov(X[i],aweights=W[i])*np.cov(Y[i],aweights=W[i])); g=np.random.default_rng(1); b=[f(g.integers(0,len(X),len(X))) for _ in range(1500)]; return f'{f(np.arange(len(X))):+.2f} ({np.nanpercentile(b,5):+.2f},{np.nanpercentile(b,95):+.2f})'
print('\nCORR areas',len(R))
A=R[R.kn>=40]; print(len(A))
for x in('gd','fj','shg','no','inl','twb'): print(x,'med',cor(R,x,'med','n'),'medM',cor(R,x,'medM','n'),'10+',cor(R,x,'p10','n'),'imm',cor(A,x,'imm','kn'),'USad',cor(R,x,'usad','n'))
B=P[P.kn>=40]
print('CORR PUMA',len(P),len(B)); 
for x in('cant','twb','hk','vn'): print(x,'med',cor(P,x,'med','n'),'medM',cor(P,x,'medM','n'),'10+',cor(P,x,'p10','n'),'imm',cor(B,x,'imm','kn'),'USad',cor(P,x,'usad','n'))
print('med-imm',cor(B,'med','imm','kn'))
# non-Cantonese remainder only
N=R.copy(); t=N[['shg','no','inl']].sum(axis=1)
for c in('shg','no','inl'): N[c+'r']=100*N[c]/t; print('among non-canto',c,'med',cor(N,c+'r','med','n'),'10+',cor(N,c+'r','p10','n'))
print('\nPERSON LEVEL, CA foreign-born')
f=d[d.CIT>=4]
for n,m in {'mainland, Cantonese':(f.POBP==207)&(f.LANP==2050),'mainland, Mandarin':(f.POBP==207)&(f.LANP==2000),'mainland, "Chinese"':(f.POBP==207)&(f.LANP==1970),'mainland, English only':(f.POBP==207)&f.LANP.isna()&(f.AGEP>=5),'Hong Kong':f.POBP==209,'Taiwan':f.POBP==240,'Vietnam':f.POBP==247,'mainland, other lang':(f.POBP==207)&~f.LANP.isin([1970,2000,2050])&f.LANP.notna(),'mainland, MinNan':(f.POBP==207)&(f.LANP==2030),'Malaysia':f.POBP==226}.items():
    x=f[m]
    if len(x)<40: continue
    y=wm(x); print(n,y,'pre90 %.0f 10+ %.0f BA25+ %.0f'%(sv(x,x.YOEP<1990),sv(x,x.YOEP>=2010),sv(x[x.AGEP>=25],x[x.AGEP>=25].SCHL>=21)),f'{x[w].sum()/1e3:.0f}k n{len(x)}')
