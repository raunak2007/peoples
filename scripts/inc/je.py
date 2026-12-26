src=open('rank.py').read().split('\nG=[]')[0]; exec(src)
MA=1440; T={v:k for k,v in L['LANP'].items()}
def s(n,m):
    ix=np.where(m)[0]
    if len(ix)<5: print(n,'n',len(ix)); return
    a=med(ix); print(f'{n:<40}{a[0]:>8.0f} [{a[1]:.0f}-{a[2]:.0f}] n={len(ix)} hh={w[ix].sum():.0f}')
ib=ind; k=d.k; p=k==3603203
s('US Marathi',ib&(d.LANP==MA)); s('NY state Marathi',ib&(d.LANP==MA)&(k//100000==36)); s('Nassau Marathi',ib&(d.LANP==MA)&(d.c=='36059')); s('Long Island Marathi',ib&(d.LANP==MA)&d.c.isin(['36059','36103']))
s('NYC metro NY side Marathi',ib&(d.LANP==MA)&d.c.isin(['36059','36103','36081','36047','36061','36005','36085','36119']))
s('Oyster Bay central Marathi',ib&(d.LANP==MA)&p)
s('OB central all Indian',ib&p); s('OB central India-born',ib&p&(d.POBP==210)); s('OB central all hh',p); s('Nassau Indian',ib&(d.c=='36059'));s('Nassau all',d.c=='36059')
print(d[ib&p].LANP.map(lambda x:L['LANP'].get(x,x)).value_counts().head(9).to_dict())
for l in('Gujarati','Hindi','Punjabi','Malayalam'): s('Nassau '+l,ib&(d.LANP==T[l])&(d.c=='36059')); s('OB '+l,ib&(d.LANP==T[l])&p)
