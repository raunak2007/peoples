import json,numpy as np
src=open('six.py').read(); exec(src[:src.index("D=json.load")])
DR=json.load(open('drez.json')); NP=json.load(open('npi7.json')); 
try: N8=json.load(open('npi8.json'))
except Exception: N8={}
Z={}
for l in open('../ci/sdz.dat'):
    p=l.rstrip().split('|')
    if p[0][:3]=='GEO': H=p; print(H[4],H[42],H[43]); continue
    Z[p[0][-5:]]=(float(p[4-0]),) + (float(p[H.index('B02018_E002')]),float(p[H.index('B02018_M002')]))
v=lambda D,z:np.array([sum(D.get(k,{}).get(s,0) for k in z) for s in S],float)
import csv
HK={r['GEO_ID'][-5:]:r for r in csv.DictReader(open('../dl2/b05006.txt'),delimiter='|')}
for k in sorted(Z,key=lambda k:-Z[k][1])[:12]:
    y=v(DR,[k]); x=fit(y,500)[:,[0,3,4,5]]; x/=x.sum(1,keepdims=True); q=(100*np.percentile(x,[5,50,95],0)).round(); r=HK.get(k,{})
    print(k,Z[k][1:],'n',int(y.sum()),'Fuj SH N Inl',q[1],q[0],q[2],'PRC/HK/TW',[(r.get(f'B05006_E0{i}'),r.get(f'B05006_M0{i}')) for i in(50,51,52)])
