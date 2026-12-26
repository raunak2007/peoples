import json,numpy as np
S=json.load(open('S.json')); S=[dict(zip('I a T Bd E H M N NA C'.split(),s)) for s in S]
z=[s for s in S if s['E']>0]; print('areas',len(S),'with Indian count',len(z),'sum E',sum(s['E'] for s in S))
z0=[s for s in S if s['E']==0 and s['H']>=15]; print('blocked/zero but Hindus',[(s['a'],s['T'],s['H']) for s in z0][:30])
A=np.array([[s['E'],s['T']-s['E']] for s in z],float); w=1/np.sqrt(np.maximum(A.sum(1),30))
for k in 'HMNC': 
    y=np.array([s[k] for s in z],float); b=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0]
    g=np.random.default_rng(0); B=[np.linalg.lstsq((A*w[:,None])[i],(y*w)[i],rcond=None)[0] for i in (g.integers(0,len(z),len(z)) for _ in range(500))]
    print(k,'share of Indian-ethnic, of others',b.round(3),'sd',np.std(B,0).round(3))
print('area, Bengali speakers, Indian-ethnic, Hindu, Hindu est low-high (non-Indian Hindu 0.5%-3%), Muslim')
for s in sorted(z,key=lambda s:-s['E'])[:40]:
    N=s['T']-s['E']; f=lambda r:100*(s['H']-r*N)/s['E']; print(s['a'],s['T'],s['E'],s['H'],f"mid {f(.016):.0f} ({f(.03):.0f}-{f(.005):.0f})",s['M'],'NA',s['NA'])
