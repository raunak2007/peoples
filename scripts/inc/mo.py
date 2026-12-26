src=open('rank.py').read().split('\nG=[]')[0]; exec(src)
def s(n,m):
    ix=np.where(m)[0]
    if len(ix)<8: print(n,'n',len(ix)); return
    a=med(ix); ag=d.AGEP.to_numpy()[ix]; k=ix[(ag>=25)&(ag<65)]; b=med(k); print(f'{n:<40}{a[0]:>8.0f} [{a[1]:.0f}-{a[2]:.0f}] n={len(ix)} hh={w[ix].sum():.0f} | 25-64 {b[0]:.0f} [{b[1]:.0f}-{b[2]:.0f}] n={len(k)}')
r1,r2=d.RAC2P19,d.RAC2P24; CN=(r1==43)|(r2==4000); TW=(r1==44)|(r2==4005); ch=CN|TW; mc=d.c=='24031'; lp=json.load(open('../ci/pu.json'))
for n,g in(('Montgomery',mc),('US',d.POBP>0),('Fairfax',d.c=='51059'),('Howard',d.c=='24027')):
    print('##',n); s('all',g) if n!='US' else 0; s('Chinese race',CN&g); ml=ch&(d.POBP==207)&g; s('mainland-born',ml); s(' Mandarin',ml&(d.LANP==2000)); s(' says Chinese',ml&(d.LANP==1970)); s(' Mandarin or Chinese',ml&d.LANP.isin([1970,2000])); s(' Cantonese',ml&(d.LANP==2050)); s('Taiwan-born',ch&(d.POBP==240)&g); s('HK-born',ch&(d.POBP==209)&g); s('US-born Chinese',ch&(d.POBP<60)&g)
print('## PUMAs')
for k in sorted(set(d.k[mc])): s(lp[str(k)][0][:60],ch&(d.POBP==207)&d.LANP.isin([1970,2000])&(d.k==k))
