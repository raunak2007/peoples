import json,numpy as np,mix3
from collections import Counter
from mix3 import *
P={}
for n in 'rn0 rn1 vn pt rt ph ot'.split(): P.update(json.load(open(f'q_{n}.json')))
AR={'Mira Mesa 92126':'92126','National City 91950':'91950','Paradise Hills 92139':'92139','Encanto/Skyline 92114':'92114','NatCity+ParHills+Skyline':'91950 92139 92114','Chula Vista west':'91910 91911','Chula Vista east':'91913 91914 91915','Otay/Nestor 92154':'92154','Rancho Penasquitos 92129':'92129','Scripps/RB/4S':'92131 92128 92127','Oceanside':'92054 92056 92057 92058','Delano':'93215 93216','Stockton':'95206 95210 95205 95209 95212 95219','Vallejo':'94591 94590 94589','Daly City':'94015 94014','Milpitas/E San Jose':'95035 95132 95131 95133 95148 95121','Carson':'90745 90746','Union City/Hayward':'94587 94545 94544','Salinas/Marina/Seaside':'93933 93955 93906'}
S={a:Counter(s for s,z,_ in P.values() if z in v.split()) for a,v in AR.items()}
out={a:[] for a in S}
r=np.random.default_rng(5); 
import sys
for th in (int(sys.argv[1]),):
    use(okset(th))
    for a in (1,4):
        for rep in range(8):
            b=[D[i] for i in r.integers(0,len(D),len(D))]; 
            A,M=model(b,a,r) if 0 else model([D[i] for i in r.permutation(len(D))[:1150]],a,r)
            for ar,c in S.items():
                ks=[k for k in c if k in A]; w=np.array([c[k] for k in ks],float); n=int(w.sum())
                for _ in range(8): x=r.multinomial(n,w/n); out[ar].append((th,a,n,*solve(feat(dict(zip(ks,x)),A)[0],M)))
json.dump({'o':out,'n':{k:sum(v.values()) for k,v in S.items()}},open(f'o{sys.argv[1]}.json','w'))
if th==55:
    A=post(D,1)
    for nm in ('Mira Mesa 92126','Milpitas/E San Jose','NatCity+ParHills+Skyline'): print(nm,[(k,c,GN[int(A[k].argmax())]) for k,c in S[nm].most_common() if k in A][:40])
