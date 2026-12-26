import bay as B,numpy as np
from concurrent.futures import ProcessPoolExecutor
A={}
for l in open('../dl2/tr.zip'):
    a=[x.strip() for x in l.split('\t')]
    if a[0]=='CA': A[a[1]]=float(a[2])
U=[(0,0)]+[(r*np.cos(t),r*np.sin(t)) for r,n in((.5,6),(.87,12)) for t in np.arange(n)*2*np.pi/n]
def smear(f):
    X,Y,W,zn,tr,bs,gs=B.load(f); o=[]
    for i,g in enumerate(gs):
        R=min(np.sqrt(A[g]/np.pi)/1000,1.5); p=np.array([(X[i]+R*u,Y[i]+R*v) for u,v in U]); lat=p[:,1]/B.KY
        if g[:5]=='06081': k=lat<37.708
        elif g[:5]=='06075': k=lat>37.708
        else: k=np.ones(len(p),bool)
        if not k.any(): k[0]=True
        o+=[(x,y,W[i]/k.sum(),zn[i],tr[i],bs[i],g) for x,y in p[k]]
    c=list(zip(*o)); return *[np.array(v) for v in c[:3]],np.array(c[3]),np.array(c[4]),np.array(c[5]),list(c[6])
def rep(f,q,tz):
    q=np.array(q,float)*[B.KX,B.KY,1]; tz=np.array(tz); B.D[f]=smear(f); s,o,I,sv=B.sc(f,q,tz); _,_,W,zn,tr,_,gs=B.D[f]; m=zn<9; sf=np.array([g[:5] for g in gs])=='06075'
    own=[float(round(W[(zn==z)&I[:,tz==z].any(1)].sum()/W[zn==z].sum(),3)) for z in(0,1)]
    print(f,'err %.4f'%np.average(abs(sv-tr)[m],weights=W[m]),'own',own,'map',[float(round(np.average(sv[zn==z],weights=W[zn==z]),3)) for z in range(3)],'county %.3f'%np.average(sv[m],weights=W[m]),'SF immigrants raised',int(W[sf&I.any(1)].sum()),'of',int(W[sf].sum()),'gapviol %.2f'%o)
def run(a):
    f,tz,seed,st=a; tz=np.array(tz); r=np.random.default_rng(seed); B.D[f]=smear(f); k=B.D[f][2]>0
    cur=np.array(st)*[B.KX,B.KY,1]+r.normal(0,.5,(len(tz),3)); s,o,*_=B.sc(f,cur,tz); best=(1e9,cur); N=2500
    for t in range(N):
        T=1-t/N; q=cur.copy(); i=r.integers(len(tz)); q[i]+=r.normal(0,[.7,.7,.4])*(T+.04); q[i,2]=np.clip(q[i,2],1.2,12); n,o,*_=B.sc(f,q,tz)
        if n<s or r.random()<np.exp((s-n)/(60*T+1)): cur,s=q,n
        if o==0 and n<best[0]: best=(n,q.copy())
    return best
if __name__=='__main__':
    C={'sm2':('06081',(0,1),[(-122.443,37.658,5.7),(-122.371,37.573,5.2)]),'sm3':('06081',(0,0,1),[(-122.45,37.675,3.8),(-122.42,37.63,2.5),(-122.371,37.573,5)]),
       'sc4':('06085',(0,0,1,1),[(-121.83,37.419,8.2),(-121.766,37.296,5.9),(-121.996,37.369,5.4),(-121.892,37.31,4.6)])}
    for c in('sm2','sc4'): rep(C[c][0],C[c][2],C[c][1])
    with ProcessPoolExecutor(6) as e: F={c:[e.submit(run,(v[0],v[1],s,v[2])) for s in range(6)] for c,v in C.items()}
    for c,v in C.items():
        b=min((x.result() for x in F[c]),key=lambda r:r[0]); q=[(float(round(x/B.KX,3)),float(round(y/B.KY,3)),float(round(r,1))) for x,y,r in b[1]]; print(c,q); rep(v[0],q,v[1])
