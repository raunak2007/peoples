import os,sys; os.environ['OPENBLAS_NUM_THREADS']='1'
import csv,json,math,numpy as np
from concurrent.futures import ProcessPoolExecutor
Q=json.load(open('hlz.json')); KY=110.57
def load(st):
    lat={'15':21.4,'32':36.15}[st]; KX=111.32*np.cos(np.radians(lat)); fc=dict([('15','15003'),('32','32003')])[st]; G={}
    for l in open(f'../dl2/g{st}.txt'):
        a=[t.strip() for t in l.split('\t')]
        if a[0] in('HI','NV'): G[a[1]]=(float(a[-1])*KX,float(a[-2])*KY,math.sqrt(float(a[2])/math.pi)/1000)
    PU={r['STATEFP']+r['COUNTYFP']+r['TRACTCE']:int(r['PUMA5CE']) for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig')) if r['STATEFP']==st}
    P=[]
    if st=='15': cv=np.array([[Q['15003ALL but Waikiki']['C'],Q['15003ALL but Waikiki']['F']],[Q['15003Waikiki, Makiki, Manoa']['C'],Q['15003Waikiki, Makiki, Manoa']['F']]])
    else: cv=np.array([[Q['32003Spring Valley']['C'],0],[Q['32003Rest of Clark County']['C'],0]])
    for r in csv.DictReader(open('../dl2/t1532.txt'),delimiter='|'):
        g=r['GEO_ID'][-11:]
        if g[:5]!=fc or g not in G: continue
        w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0)
        if w<=0: continue
        x,y,R=G[g]; R=min(R,1.5); p=PU[g]; z=(0 if p!=304 else 1) if st=='15' else (0 if p in(410,411) else 1)
        for u,v in [(0,0)]+[(q*np.cos(a),q*np.sin(a)) for q,n in((.5,6),(.87,12)) for a in np.arange(n)*2*np.pi/n]: P.append((x+R*u,y+R*v,w/19,z))
    return KX,cv,np.array(P,float)
def run(a):
    st,n,seed=a; KX,cv,P=load(st); X,Y,W,zn=P.T; r=np.random.default_rng(seed); d=abs(cv[0]-cv[1]).sum()
    g=W*d*np.where(zn==0,1,-1); k=np.flatnonzero(zn==0); q=np.zeros((n,3))
    val=lambda c:g[np.hypot(X-c[0],Y-c[1])<=c[2]].sum()-2*c[2]
    for i in range(n): c=r.choice(k,p=W[k]/W[k].sum()); q[i]=X[c],Y[c],.1
    v=[val(c) for c in q]; best=(-1e9,q.copy()); N=12000
    for s in range(N):
        T=max(0,1-s/9000); i=r.integers(n); c=q[i]+r.normal(0,[1,1,.7])*r.choice([1.5,.4,.1])*(T+.1); c[2]=np.clip(c[2],.1,12)
        if any(j!=i and c[2]+q[j,2]+.05>math.hypot(c[0]-q[j,0],c[1]-q[j,1]) for j in range(n)): continue
        nv=val(c); e=nv-v[i]
        if e>0 or r.random()<np.exp(e/(60*T+.5)): q[i]=c; v[i]=nv
        if sum(v)>best[0]: best=(sum(v),q.copy())
    return st,n,*best
if __name__=='__main__':
    jobs=[(st,n,s) for st,ns in(('15',(3,4,5,6)),('32',(1,2,3))) for n in ns for s in range(5)]
    with ProcessPoolExecutor(6) as e: R=list(e.map(run,jobs))
    for st,n in sorted({(r[0],r[1]) for r in R}):
        b=max((r for r in R if r[:2]==(st,n)),key=lambda r:r[2]); KX,cv,P=load(st); X,Y,W,zn=P.T
        L=[(float(round(x/KX,3)),float(round(y/KY,3)),math.floor(k*100)/100) for x,y,k in b[3].tolist()]; I=np.zeros(len(X)); 
        for x,y,k in L: I+=np.hypot(X-x*KX,Y-y*KY)<=k
        print(st,n,round(b[2]),'double',int((I>1).sum()),'target %d in %.2f'%(W[zn==0].sum(),W[(zn==0)&(I>0)].sum()/W[zn==0].sum()),'base %d wrongly in %.2f'%(W[zn==1].sum(),W[(zn==1)&(I>0)].sum()/W[zn==1].sum()),L)
