import json,numpy as np
a,b=json.load(open('L55.json')),json.load(open('L75.json')); print('N C S Vis')
for k in a['out']:
    x,y=np.array(a['out'][k]),np.array(b['out'][k]); q=np.r_[x,y]
    z=np.mean([d['z'][f'{k}|{i}'] for d in(a,b) for i in(1,4)],0).round(1) if not k.endswith('ALL') else ''
    print(f"{k:<38}{a['p'][k]:>6}{a['n'][k]:>5}",q.mean(0).round().astype(int),[f'{int(u)}-{int(v)}' for u,v in zip(np.percentile(q,10,0),np.percentile(q,90,0))],'z',z,'55/75',x.mean(0).round().astype(int),y.mean(0).round().astype(int))
