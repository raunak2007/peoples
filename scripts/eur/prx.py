import json,sys
w=sys.argv[1]; O={l:json.load(open(f'x_{w}_{l}.json')) for l in('0.1','0.03','0.3')}; a=O['0.1']; f=lambda v:' '.join(f'{x:2.0f}' for x in v)
print(a['R'],'rec',a['rec'])
for k,v in a['k'].items(): print(f'{k[:36]:<36}{v[2]:>5.0f}|{f(v[0])} ± {f(v[1])} | d {max(abs(x-y) for l in("0.03","0.3") for x,y in zip(v[0],O[l]["k"][k][0])):.0f} | '+', '.join(v[3][:5])+' | LEAN '+', '.join(v[4][:4]))
import numpy as np
A=np.array([v[0] for v in a['k'].values()])
for l in('0.03','0.3'): B=np.array([O[l]['k'][k][0] for k in a['k']]); print(l,'mean shift',abs(A-B).mean(0).round(1))
