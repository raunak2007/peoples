import json,numpy as np
from scipy.optimize import nnls
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI']
# % of population by surname (pinyin spellings). Fuzhou: Chen/Lin/Huang from 2020 census reports, others set by rank order (assumed);
# mainland/Guangdong/Taiwan: approximate assumed profiles, perturbed below.
F=np.array([5.5,3.8,13.5,15,4.0,3.0,4.7,3.4]); M=np.array([.8,7.2,.7,4.0,7.6,5.6,1.6,7.8])
G=np.array([1.6,5,4,9.5,1.6,4,7.5,7.0]);      T=np.array([.1,.3,8.3,11.1,4.1,3.2,6.0,.6])
def fit(y,rng=None,sd=.2):
    A=np.array([F,M,G,T]).T/100
    if rng is not None: A=A*np.exp(rng.normal(0,sd,A.shape))
    w=1/np.sqrt(np.maximum(y,5)+(0.08*y)**2)
    x,_=nnls(A*w[:,None],y*w); return x,A@x
own=json.load(open('own.json'))
P={'US 2020 census':[43117,122053,116776,233798,169987,127257,98330,165790],'Philadelphia':[1485,1078,2346,3519,996,1249,1104,1697]}
for k,n in zip('12345',['Manhattan','Bronx','Brooklyn','Queens','Staten Is']): P[n]=[own['NYC'][k].get(s,0) for s in S]
for st in('CT','NC'): P[st]=[sum(v.get(s,0) for v in own[st].values()) for s in S]
P['Wake NC']=[own['NC'].get('Wake',{}).get(s,0) for s in S]
rng=np.random.default_rng(0)
for n,y in P.items():
    y=np.array(y,float); x,p=fit(y); fs=[];ab=[]
    for _ in range(1500):
        z,_=fit(y,rng); fs.append(z[0]/z.sum()); ab.append(z[0])
    q=lambda a:np.percentile(a,[5,50,95])
    print(f"{n:15s} Fuj share of pinyin/TW-spelled {x[0]/x.sum():.2f}  90% {np.round(q(fs),2)}  N_fuj {x[0]:,.0f} {np.round(q(ab),-2)}  mix F/M/G/T {np.round(x/x.sum(),2)} resid {np.round(p/y,2)}")
y=np.array(P['US 2020 census'],float)
print('1.1M Fujianese would need: ',{s:int(1.1e6*f/100) for s,f in zip(S,F)},' province-wide shares Zheng 3.08/Lin 8.7/Chen 11.12:',[int(1.1e6*v) for v in(.0308,.087,.1112)])
