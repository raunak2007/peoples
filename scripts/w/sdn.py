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
A={'Carmel Valley/Del Mar':'92130 92014','Penasquitos/Torrey Highlands':'92129','4S/Rancho Bernardo/Santaluz':'92127 92128','Poway/Scripps Ranch':'92064 92131','Mira Mesa/Sorrento':'92126 92121','UTC/La Jolla':'92122 92037 92093 92092','Kearny Mesa/Clairemont/Linda Vista':'92111 92117 92123 92110 92124','North coast+inland (Carlsbad, San Marcos..)':'92008 92009 92010 92011 92024 92007 92067 92091 92075 92078 92069 92081 92083 92084 92025 92026 92027 92029 92054 92056 92057 92058 92028','Central/downtown/College':'92101 92103 92104 92105 92115 92116 92108 92106 92107 92109 92119 92120 92102','South Bay':'91910 91911 91913 91914 91915 91902 91950 92154 92173 92139 92114'}
v=lambda D,z:np.array([sum(D.get(k,{}).get(s,0) for k in z) for s in S],float)
tot=0
for n,z in A.items():
    z=z.split(); c=sum(Z.get(k,(0,0,0))[1] for k in z); m=sum(Z.get(k,(0,0,0))[2]**2 for k in z)**.5
    y=v(DR,z)+v(NP,z); x=fit(y,600); g=x[:,[0,1,3,4,5]]; g/=g.sum(1,keepdims=True); q=100*np.percentile(g,[5,50,95],0)
    ni=100*np.percentile(g[:,3]+g[:,4],[5,50,95]); print(f'{n:<44} cn {c:.0f}±{m:.0f} names {y.sum():.0f} dre {v(DR,z).sum():.0f}',' '.join(f'{o} {q[1,i]:.0f}({q[0,i]:.0f}-{q[2,i]:.0f})' for i,o in enumerate(['Fuj','GD','SH','N','Inl'])),'N+I',ni.round())
print(sorted(((k,int(a[1]),int(a[2])) for k,a in Z.items()),key=lambda t:-t[1])[:16], sum(a[1] for k,a in Z.items() if k[:3] in('920','921')))
import pandas as pd
d=pd.read_pickle('sd.pkl'); print(d.columns.tolist()[:20],len(d))
