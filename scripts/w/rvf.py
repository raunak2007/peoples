import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import csv,json,math,numpy as np
from concurrent.futures import ProcessPoolExecutor
KY=110.57; CF={'06':(33.9,'06065',{6514},(.309,.122),'CA')}
import sys; sys.path.insert(0,'~/oss/peoples/scripts')
import make_regional_subgroups as mk
FX=[(x,y,r) for k in('06071','06037','06059') for _,_,x,y,r in mk.AREA_CIRCLES[k]]
def load(st):
    lat,fc,low,cv,ab=CF[st]; KX=111.32*np.cos(np.radians(lat)); G={}
    for l in open(f'../dl2/g{st}.txt'):
        a=[t.strip() for t in l.split('\t')]
        if a[0]==ab: G[a[1]]=(float(a[-1])*KX,float(a[-2])*KY,math.sqrt(float(a[2])/math.pi)/1000)
    PU={r['STATEFP']+r['COUNTYFP']+r['TRACTCE']:int(r['PUMA5CE']) for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig')) if r['STATEFP']==st}
    P=[]
    for r in csv.DictReader(open('../dl2/t0648.txt'),delimiter='|'):
        g=r['GEO_ID'][-11:]
        if g[:2]!=st or g not in G: continue
        w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0)
        if w<=0: continue
        x,y,R=G[g]; R=min(R,1.5); z=2 if g[:5]!=fc else (1 if PU[g] in low else 0)
        for u,v in [(0,0)]+[(q*np.cos(a),q*np.sin(a)) for q,n in((.5,6),(.87,12)) for a in np.arange(n)*2*np.pi/n]: P.append((x+R*u,y+R*v,w/19,z))
    return KX,np.array(cv),np.array(P,float)
def run(a):
    st,n,seed=a; KX,cv,P=load(st); 
    X,Y,W,zn=P.T; r=np.random.default_rng(seed); k=np.flatnonzero(zn==0); near=np.zeros(len(X),bool)
    m=(X>X[k].min()-15)&(X<X[k].max()+15)&(Y>Y[k].min()-15)&(Y<Y[k].max()+15); X,Y,W,zn=X[m],Y[m],W[m],zn[m]; k=np.flatnonzero(zn==0)
    g=W*np.array([1,-1,-3])[zn.astype(int)]; q=np.zeros((n,3)); val=lambda c:g[np.hypot(X-c[0],Y-c[1])<=c[2]].sum()-3*c[2]
    for i in range(n): c=r.choice(k,p=W[k]/W[k].sum()); q[i]=X[c],Y[c],.1
    v=[val(c) for c in q]; best=(-1e9,q.copy())
    for s in range(12000):
        T=max(0,1-s/9000); i=r.integers(n); c=q[i]+r.normal(0,[1,1,.7])*r.choice([1.5,.4,.1])*(T+.1); c[2]=np.clip(c[2],.1,15)
        if any(j!=i and c[2]+q[j,2]+.08>math.hypot(c[0]-q[j,0],c[1]-q[j,1]) for j in range(n)): continue
        if any(c[2]+f[2]+.1>math.hypot(c[0]-f[0]*KX,c[1]-f[1]*KY)*.996 for f in FX): continue
        nv=val(c); e=nv-v[i]
        if e>0 or r.random()<np.exp(e/(150*T+.5)): q[i]=c; v[i]=nv
        if sum(v)>best[0]: best=(sum(v),q.copy())
    return st,n,*best
def rep(st,L):
    KX,cv,P=load(st); X,Y,W,zn=P.T; I=np.zeros(len(X)); each=[]
    for x,y,k in L: h=np.hypot(X-x*KX,Y-y*KY)<=k; I+=h; each.append(int(W[h&(zn==0)].sum()))
    f=lambda z:W[(zn==z)&(I>0)].sum(); print(st,len(L),'double',int((I>1).sum()),'target %d in %.2f'%(W[zn==0].sum(),f(0)/W[zn==0].sum()),'low %d wrongly in %.2f'%(W[zn==1].sum(),f(1)/W[zn==1].sum()),'other counties',int(f(2)),each,L)
if __name__=='__main__':
    jobs=[(st,n,s) for st in CF for n in(2,3,4,5,6) for s in range(6)]
    with ProcessPoolExecutor(6) as e: R=list(e.map(run,jobs))
    for st,n in sorted({(r[0],r[1]) for r in R}):
        b=max((r for r in R if r[:2]==(st,n)),key=lambda r:r[2]); KX=load(st)[0]; rep(st,[(float(round(x/KX,3)),float(round(y/KY,3)),math.floor(k*100)/100) for x,y,k in b[3].tolist()])
