import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import csv,json,re,zipfile,io,math,numpy as np
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from shapely.geometry import shape,Point
def pts():
    Z=defaultdict(lambda:defaultdict(float))
    for r in csv.DictReader(open('../ca/ca_FSA.csv')): Z[r['GEO_DESC'][-3:]][r['CHARACTERISTIC']]=float(r['OBS_VALUE'] or 0)
    G={l.split('\t')[1]:(float(l.split('\t')[10]),float(l.split('\t')[9])) for l in zipfile.ZipFile('../ca/geoCA.zip').read('CA.txt').decode().splitlines()}
    P={'Toronto':[], 'Lower':[]}; gb=[(f['properties']['shapeName'],shape(f['geometry']).buffer(0)) for f in json.load(open('../ca/gb_CAN2.json'))['features'] if f['properties']['shapeName']=='Toronto' or 'Lower Main' in f['properties']['shapeName']]
    for z,d in Z.items():
        if z not in G: 
            if d['670']>300: print('no coords',z,d['670'])
            continue
        if z[0] not in 'LMV': continue
        T=sum(d[k] for k in('676','672','673','674','675','671'))
        for n,g in gb:
            if g.buffer(.02).contains(Point(G[z])) and T>0: P[n.split()[0].split('-')[0] if n=='Toronto' else 'Lower'].append((G[z][0],G[z][1],T,d['676']/T,z))
    return P
def ev(X,Y,W,s,q):
    a=np.full(len(X),-1)
    for i,c in enumerate(q): a[np.hypot(X-c[0],Y-c[1])<=c[2]]=i
    m=np.array([np.average(s[a==i],weights=W[a==i]) if (a==i).any() else 0 for i in range(-1,len(q))]); return a,m
def run(j):
    L,n,seed=j; lat=np.mean([p[1] for p in L]); kx=111.32*math.cos(math.radians(lat)); X=np.array([p[0] for p in L])*kx; Y=np.array([p[1] for p in L])*110.57; W=np.array([p[2] for p in L]); s=np.array([p[3] for p in L]); r=np.random.default_rng(seed)
    def cost(q): a,m=ev(X,Y,W,s,q); return (W*np.abs(s-m[a+1])).sum()/W.sum()+ sum(max(0,m[0]+.02-x) for x in m[1:])*1+ .0002*len(q)
    q=np.array([[X[k],Y[k],1.] for k in r.choice(len(X),n,p=W/W.sum())]); c=cost(q); best=(9,q)
    for t in range(9000):
        T=max(0,1-t/7000); i=r.integers(n); e=q[i]+r.normal(0,[4,4,2])*r.choice([1.5,.4,.1])*(T+.1); e[2]=np.clip(e[2],1.5,15)
        if any(k!=i and e[2]+q[k,2]+.1>math.hypot(e[0]-q[k,0],e[1]-q[k,1]) for k in range(n)): continue
        p=q.copy(); p[i]=e; d=cost(p)
        if d<c or r.random()<math.exp((c-d)/(.004*T+1e-5)): q,c=p,d
        if c<best[0]: best=(c,q.copy())
    q=best[1]; a,m=ev(X,Y,W,s,q); return n,best[0],[(round(x/kx,3),round(y/110.57,3),round(z,2)) for x,y,z in q],m.round(3).tolist(),[round(W[a==i].sum()) for i in range(-1,n)],[[L[k][4] for k in np.flatnonzero(a==i)] for i in range(n)]
if __name__=='__main__':
    P=pts(); jobs=[]
    for k,L in P.items():
        W=np.array([p[2] for p in L]); s=np.array([p[3] for p in L]); m=np.average(s,weights=W); print(k,len(L),W.sum(),'mean',round(m,3),'err with one number',round((W*abs(s-m)).sum()/W.sum(),3)); jobs+=[(k,(L,n,x)) for n in(2,3,4,5,6) for x in range(5)]
    with ProcessPoolExecutor(6) as e: R=list(e.map(run,[j for _,j in jobs]))
    for k in P:
        for n in(2,3,4,5,6):
            b=min((r for (kk,_),r in zip(jobs,R) if kk==k and r[0]==n),key=lambda r:r[1]); print(k,n,round(b[1],3),b[2],b[3],b[4]); 
            if n>=4: print('    ',[' '.join(z[:9]) for z in b[5]])
