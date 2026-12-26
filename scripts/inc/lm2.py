src=open('rank.py').read().split('\nG=[]')[0]; exec(src)
def s(n,m):
    ix=np.where(m)[0]
    if len(ix)<8: print(n,'n',len(ix)); return
    a=med(ix); print(f'{n:<34}{a[0]:>8.0f} [{a[1]:.0f}-{a[2]:.0f}] n={len(ix)} hh={w[ix].sum():.0f} size {np.average(d.NP.to_numpy()[ix],weights=w[ix]):.1f}')
gu=ind&(d.LANP==1450); fl=d.k//100000==12; lp=json.load(open('../ci/pu.json'))
g=d.k.isin([1211701,1211702]); s('Guj',gu&g); s('Indian',ind&g); s('India-born',ind&(d.POBP==210)&g); s('Telugu',ind&(d.LANP==1730)&g); s('Hindi',ind&(d.LANP==1350)&g); s('all',g)
