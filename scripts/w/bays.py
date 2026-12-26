exec(open('base.py').read())
A={'06081':[(8101,8102),(8103,),(8104,8105,8106)],'06085':[(8505,8506,8518,8520,8521),(8510,8516,8517,8519),(8507,8508,8511,8512,8515,8522)]}
o={}
for f,z in A.items():
    for p in z: x=pu(*p); print(f,p,x[x.LANP.isin([1970,2000,2050])].PWGTP.sum(),'%.3f±%.3f n=%d'%cant(x))
    o[f]=[cant(pu(*p))[0] for p in z]
json.dump([A,o],open('bays.json','w'))
