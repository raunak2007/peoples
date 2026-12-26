from m import *
BG={'Delhi area':0,'UttarPradesh':1,'Uttarakhand':1,'Bihar':2,'Jharkhand':2,'Rajasthan':3,'MadhyaPradesh':4,'Chhattisgarh':4,'Haryana':5,'HimachalPradesh':5}; BN=['Delhi','UP+UK','Bih+Jh','Raj','MP+CG','Har+HP']
def belt(x):
    v=np.zeros(6)
    for s,i in BG.items(): v[i]+=x[G.index(s)]
    return v
r=np.random.default_rng(0)
cfg=[(p,l) for p in (.5,1) for l in (.01,.03)]; MOD=[(build(0,p),l) for p,l in cfg]
# simulation: realistic non-belt mix, belt 30%, random belt split, random emphasis of districts, noise
nb=[i for i,s in enumerate(G) if s not in BG]; T=[];E=[]
for t in range(150):
    t6=r.dirichlet(np.array([3,3,2,1.5,1.5,1.])); y=np.zeros(n); 
    def mix(mask): 
        w=uu*mean**.75*mask*np.exp(r.normal(0,.7,n)); return (K*w[:,None]).sum(0)/w.sum()
    for q in range(6): y+=.3*t6[q]*mix(np.array([BG.get(G[a],-1)==q for a in g]))
    o=r.dirichlet(np.ones(len(nb))); 
    for a,i in zip(o,nb): y+=.7*a*mix(g==i)
    y*=np.exp(r.normal(0,.12,n)); (W,C),l=MOD[t%4]; b=belt(fit(y,W,C,l)); T.append(100*t6); E.append(100*b/b.sum())
T,E=np.array(T),np.array(E); print(BN); print('sim corr',[round(np.corrcoef(T[:,i],E[:,i])[0,1],2) for i in range(6)],'bias',(E-T).mean(0).round(1),'rmse',((E-T)**2).mean(0).__pow__(.5).round(1),'mean true',T.mean(0).round())
out={}
for k,y in Y.items():
    B=[]; tot=[]
    for (W,C),l in MOD:
        for _ in range(12): x=fit(y,W,C,l,r); b=belt(x); tot.append(b.sum()); B.append(100*b/b.sum())
    out[nm[k]]=(np.array(B),np.mean(tot),y)
# simple index: ties relative to 50-county average, belt groups, user-weighted, normalised within belt
bg=np.array([BG.get(G[a],-1) for a in g]); S={k:np.array([(uu*v[2])[bg==q].sum() for q in range(6)]) for k,v in out.items()}; S={k:v/v.sum() for k,v in S.items()}; av=np.mean(list(S.values()),0); print('avg raw tie share',(100*av).round(1))
M=np.array([v[0].mean(0) for v in out.values()]); print('avg model',M.mean(0).round(1)); I=np.array([S[k]/av for k in out]); print('model vs raw index corr',[round(np.corrcoef(M[:,q],I[:,q])[0,1],2) for q in range(6)])
for k,(B,t,y) in out.items():
    hu=PU[k][1] if k in PU else None; hs=100*(hu[8])/sum(hu) if hu else 0
    print(f'{k:<26} Hindi% {hs:>3.0f} belt {t:>3.0f} |',B.mean(0).round().astype(int),[f'{int(a)}-{int(b)}' for a,b in zip(np.percentile(B,10,0),np.percentile(B,90,0))],'idx',(100*S[k]/av).round().astype(int))
