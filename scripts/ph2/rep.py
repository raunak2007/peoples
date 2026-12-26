import json,numpy as np
a,b=json.load(open('o55.json')),json.load(open('o75.json')); Q={}
f=lambda o:np.array(o)[:,3:]
for k in a['o']:
    x,y=f(a['o'][k]),f(b['o'][k]); q=np.r_[x,y]; Q[k]=q
    print(f"{k:<26} people {a['n'][k]:>5} names {int(max(v[2] for v in a['o'][k])):>4}",q.mean(0).round().astype(int),[f'{int(u)}-{int(v)}' for u,v in zip(np.percentile(q,10,0),np.percentile(q,90,0))],'55',x.mean(0).round().astype(int),'75',y.mean(0).round().astype(int))
m=Q['Mira Mesa 92126']
for t in ('National City 91950','NatCity+ParHills+Skyline','Chula Vista east','Chula Vista west'):
    d=m-Q[t]; print('MM -',t,d.mean(0).round(1),np.percentile(d,10,0).round(),np.percentile(d,90,0).round())
