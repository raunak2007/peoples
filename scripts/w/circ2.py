from circ import *
tz=np.array([0,0,1,2]); kx=111.32*np.cos(np.radians(37.7))
S0=np.array([[-122.245*kx,37.783*110.57,7.5],[-122.083*kx,37.686*110.57,8.5],[-122.009*kx,37.521*110.57,9.5],[-121.85*kx,37.67*110.57,9]])
V=np.array([np.where(zn==z,W,-np.where(zn==9,1.5,1.)*W) for z in tz])
def sc(q):
    o=sum(max(0,q[i,2]+q[j,2]+.6-np.hypot(*(q[i,:2]-q[j,:2]))) for i in range(4) for j in range(i))
    D=np.hypot(X[:,None]-q[:,0],Yk[:,None]-q[:,1]); I=D<=q[:,2]
    near=(D<=q[:,2]+.4)&~I
    return sum((V[k]*I[:,k]).sum()+.5*np.minimum(V[k]*near[:,k],0).sum() for k in range(4))-3000*o-25*q[:,2].sum(),o,I
def run(seed):
    r=np.random.default_rng(seed); cur=S0+r.normal(0,1,(4,3)); s,o,_=sc(cur); best=(-1e9,cur)
    for t in range(25000):
        T0=1-t/25000; q=cur.copy(); i=r.integers(4); q[i]+=r.normal(0,[1,1,.7])*(T0+.04); q[i,2]=np.clip(q[i,2],2,14); n,o,_=sc(q)
        if n>s or r.random()<np.exp((n-s)/(500*T0+1)): cur,s=q,n
        if o==0 and n>best[0]: best=(n,q.copy())
    return best
if __name__=='__main__':
    with ProcessPoolExecutor(8) as e: b=max(e.map(run,range(16)),key=lambda x:x[0])
    q=b[1]; R=[(round(a/kx,3),round(c/110.57,3),round(d,1)) for a,c,d in q]; print(R)
    q=np.array([[a*kx,c*110.57,d] for a,c,d in R]); s,o,I=sc(q); print('score',round(b[0]),round(s),'overlap',o)
    for i in range(4): print(i,{z:int(W[I[:,i]&(zn==z)].sum()) for z in(0,1,2,3,9)})
    for z in(0,1,2,3): print('zone',z,'in own %.3f'%(W[(zn==z)&I[:,tz==z].any(1)].sum()/W[zn==z].sum()) if z<3 else 'berk in circles %d'%W[(zn==3)&I.any(1)].sum())
    print('gaps',[round(np.hypot(*(q[i,:2]-q[j,:2]))-q[i,2]-q[j,2],2) for i in range(4) for j in range(i)])
