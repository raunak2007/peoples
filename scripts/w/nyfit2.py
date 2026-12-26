import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import csv,json,numpy as np
from concurrent.futures import ProcessPoolExecutor
KY=110.57; KX=111.32*np.cos(np.radians(40.67)); Z=json.load(open('nyc_z.json')); NM=list(Z); CD={c:i for i,k in enumerate(NM) for c in Z[k]['cd']}
G={}
for l in open('../dl2/ny_gaz.txt'):
    a=[t.strip() for t in l.split('\t')]
    if a[0]=='NY': G[a[1]]=(float(a[-1])*KX,float(a[-2])*KY,np.sqrt(float(a[2])/np.pi)/1000)
PU={r['STATEFP']+r['COUNTYFP']+r['TRACTCE']:int(r['PUMA5CE']) for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig')) if r['STATEFP']=='36'}
CV=np.array([[Z[k]['C'],Z[k]['F']] for k in NM]); QB=CV[:6].min(0); BB=CV[6:].min(0)
OT={'36061':(.367,.2),'36005':(.274,.187),'36085':(.707,.127),'36059':(.431,.147)}   # approx, neighbours
P=[];U=[(0,0)]+[(.6*np.cos(t),.6*np.sin(t)) for t in np.arange(6)*np.pi/3]
for r in csv.DictReader(open('../dl2/nyt.txt'),delimiter='|'):
    g=r['GEO_ID'][-11:]; w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0); f=g[:5]
    if g not in G or w<=0: continue
    x,y,R=G[g]; R=min(R,1.2)
    if f in('36081','36047'): p=PU[g]; z=CD[(400 if p>=4400 else 300)+p%100]; t=CV[z]; b=QB if f=='36081' else BB
    else: z=99; t=b=np.array(OT[f])
    for u,v in U: P.append((x+R*u,y+R*v,w/7,z,*t,*b))
P=np.array(P); _m=P[:,3]<99; from scipy.spatial import cKDTree as _K
P=P[_m|(_K(P[_m][:,:2]).query(P[:,:2])[0]<1.5)]; X,Y,W=P[:,0],P[:,1],P[:,2]; zn=P[:,3].astype(int); t=P[:,4:6]; b=P[:,6:8]; un=1-b.sum(1)
A=np.array([(CV[i]-(QB if i<6 else BB))/(1-(QB if i<6 else BB).sum()) for i in range(len(NM))])
Wt={z:W[zn==z].sum() for z in set(zn)}; WR=W; W=W*np.array([1 if z==99 else min(3,(12000/Wt[z])**.5 if Wt[z]<12000 else 1) for z in zn])*np.where(zn==99,2,1)
base=W*abs(b-t).sum(1); gain=np.array([base-W*abs(b+a*un[:,None]-t).sum(1) for a in A])
def val(i,c,tz): return gain[tz[i]][np.hypot(X-c[0],Y-c[1])<=c[2]].sum()-12*c[2]
def ov(q,i,c): return sum(max(0,c[2]+q[j,2]+.12-np.hypot(c[0]-q[j,0],c[1]-q[j,1])) for j in range(len(q)) if j!=i)
def run(a):
    tz,seed=a; n=len(tz); r=np.random.default_rng(seed); q=np.zeros((n,3))
    for i,z in enumerate(tz): k=np.flatnonzero(zn==z); c=r.choice(k,p=W[k]/W[k].sum()); q[i]=X[c],Y[c],r.uniform(.4,1)
    v=np.array([val(i,q[i],tz) for i in range(n)]); N=24000
    for s in range(N):
        T=1-s/N; i=r.integers(n); c=q[i].copy(); lam=1000+12000*(1-T)
        if r.random()<.05*T: k=np.flatnonzero(zn==tz[i]); j=r.choice(k,p=W[k]/W[k].sum()); c=np.array([X[j],Y[j],r.uniform(.4,1.5)])
        else: c+=r.normal(0,[.7,.7,.4])*(T+.05); c[2]=np.clip(c[2],.4,7)
        nv=val(i,c,tz); d=nv-v[i]-lam*(ov(q,i,c)-ov(q,i,q[i]))
        if d>0 or r.random()<np.exp(d/(300*T**2+2)): q[i]=c; v[i]=nv
    for _ in range(400):                       # repair: shrink the cheaper circle of each overlapping pair
        bad=[(i,j) for i in range(n) for j in range(i) if q[i,2]+q[j,2]+.12>np.hypot(*(q[i,:2]-q[j,:2]))]
        if not bad: break
        for i,j in bad: k=i if v[i]<v[j] else j; q[k,2]=max(q[k,2]-.05,.05)
    v=np.array([val(i,q[i],tz) for i in range(n)])
    for s in range(12000):
        i=r.integers(n); c=q[i]+r.normal(0,[.25,.25,.2])*r.choice([1,.3]); c[2]=np.clip(c[2],.05,7)
        if ov(q,i,c)>0: continue
        nv=val(i,c,tz)
        if nv>v[i]: q[i]=c; v[i]=nv
    ok=sum(ov(q,j,q[j]) for j in range(n))<1e-9
    return tuple(tz),v.sum(),(q if ok else None)
