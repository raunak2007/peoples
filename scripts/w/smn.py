import bay as B,numpy as np
from concurrent.futures import ProcessPoolExecutor
f='06081'
# circle must stay south of the SF line (lat 37.708) for lon east of the coast
def run(a):
    tz,lim,seed=a; tz=np.array(tz); r=np.random.default_rng(seed); st={0:(-122.443,37.655,5),1:(-122.371,37.573,5)}
    cur=np.array([(st[z][0]*B.KX,st[z][1]*B.KY,st[z][2]-(1.5 if (tz==z).sum()>1 else 0)) for z in tz])+r.normal(0,1.2,(len(tz),3))
    def g(q): s,o,I,v=B.sc(f,q,tz); p=np.maximum(q[:,1]+q[:,2]-lim*B.KY,0).sum(); return s+4000*p,o+p
    cur[:,2]=np.clip(cur[:,2],1,9); s,o=g(cur); best=(1e9,cur); N=9000
    for t in range(N):
        T=1-t/N; q=cur.copy(); i=r.integers(len(tz)); q[i]+=r.normal(0,[1,1,.6])*(T+.04); q[i,2]=np.clip(q[i,2],1,10); n,o=g(q)
        if n<s or r.random()<np.exp((s-n)/(100*T+1)): cur,s=q,n
        if o==0 and n<best[0]: best=(n,q.copy())
    return tuple(tz),lim,*best
if __name__=='__main__':
    X,Y,W,zn,*_,gs=B.load(f); k=(zn==0)&(Y/B.KY>37.69); print('northern tracts',sorted([(float(round(y/B.KY,4)),float(round(x/B.KX,3)),int(w)) for x,y,w in zip(X[k],Y[k],W[k])],reverse=True)[:9])
    cf=[(c,l) for c in((0,1),(0,0,1),(0,0,0,1)) for l in(37.708,37.7095)]
    with ProcessPoolExecutor(6) as e: R=list(e.map(run,[(*c,s) for c in cf for s in range(8)]))
    for c,l in cf:
        b=min((r for r in R if r[:2]==(c,l)),key=lambda r:r[2]); tz=np.array(c); q=b[3]; q=np.c_[np.round(q[:,0]/B.KX,3)*B.KX,np.round(q[:,1]/B.KY,3)*B.KY,np.floor(q[:,2]*10)/10]; s,o,I,sv=B.sc(f,q,tz); _,_,W,zn,tr,_,_=B.D[f]; m=zn<9
        print(c,l,'err %.4f'%np.average(abs(sv-tr)[m],weights=W[m]),'own',[float(round(W[(zn==z)&I[:,tz==z].any(1)].sum()/W[zn==z].sum(),3)) for z in(0,1)],'county %.3f'%np.average(sv[m],weights=W[m]),'gapviol %.2f'%o,[(int(z),float(round(x/B.KX,3)),float(round(y/B.KY,3)),float(round(r,1)),'top %.4f'%((y+r)/B.KY)) for z,(x,y,r) in zip(tz,q)])
