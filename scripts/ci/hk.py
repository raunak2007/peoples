import pandas as pd,numpy as np,glob,json
d=pd.concat([pd.read_pickle(f) for f in glob.glob('../inc/al/*.pkl')],ignore_index=True)
P=json.load(open('pu.json')); nm=json.load(open('../reddy/den.json'))['name']
import csv
from collections import defaultdict,Counter
pc=defaultdict(Counter)
for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig')): pc[int(r['STATEFP']+r['PUMA5CE'])][r['STATEFP']+r['COUNTYFP']]+=1
d['c']=d.k.map({k:c.most_common(1)[0][0] for k,c in pc.items()})
x=d[(d.LANP==2050)].copy(); x['b']=np.select([x.POBP==209,x.POBP==207,x.POBP==247,x.POBP<60],['HK','CN','VN','US'],'oth')
def tab(g,mn):
    o=[]
    for k,q in x.groupby(g):
        t=q[q.b.isin(['HK','CN'])]
        if len(t)<mn: continue
        w=t.WGTP.to_numpy(float);h=(t.b=='HK').to_numpy(); p=w[h].sum()/w.sum(); ne=w.sum()**2/(w**2).sum()/1.3
        T=q.WGTP.sum(); o.append((k,len(t),p*100,164.5*np.sqrt(max(p*(1-p),.02)/ne),int(w[h].sum()),int(w[~h].sum()),round(100*q[q.b=='VN'].WGTP.sum()/T),round(100*q[q.b=='US'].WGTP.sum()/T)))
    return sorted(o,key=lambda r:-r[2])
t=x[x.b.isin(['HK','CN'])]; print('US HK share',100*t[t.b=='HK'].WGTP.sum()/t.WGTP.sum(),x.groupby('b').WGTP.sum().to_dict())
print('COUNTY'); 
for r in tab('c',30): print(nm.get(r[0],r[0]),r[0],r[1:2],'HK %.0f±%.0f'%r[2:4],r[4:])
o=tab('k',25); print('PUMA',len(o))
for r in o[:22]+[('..',)]+o[-22:]: print(P.get(str(r[0]).zfill(7),['?'])[0][:95],r[1:2],'HK %.0f±%.0f'%r[2:4] if len(r)>2 else '',r[4:])
H=None;z=[]
for l in open('b56.dat'):
    p=l.rstrip().split('|')
    if H is None: H=p;I={i:(H.index(f'B05006_E{i:03d}'),H.index(f'B05006_M{i:03d}')) for i in(49,50,51,52)}; continue
    try: z.append((p[0][-5:],)+tuple((float(p[a]),float(p[b])) for a,b in I.values()))
    except: pass
print('ZIP HKborn; cols total PRC HK TW'); 
for r in sorted(z,key=lambda r:-r[3][0])[:14]: print(r)