W0=W
def report(tz,q):
    W=WR; I=np.zeros(len(X),int)-1; s=b.copy(); hits=np.zeros(len(X),int)
    for i,z in enumerate(tz): k=np.hypot(X-q[i,0],Y-q[i,1])<=q[i,2]; s[k]+=(A[z]*un[k][:,None]); I[k]=z; hits+=k
    m=zn<99; print('double',int(W[hits>1].sum()),'err now %.4f split %.4f'%tuple(np.average(abs(v-t[m]).sum(1),weights=W[m])/2 for v in (np.where((zn[m]<6)[:,None],np.average(t[zn<6],axis=0,weights=W[zn<6]),np.average(t[(zn>5)&m],axis=0,weights=W[(zn>5)&m])),s[m])),'others hit',int(W[(~m)&(I>=0)].sum()))
    for z,k in enumerate(NM): h=zn==z; print('  %-48s own %.2f other %.2f base %.2f | map C %.2f F %.2f | want %.2f %.2f'%(k,W[h&(I==z)].sum()/W[h].sum(),W[h&(I>=0)&(I!=z)].sum()/W[h].sum(),W[h&(I<0)].sum()/W[h].sum(),*np.average(s[h],axis=0,weights=W[h]),*CV[z]))
    for n,h in(('Queens',zn<6),('Brooklyn',(zn>5)&m)): print(n,np.average(s[h],axis=0,weights=W[h]).round(3),np.average(t[h],axis=0,weights=W[h]).round(3))
if __name__=='__main__':
    cf=[(0,0,1,2,2,3,3,3,4,5,5,6,6,7,8,9,9,10,10),(0,0,1,2,2,3,3,3,4,4,5,5,6,6,7,7,8,9,9,10,10),(0,0,1,2,2,3,3,3,3,4,4,5,5,6,6,7,7,8,8,9,9,9,10,10)]
    with ProcessPoolExecutor(6) as e: R=list(e.map(run,[(c,s) for c in cf for s in range(12)]))
    json.dump([(r[0],r[1],r[2].tolist() if r[2] is not None else None) for r in R],open('nyfit2.json','w'))
    for c in cf:
        print(sum(r[2] is not None for r in R if r[0]==c)); bst=sorted((r for r in R if r[0]==c and r[2] is not None),key=lambda r:-r[1]); print('\n',len(c),'circles',[round(r[1]) for r in bst[:4]],'max possible',round(sum(gain[z][zn==z].sum() for z in range(11)))); report(bst[0][0],bst[0][2]) if bst else None

        q=bst[0][2]; print([(z,round(x/KX,3),round(y/KY,3),round(r,2)) for z,(x,y,r) in zip(bst[0][0],q.tolist())]) if bst else 0
