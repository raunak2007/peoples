import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import csv,json,math,numpy as np
from concurrent.futures import ProcessPoolExecutor
KY=110.57; KX=111.32*np.cos(np.radians(42.3)); Z=json.load(open('maz.json')); K=list(Z); CV=np.array([[Z[k]['C'],Z[k]['F']] for k in K]); G={}
for l in open('../dl2/ma_gaz.txt'):
    a=[t.strip() for t in l.split('\t')]
    if a[0]=='MA': G[a[1]]=(float(a[-1])*KX,float(a[-2])*KY,math.sqrt(float(a[2])/math.pi)/1000)
PU={r['STATEFP']+r['COUNTYFP']+r['TRACTCE']:int(r['PUMA5CE']) for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig')) if r['STATEFP']=='25'}
ZN={903:0,904:1,905:1,609:3}; P=[]
for r in csv.DictReader(open('../dl2/mat.txt'),delimiter='|'):
    g=r['GEO_ID'][-11:]; w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0); f=g[:5]
    if g not in G or w<=0: continue
    x,y,R=G[g]; R=min(R,2)
    if f=='25021': z=ZN.get(PU[g],2); b=CV[2]
    elif f=='25017': z=ZN.get(PU[g],4); b=CV[4]
    else: z=9; b=np.array([.555,.013]) if f=='25025' else np.array([.274,.188])
    t=CV[z] if z<9 else b
    for u,v in [(0,0)]+[(q*np.cos(a),q*np.sin(a)) for q,n in((.5,6),(.87,12)) for a in np.arange(n)*2*np.pi/n]: P.append((x+R*u,y+R*v,w/19,z,*t,*b,f=='25025'))
P=np.array(P,float); X,Y,W=P[:,0],P[:,1],P[:,2]; zn=P[:,3].astype(int); t=P[:,4:6]; b=P[:,6:8]; un=1-b.sum(1); BS={0:2,1:2,3:4}
A={z:(CV[z]-CV[c])/(1-CV[c].sum()) for z,c in BS.items()}; pen=np.where(zn==9,3,1); e0=W*abs(b-t).sum(1)*pen; gain={z:e0-W*abs(b+a*un[:,None]-t).sum(1)*pen for z,a in A.items()}
val=lambda z,c:gain[z][np.hypot(X-c[0],Y-c[1])<=c[2]].sum()-10*c[2]
bad=lambda q,i,c:any(c[2]+q[j,2]+.05>math.hypot(c[0]-q[j,0],c[1]-q[j,1]) for j in range(len(q)) if j!=i)
def run(a):
    tz,seed=a; n=len(tz); r=np.random.default_rng(seed); q=np.zeros((n,3))
    for i,z in enumerate(tz): k=np.flatnonzero(zn==z); c=r.choice(k,p=W[k]/W[k].sum()); q[i]=X[c],Y[c],.1
    v=[val(z,c) for z,c in zip(tz,q)]; best=(-1e9,q)
    for s in range(14000):
        T=max(0,1-s/10500); i=r.integers(n); c=q[i]+r.normal(0,[1,1,.7])*r.choice([1,.4,.1])*(T+.1); c[2]=np.clip(c[2],.1,14)
        if bad(q,i,c): continue
        nv=val(tz[i],c); g=nv-v[i]
        if g>0 or r.random()<np.exp(g/(200*T+1)): q[i]=c; v[i]=nv
        if sum(v)>best[0]: best=(sum(v),q.copy())
    return tz,*best
def rep(tz,L):
    s=b.copy(); I=np.full(len(X),-1); h=np.zeros(len(X))
    for z,(x,y,r) in zip(tz,L): k=np.hypot(X-x*KX,Y-y*KY)<=r; s[k]+=A[z]*un[k][:,None]; I[k]=z; h+=k
    m=zn<9; av=lambda k,v:np.average(v[k],axis=0,weights=W[k]); nf=zn<3; md=(zn==3)|(zn==4); flat=np.where(nf[:,None],av(nf,t),av(md,t))
    print('double',int(W[h>1].sum()),'err %.4f from %.4f'%(av(m,abs(s-t).sum(1))/2,av(m,abs(flat-t).sum(1))/2),'Suffolk caught',int(W[(P[:,8]==1)&(I>=0)].sum()),'other counties',int(W[(zn==9)&(P[:,8]==0)&(I>=0)].sum()))
    for z in range(5): k=zn==z; print('  ',K[z],int(W[k].sum()),'own %.2f other circle %.2f'%(W[k&(I==z)].sum()/W[k].sum(),W[k&(I>=0)&(I!=z)].sum()/W[k].sum()),'map',av(k,s).round(3),'want',CV[z])
    print('   Norfolk',av(nf,s).round(3),av(nf,t).round(3),'Middlesex',av(md,s).round(3),av(md,t).round(3)); print('  ',list(zip(tz,L)))
if __name__=='__main__':
    cf=[(0,1,1,3),(0,0,1,1,1,3),(0,0,1,1,1,3,3)]
    with ProcessPoolExecutor(6) as e: R=list(e.map(run,[(c,s) for c in cf for s in range(6)]))
    for c in cf: b_=max((r for r in R if r[0]==c),key=lambda r:r[1]); print(len(c),'circles',round(b_[1])); rep(c,[(float(round(x/KX,3)),float(round(y/KY,3)),math.floor(r*100)/100) for x,y,r in b_[2].tolist()])
