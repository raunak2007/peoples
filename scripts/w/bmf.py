exec(open('rm.py').read().split("\nif __name__=='__main__'")[0])
D2,_=json.load(open('bmq.json')); town=lambda t:[sum(D2.get(k,{}).get(s,0) for k in t.split()) for s in S]
A={'Quincy':((903,),'243'),'Braintree, Randolph, Weymouth':((904,),'40 244 336 65 133'),'Malden, Medford':((609,),'165 176'),'Lexington, Burlington, Bedford, Wilmington':((607,),'155 48 23 342'),'Newton, Waltham':((613,),'207 308'),'Cambridge':((611,),'49'),'Brookline, Milton, Dedham':((902,),'46 189 73'),'Arlington, Belmont, Watertown':((612,),'10 26 314'),'Needham, Wellesley, Westwood':((901,),'199 335 317'),'Acton, Westford, Concord':((604,),'2 330 67 37'),'Woburn, Winchester, Melrose, Reading':((608,),'347 344 178 246 284 305'),'Framingham, Natick, Sudbury, Wayland':((605,606),'100 198 288 315 333'),'Somerville, Everett':((610,),'274 93'),'Norwood, Sharon, Canton, Stoughton':((905,),'220 266 50 285 307'),'Boston city':((801,802,803,804,805),'35')}
pm=lambda ps:d[d.P.isin([2500000+p for p in ps])]
for k,(ps,t) in A.items(): run(k,pm(ps),town(t),corr=False)
for c,n in(('25021','NORFOLK'),('25017','MIDDLESEX')):
    ks=[v for v in A.values() if pm(v[0]).c.iloc[0]==c]; run(n,co(c),[sum(z) for z in zip(*[town(t) for _,t in ks])],corr=False)
