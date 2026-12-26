src=open('rank.py').read().split('\nG=[]')[0]; exec(src)
def s(n,m):
    ix=np.where(m)[0]
    if len(ix)<8: print(n,'n',len(ix)); return
    a=med(ix); print(f'{n:<34}{a[0]:>8.0f} [{a[1]:.0f}-{a[2]:.0f}] n={len(ix)} hh={w[ix].sum():.0f} size {np.average(d.NP.to_numpy()[ix],weights=w[ix]):.1f}')
gu=ind&(d.LANP==1450); fl=d.k//100000==12; lp=json.load(open('../ci/pu.json'))
A={'Orlando metro':d.c.isin(['12095','12117','12097','12069']),'Orange':d.c=='12095','Seminole':d.c=='12117','Osceola':d.c=='12097','Lake':d.c=='12069','Tampa metro':d.c.isin(['12057','12103','12101','12053']),'Miami metro':d.c.isin(['12086','12011','12099']),'Jacksonville':d.c.isin(['12031','12109','12019']),'Florida':fl,'US':d.POBP>0}
for n,g in A.items(): s(n+' Gujarati',gu&g); s(n+'  25-64',gu&g&d.AGEP.between(25,64)); s(n+' all Indian',ind&g); s(n+' all',g)
o=A['Orlando metro']
for k in(1350,1730,1765,1420,1750,1440): s('Orl '+L['LANP'][k],ind&(d.LANP==k)&o)
s('Orl Indian English only',ind&(d.LANP==0)&o)
print(d[gu&o].groupby('k').size().rename(index=lambda k:lp[str(k)][0]).sort_values(ascending=False).head(6))
print('PUMAs in metro',d.k[o].nunique(),'FL Pumas w/o county',d[fl&d.c.isna()].k.map(lambda k:lp[str(k)][0]).unique()[:8])
