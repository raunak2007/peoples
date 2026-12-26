import pandas as pd,glob,csv,json,numpy as np
S={}
for x in csv.DictReader(open('b18.dat'),delimiter='|'):
    if x['GEO_ID'].startswith('795P200US'): S[x['GEO_ID'][9:]]=x
b=dict(l.strip().split('|') for l in open('b01.dat'))
sh={k:100*int(x['B02018_E021'])/max(1,int(b['795P200US'+k])) for k,x in S.items()}
d=pd.concat([pd.read_pickle(f).assign(S=f[-6:-4]) for f in glob.glob('../w/st/*.pkl')])
d['k']=d.STATE.astype(int).astype(str).str.zfill(2)+d.PUMA.astype(int).astype(str).str.zfill(5)
d['ind']=d.k.map(sh); print(len(d),'unmatched',d.ind.isna().sum(),d.S.nunique()); d=d.dropna(subset='ind')
W=[c for c in d if c.startswith('PWGTP')]; w=d[W].to_numpy(float); ind=d.ind.to_numpy()
G={'Everyone China/HK/TW-born':d.POBP.isin([207,209,240]),'Born mainland':d.POBP==207,'Born Hong Kong':d.POBP==209,'Born Taiwan':d.POBP==240}
for n,m in list(G.items())[1:]:
    G[n+' + Mandarin']=m&(d.LANP==2000); G[n+' + Cantonese']=m&(d.LANP==2050); G[n+' + says Chinese']=m&(d.LANP==1970)
G['Cantonese speakers']=d.LANP==2050; G['Mandarin speakers']=d.LANP==2000; G['Min Nan/Taiwanese speakers']=d.LANP==2030; G['Cantonese born elsewhere']=(d.LANP==2050)&~d.POBP.isin([207,209,240])
def st(m,v,x=None):
    a=w[m.to_numpy()]; q=(a*v[m.to_numpy()][:,None]).sum(0)/a.sum(0); return q[0],1.645*np.sqrt(4/80*((q[1:]-q[0])**2).sum())
nyc=d.k.str.startswith('36')&d.k.str[2:].astype(int).between(4100,4599)
for lab,f in(('US',d.k==d.k),('outside NYC+SF',~nyc&~d.k.str.startswith('06075'))):
    print(lab,'avg% | >=5 | >=10 | >=20')
    for n,m in G.items():
        m=m&f; print(f'{n:<32} n={m.sum():>6} N={w[m.to_numpy()][:,0].sum():>9.0f}', *['%.1f±%.1f'%st(m,v) for v in(ind,100.*(ind>=5),100.*(ind>=10),100.*(ind>=20))],sep='  ')
print(sorted(((round(v,1),k) for k,v in sh.items()),reverse=True)[:12])
