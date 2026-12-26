src=open('rank.py').read().split('\nG=[]')[0]; exec(src)
POB={v:k for k,v in L['POBP'].items()}; IL=[k for k,v in L['POBP'].items() if v=='Israel'][0]; HE=[k for k,v in L['LANP'].items() if v=='Hebrew'][0]; AR=[k for k,v in L['LANP'].items() if v=='Arabic'][0]; YI=[k for k,v in L['LANP'].items() if 'Yiddish' in v]
b=d.POBP==IL
def s(n,m):
    ix=np.where(m)[0]
    if len(ix)<25: print(n,'n',len(ix)); return
    a=med(ix); k=ix[(d.AGEP.to_numpy()[ix]>=25)&(d.AGEP.to_numpy()[ix]<65)]; print(f'{n:<34}{a[0]:>8.0f} [{a[1]:.0f}-{a[2]:.0f}] n={len(ix)} hh={w[ix].sum():.0f} 25-64 {med(k)[0]:.0f}')
s('Israel-born',b); s(' Hebrew',b&(d.LANP==HE)); s(' English only',b&(d.LANP==0)); s(' Arabic',b&(d.LANP==AR)); s(' Yiddish',b&d.LANP.isin(YI)); s('Israeli ancestry',(d.ANC1P.map(L['ANC1P'])=='Israeli')); s('Hebrew any',d.LANP==HE)
print(d[b].LANP.map(lambda x:L['LANP'].get(x,x)).value_counts().head(8).to_dict())
c=d[b].groupby('c').WGTP.agg(['size','sum']).sort_values('size',ascending=False)
for k in c.index[:26]: s(nm.get(k,k)+' '+k[:2],b&(d.c==k))
