import csv,numpy as np,sys,time
from concurrent.futures import ProcessPoolExecutor
G={}
for l in open('../dl2/tr.zip'):
    a=[x.strip() for x in l.split('\t')]
    if a[0]=='CA': G[a[1]]=(float(a[-1]),float(a[-2]))
P={r['STATEFP']+r['COUNTYFP']+r['TRACTCE']:int(r['PUMA5CE']) for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig'))}
Z={**{p:0 for p in(111,112,113,123,114,115,116,122)},**{p:1 for p in(117,118,121)},**{p:2 for p in(119,120)},101:3}
T=[]
for r in csv.DictReader(open('../dl2/tb.txt'),delimiter='|'):
    g=r['GEO_ID'][-11:]; w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0)
    if g in G and g in P: T.append((*G[g],w,Z.get(P[g],9) if g.startswith('06001') else 9))
T=np.array(T,float); X=T[:,0]*111.32*np.cos(np.radians(37.7)); Yk=T[:,1]*110.57; W=T[:,2]; zn=T[:,3].astype(int)
if __name__=='__main__': print('weight by zone',{z:int(W[zn==z].sum()) for z in(0,1,2,3,9)})
def run(a):
    z,k,seed=a; r=np.random.default_rng(seed); m=zn==z; val=np.where(m,W,-1.0*W-0); val[zn==9]*=1.5
    I=np.flatnonzero(m&(W>0)); p=W[I]/W[I].sum(); c=r.choice(I,k,p=p); cur=np.c_[X[c],Yk[c],r.uniform(1.5,5,k)]
    def sc(q):
        o=0
        for i in range(k):
            for j in range(i): o+=max(0,q[i,2]+q[j,2]+.3-np.hypot(*(q[i,:2]-q[j,:2])))
        ins=((X[:,None]-q[:,0])**2+(Yk[:,None]-q[:,1])**2<=q[:,2]**2).any(1)
        return val[ins].sum()-3000*o, o, ins
    s,o,ins=sc(cur); best=(s,cur.copy()) if o==0 else (-1e9,cur)
    for t in range(9000):
        q=cur.copy(); i=r.integers(k); q[i]+=r.normal(0,[1.2,1.2,.7])*(1-t/10000+.05); q[i,2]=np.clip(q[i,2],1,14)
        n,o,_=sc(q)
        if n>s or r.random()<np.exp((n-s)/(400*(1-t/9000)+1)): cur,s=q,n
        if o==0 and n>best[0]: best=(n,q.copy())
    q=best[1]; ins=sc(q)[2]; return z,k,best[0],W[ins&m].sum()/W[m].sum(),{v:int(W[ins&(zn==v)].sum()) for v in(0,1,2,3,9)},[(round(a/(111.32*np.cos(np.radians(37.7))),3),round(b/110.57,3),round(c,1)) for a,b,c in q]
if __name__=='__main__':
    t=time.time(); J=[(0,k,s) for k in(2,3,4,5) for s in range(8)]+[(1,k,s) for k in(1,2,3) for s in range(4)]+[(2,k,s) for k in(1,2) for s in range(4)]
    with ProcessPoolExecutor(8) as e: R=list(e.map(run,J))
    for key in sorted({r[:2] for r in R}): b=max((r for r in R if r[:2]==key),key=lambda r:r[2]); print(b[0],'k',b[1],'covered %.2f'%b[3],b[4],b[5])
    print(round(time.time()-t),'s')
