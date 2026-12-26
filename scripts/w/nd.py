exec(open('base.py').read())
x=d[d.LANP.isin([1970,2000,2050])]; L={r['fips'] for r in csv.DictReader(open('~/oss/peoples/scripts/cantonese_pums_2020_2024.csv'))}
g=x.groupby('c').PWGTP.sum().sort_values(ascending=False); print(len(g)); print('unlisted top:')
for c,n in g[~g.index.isin(L)].head(45).items(): print(c,n,'%.2f±%.2f n=%d'%cant(co(c)),end='; ')
