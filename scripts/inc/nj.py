src=open('rank.py').read().split('\nG=[]')[0]; exec(src)
def s(n,m):
    ix=np.where(m)[0]
    if len(ix)<5: print(n,'n',len(ix)); return
    a=med(ix); r=a[0]; al=d.AGEP.to_numpy()[ix]; print(f'{n:<44}{a[0]:>8.0f} [{a[1]:.0f}-{a[2]:.0f}] n={len(ix)} hh={w[ix].sum():.0f}')
t=ind&(d.LANP==1730); nj=d.k//100000==34
s('US Telugu',t); s('NJ Telugu',t&nj); s('Middlesex Telugu',t&(d.c=='34023')); s('Mercer Telugu',t&(d.c=='34021')); s('Somerset',t&(d.c=='34035')); s('Hudson',t&(d.c=='34017')); s('Morris',t&(d.c=='34027'))
lp=json.load(open('../ci/pu.json'))
for k in sorted(set(d.k[nj&d.k.between(3400900,3400999)])|set(d.k[d.k.between(3402300,3402399)])|{3401002}):
    print('---',k,lp[str(k)][0]); s(' Telugu',t&(d.k==k)); s(' all Indian',ind&(d.k==k)); s(' everyone',d.k==k)
