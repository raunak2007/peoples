import numpy as np,json,csv
from scipy.optimize import nnls
import fit as F
from fit import D,R,reg,pop,IDg,gadm
S=F.load('punjab.csv',IDg); g=gadm('IND'); P=np.array([pop[d] for d in D]); inv={v:k for k,v in IDg.items()}
K=np.array([[S[('IN',inv[d])].get(o,0) for o in D] for d in D])
nu=[k for k,v in g.items() if v[1] in('Haryana','Chandigarh','NCTofDelhi','HimachalPradesh','JammuandKashmir') or v[0] in('Ganganagar','Hanumangarh')]
nu=[k for k in nu if ('IN',k) in S]; grp={}
for k in nu: grp.setdefault(g[k][1],[]).append(k)
rest=[k[1] for k in S if k[0]=='IN' and k[1] not in inv.values() and k[1] not in nu]
def col(ks): return np.mean([[S[('IN',k)].get(d,0) for d in D] for k in ks],0)
NU=np.c_[tuple(col(v) for v in grp.values())+(col(rest),)]; M=np.c_[K,NU]
RG=('Majha','Malwa','Doaba')
r3={d:(r if r!='Puadh' else 'Malwa') for d,r in reg.items()}
def agg(v,rr=r3): t=v.sum(); return np.array([100*sum(v[i] for i,d in enumerate(D) if rr[d]==r)/t for r in RG])
def est(key,rng=None,lam=.02):
    s=np.array([S[key].get(d,0) for d in D],float)
    if rng is not None: s=s*np.exp(rng.normal(0,.08,len(s)))
    w=1/np.maximum(s,s.max()*.03); idx=rng.choice(len(D),len(D)) if rng is not None else np.arange(len(D))
    sc=M.max(0); A=M/sc*w[:,None]
    x,_=nnls(A[idx],(s*w)[idx]); x=x/sc
    pu=x[:len(D)]; mo=pu.copy(); mo[D.index('Sahibzada Ajit Singh Nagar')]=0
    return s,agg(s*P),agg(mo),pu,x
def both(key,n=60):
    s,raw,dec,pu,x=est(key); r=np.random.default_rng(0); B=np.array([est(key,r)[2] for _ in range(n)])
    return s,raw,dec,np.percentile(B,[10,90],axis=0),pu
if __name__=='__main__':
    # recovery test: known mixes pushed through the friendship matrix with noise and 40% other-Indian ties
    rng=np.random.default_rng(1); E=[];E2=[]
    for _ in range(300):
        a=rng.dirichlet([1.5]*3); m=np.zeros(len(D))
        for j,q in enumerate(RG):
            ii=[i for i,d in enumerate(D) if r3[d]==q and 'Ajit' not in d]; m[ii]=a[j]*rng.dirichlet([2]*len(ii))
        S[('T','x')]=dict(zip(D,(K@m+.4*NU[:,3]*rng.random()+.4*NU[:,-1]*rng.random())*np.exp(rng.normal(0,.08,len(D)))))
        s,raw,dec,_,_=est(('T','x')); E.append(np.abs(dec-100*a)); E2.append(np.abs(raw-100*a))
    print('recovery mean abs error: untangled',np.mean(E,0).round(1),'raw',np.mean(E2,0).round(1))
    N={k:v for c in('USA','CAN','ITA','AUS','NZL') for k,v in gadm(c).items()}
    W={'CA':None}
    rows=[]
    for key in S:
        if key[0] in('CA','US','IT','AU','NZ') and key[1] in N:
            s=np.array([S[key].get(d,0) for d in D]); rows.append((s.mean(),key))
    rows.sort(reverse=True)
    for c,k in(('CA',22),('US',34),('IT',10),('AU',14),('NZ',8)):
        for m,key in [r for r in rows if r[1][0]==c][:k]:
            s,raw,dec,b,pu=both(key,30); print(c,N[key[1]][0],N[key[1]][1][:12],int(m),'raw',raw.round().astype(int),'untangled',dec.round().astype(int),'lo',b[0].round().astype(int),'hi',b[1].round().astype(int))
