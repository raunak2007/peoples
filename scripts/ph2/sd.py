import json,numpy as np,mix2
from collections import Counter
from mix2 import *
P={}
for n in 'rn0 rn1 vn pt rt ph ot'.split(): P.update(json.load(open(f'q_{n}.json')))
AR={'Mira Mesa 92126':'92126','National City 91950':'91950','Paradise Hills 92139':'92139','Encanto/Skyline 92114':'92114','NatCity+ParHills+Skyline':'91950 92139 92114','Chula Vista west':'91910 91911','Chula Vista east':'91913 91914 91915','Otay/Nestor 92154':'92154','Rancho Penasquitos 92129':'92129','Scripps/RB/4S':'92131 92128 92127','Oceanside':'92054 92056 92057 92058','Delano':'93215 93216','Stockton':'95206 95210 95205 95209 95212 95219','Vallejo':'94591 94590 94589','Daly City':'94015 94014','Milpitas/E San Jose':'95035 95132 95131 95133 95148 95121','Carson':'90745 90746','Union City/Hayward':'94587 94545 94544','Salinas/Marina/Seaside':'93933 93955 93906'}
S={a:Counter(s for s,z,_ in P.values() if z in v.split()) for a,v in AR.items()}
out={a:[] for a in S}
r=np.random.default_rng(5); 
for th in (55,75):
    use(okset(th))
    for a in (1,4):
        for rep in range(6):
            b=[D[i] for i in r.integers(0,len(D),len(D))]; 
            A,M=model(b,a,r) if 0 else model([D[i] for i in r.permutation(len(D))[:1150]],a,r)
            for ar,c in S.items():
                ks=[k for k in c if k in A]; w=np.array([c[k] for k in ks],float); n=int(w.sum())
                for _ in range(8): x=r.multinomial(n,w/n); out[ar].append((th,a,n,*solve(feat(dict(zip(ks,x)),A)[0],M)))
print(GN)
for ar,o in out.items():
    o=np.array(o); q=o[:,3:]; print(f'{ar:<26} people {sum(S[ar].values()):>5} n55 {int(o[o[:,0]==55][:,2].max()):>4} n75 {int(o[o[:,0]==75][:,2].max()):>4}',q.mean(0).round().astype(int),'10-90',[f'{int(a)}-{int(b)}' for a,b in zip(np.percentile(q,10,0),np.percentile(q,90,0))],'th55',q[o[:,0]==55].mean(0).round().astype(int),'th75',q[o[:,0]==75].mean(0).round().astype(int))
a=np.array(out['Mira Mesa 92126'])[:,3:]
for t in ('National City 91950','NatCity+ParHills+Skyline','Chula Vista east','Chula Vista west'):
    b=np.array(out[t])[:,3:]; d=a-b; print('MiraMesa -',t,d.mean(0).round(1),np.percentile(d,10,0).round(),np.percentile(d,90,0).round())
use(okset(55)); A=post(D,1); aa,bb=S['Mira Mesa 92126'],S['NatCity+ParHills+Skyline']
for nm in ('Mira Mesa 92126','National City 91950','NatCity+ParHills+Skyline'): print(nm,[(k,c,GN[int(A[k].argmax())],round(A[k].max(),2)) for k,c in S[nm].most_common() if k in A][:16])
