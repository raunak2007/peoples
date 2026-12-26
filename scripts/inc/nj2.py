src=open('rank.py').read().split('\nG=[]')[0]; exec(src)
def s(n,m):
    ix=np.where(m)[0]
    if len(ix)<5: print(n,'n',len(ix)); return
    a=med(ix); r=a[0]; al=d.AGEP.to_numpy()[ix]; print(f'{n:<44}{a[0]:>8.0f} [{a[1]:.0f}-{a[2]:.0f}] n={len(ix)} hh={w[ix].sum():.0f}')
t=ind&(d.LANP==1730); nj=d.k//100000==34
for n,k in(('Edison 903+904',[3400903,3400904]),('SB+Hightstown 902+2303',[3400902,3402303])):
    s(n+' Telugu',t&d.k.isin(k)); s(n+' India-born Telugu',t&d.k.isin(k)&(d.POBP==210)); s(n+' Indian',ind&d.k.isin(k))
    for l in(1450,1350,1765,1420,1440): s('  '+L['LANP'][l],ind&(d.LANP==l)&d.k.isin(k))
