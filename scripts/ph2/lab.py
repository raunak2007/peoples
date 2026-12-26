import json,sys,numpy as np
from collections import Counter,defaultdict
import mix3; from mix3 import *; from ar import A as AR
P={}
for n in 'rn0 rn1 vn pt rt ph ot'.split(): P.update(json.load(open(f'w_{n}.json')))
zc=defaultdict(Counter)
for s,z,_ in P.values(): zc[z][s]+=1
S={f'{m}|{a}':sum((zc[z] for z in v.split()),Counter()) for m,d in AR.items() for a,v in d.items()}
for m in AR: S[m+'|ALL']=sum((S[f'{m}|{a}'] for a in AR[m]),Counter())
th=int(sys.argv[1]); use(okset(th)); r=np.random.default_rng(int(sys.argv[2])); out={a:[] for a in S}; nn={}; X={}
for a in (1,4):
    for rep in range(8):
        A,M=model([D[i] for i in r.permutation(len(D))[:1150]],a,r)
        for ar,c in S.items():
            ks=[k for k in c if k in A]; w=np.array([c[k] for k in ks],float); n=int(w.sum()); nn[ar]=n
            for _ in range(8): out[ar].append(list(solve(feat(dict(zip(ks,r.multinomial(n,w/n))),A)[0],M)))
    # permutation test on group feature means: area vs rest of metro
    A=post(D,a)
    for ar,c in S.items():
        m,nm=ar.split('|')
        if nm=='ALL': continue
        x=np.array([A[k] for k,v in c.items() if k in A for _ in range(v)]); al=np.array([A[k] for k,v in S[m+'|ALL'].items() if k in A for _ in range(v)])
        N,n=len(al),len(x); z=(x.mean(0)-al.mean(0))/(al.std(0)*np.sqrt((1/n)*(N-n)/(N-1))); X[f'{ar}|{a}']=list(z)
json.dump(dict(out=out,n=nn,z=X,p={k:sum(v.values()) for k,v in S.items()}),open(f'L{th}.json','w'))
if th==55:
    A=post(D,1); al={m:S[m+'|ALL'] for m in AR}
    for ar,c in S.items():
        m=ar.split('|')[0]; n=nn[ar]; N=nn[m+'|ALL']
        q=sorted(((c[k]-al[m][k]*n/N)/(al[m][k]*n/N+1)**.5,k,c[k],GN[int(A[k].argmax())]) for k in c if k in A and c[k]>=3)[::-1][:5]
        print(ar,[(k,v,g) for _,k,v,g in q])
