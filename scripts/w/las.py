exec(open('base.py').read())
Z=[(3744,3735,3734),(3737,3736,3738,3710,3715,3716,3740),(3717,3718,3709)]; u=sum(Z,())
r=co('06037'); xs=[pu(*z) for z in Z]+[r[~r.P.isin([600000+p for p in u])]]
for x in xs+[r]: print(x[x.LANP.isin([1970,2000,2050])].PWGTP.sum(),'%.3f±%.3f n=%d'%cant(x))
json.dump([cant(x)[0] for x in xs],open('las.json','w'))
