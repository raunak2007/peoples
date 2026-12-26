import json,numpy as np
O={}
for l in('0.03','0.1','0.3'):
    d={}
    for p in range(3): R,o=json.load(open(f'o_pk_{l}_{p}.json')); d.update(o)
    O[l]=d
G=[['Karachi/Sindh'],['AJK','Gujrat-Sialkot-Gujranwala'],['Potohar'],['Lahore','Faisalabad-Sargodha'],['South Punjab'],['KP/Hazara']]
f=lambda v:[sum(v[R.index(r)] for r in g) for g in G]
A={l:np.array([f(O[l][k][5]) for k in O['0.1']]) for l in O}
print('combo shift',[(l,abs(A[l]-A['0.1']).mean(0).round(1),(A[l]-A['0.1']).mean(0).round(1)) for l in('0.03','0.3')])
print([g[0] for g in G])
for i,(k,v) in enumerate(O['0.1'].items()): pass
for k,v in sorted(O['0.1'].items(),key=lambda x:-x[1][2]):
    i=list(O['0.1']).index(k)
    lo=np.min([A[l][i] for l in A],0); hi=np.max([A[l][i] for l in A],0); print(f'{v[0][:20]:<20} {v[1][:9]:<9} {v[2]:.0f}',' '.join(f'{A["0.1"][i][j]:.0f}({lo[j]:.0f}-{hi[j]:.0f})' for j in range(6)))
W=np.array([v[2] for v in O['0.1'].values()]); print('US mean',(A['0.1']*W[:,None]).sum(0)/W.sum())
