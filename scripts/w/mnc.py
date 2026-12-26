import csv,json,math,numpy as np
import nyfit2 as F
from concurrent.futures import ProcessPoolExecutor
KY=F.KY;KX=F.KX; C3=np.array([.415,.49]); B0=np.array([.330,.017]); a=(C3-B0)/(1-B0.sum())
FX=np.array([[x*KX,y*KY,r] for _,x,y,r in json.load(open('pol.json'))])
P=[]
for r in csv.DictReader(open('../dl2/nyt.txt'),delimiter='|'):
    g=r['GEO_ID'][-11:]; f=g[:5]; w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0)
    if g not in F.G or w<=0 or f not in('36061','36047','36081'): continue
    x,y,R=F.G[g]; 
    if math.hypot(x+73.985*KX,y-40.717*KY)>5: continue
    z=(0 if F.PU[g]==4103 else 1) if f=='36061' else 2
    P+=[(x+R*u,y+R*v,w/19,z) for u,v in [(0,0)]+[(q*np.cos(t),q*np.sin(t)) for q,n in((.5,6),(.87,12)) for t in np.arange(n)*2*np.pi/n]]
X,Y,W,zn=np.array(P).T; d=abs(a*(1-B0.sum())).sum(); G=np.where(zn==0,d,-d)*W*np.where(zn==2,1.5,1)
def run(s):
    n,seed=s; r=np.random.default_rng(seed); q=np.c_[r.normal(-73.988*KX,.6,n),r.normal(40.717*KY,.6,n),r.uniform(.2,.6,n)]
    v=lambda c:G[np.hypot(X-c[0],Y-c[1])<=c[2]].sum()
    al=lambda q,i,c:any(c[2]+p[2]+.04>math.hypot(c[0]-p[0],c[1]-p[1]) for p in np.vstack([np.delete(q,i,0),FX]))
    for i in range(n):
        while al(q,i,q[i]) and q[i,2]>.02: q[i,2]-=.02
    vs=[v(c) for c in q]; best=(-1e9,q)
    for t in range(15000):
        T=max(0,1-t/11000); i=r.integers(n); c=q[i]+r.normal(0,[.25,.25,.15])*r.choice([1,.3]); c[2]=np.clip(c[2],.02,2)
        if al(q,i,c): continue
        nv=v(c)
        if nv>vs[i] or r.random()<np.exp((nv-vs[i])/(150*T+.5)): q[i]=c; vs[i]=nv
        if sum(vs)>best[0]: best=(sum(vs),q.copy())
    return n,*best
if __name__=='__main__':
    print('immigrants',[int(W[zn==z].sum()) for z in(0,1,2)])
    with ProcessPoolExecutor(6) as e: R=list(e.map(run,[(n,s) for n in(1,2,3) for s in range(6)]))
    for n in(1,2,3):
        b=max((r for r in R if r[0]==n),key=lambda r:r[1]); q=b[2]; L=[(round(x/KX,3),round(y/KY,3),math.floor(r*100)/100) for x,y,r in q.tolist()]; I=np.zeros(len(X),bool)
        for x,y,r in L: I|=np.hypot(X-x*KX,Y-y*KY)<=r
        print(n,'own %.2f'%(W[I&(zn==0)].sum()/W[zn==0].sum()),'rest of Manhattan caught',int(W[I&(zn==1)].sum()),'Brooklyn/Queens',int(W[I&(zn==2)].sum()),L)
