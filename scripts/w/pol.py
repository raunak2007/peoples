import json,math,re,sys
import nyfit2 as F, numpy as np
from concurrent.futures import ProcessPoolExecutor
KX,KY=F.KX,F.KY; b=max((r for r in json.load(open('nyfit2.json')) if len(r[0])==21 and r[2]),key=lambda r:r[1])
tz=[z for z,q in zip(b[0],b[2]) if q[2]>.1]; Q0=np.array([q for q in b[2] if q[2]>.1])
i0=[i for i,z in enumerate(tz) if z==0][1]; i7=[i for i,z in enumerate(tz) if z==7][0]
def okb(i,c):
    n,w=(c[1]+c[2])/KY,(c[0]-c[2])/KX
    return n<=40.802 and w>=-74.056 if tz[i] in(0,7) else w>=-74.056 if tz[i]>5 else n<=40.802 or tz[i]!=2 and tz[i]!=3 or n<=40.80
def ov(q,i,c): return any(c[2]+q[j,2]+.04>math.hypot(c[0]-q[j,0],c[1]-q[j,1]) for j in range(len(q)) if j!=i)
def run(seed):
    r=np.random.default_rng(seed); q=Q0.copy(); 
    for i in range(len(tz)):
        while not okb(i,q[i]): q[i,2]-=.05
    v=np.array([F.val(i,q[i],tz) for i in range(len(tz))]); best=v.sum(),q.copy(); N=45000
    for s in range(N):
        T=max(0,1-s/(N*.8)); i=r.integers(len(tz)); c=q[i]+r.normal(0,[.35,.35,.25])*r.choice([1,.3,.1]); c[2]=np.clip(c[2],.2,7)
        if r.random()<.3 and s>N*.3:          # move the shared edge of two neighbours together
            j=min((k for k in range(len(tz)) if k!=i),key=lambda k:math.hypot(*(q[k,:2]-q[i,:2]))-q[k,2]); d=r.normal(0,.12); e=q[j].copy(); e[2]=np.clip(e[2]-d,.2,7); c=q[i].copy(); c[2]=np.clip(c[2]+d,.2,7); p=q.copy(); p[j]=e; p[i]=c
            if ov(p,i,c) or ov(p,j,e) or not okb(i,c) or not okb(j,e): continue
            n1,n2=F.val(i,c,tz),F.val(j,e,tz); g=n1+n2-v[i]-v[j]
            if g>0 or r.random()<np.exp(g/(120*T+1)): q=p; v[i]=n1; v[j]=n2
        else:
            if ov(q,i,c) or not okb(i,c): continue
            nv=F.val(i,c,tz); g=nv-v[i]
            if g>0 or r.random()<np.exp(g/(120*T+1)): q[i]=c; v[i]=nv
        if v.sum()>best[0]: best=(v.sum(),q.copy())
    return best
if __name__=='__main__':
    with ProcessPoolExecutor(6) as e: R=sorted(e.map(run,range(12)),key=lambda r:-r[0])
    print([round(r[0]) for r in R],'start',round(b[1])); q=R[0][1]; q=np.c_[np.round(q[:,0]/KX,3)*KX,np.round(q[:,1]/KY,3)*KY,np.floor(q[:,2]*100)/100]; F.report(tz,q)
    L=[(z,round(x/KX,3),round(y/KY,3),round(r,2)) for z,(x,y,r) in zip(tz,q.tolist())]; json.dump(L,open('pol.json','w'))
    for l in L: print(*l)
