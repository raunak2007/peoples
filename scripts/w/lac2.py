import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import lacm as L, numpy as np, sys
from concurrent.futures import ProcessPoolExecutor
A=[(0,-118.236,34.076,4.7),(1,-118.126,34.059,5.0),(1,-118.024,34.064,3.7),(1,-117.928,34.05,4.7),(2,-118.056,34.141,4.4),(2,-118.168,34.152,5.5)]
cf={'6a':A,'6b':[(0,-118.236,34.071,4.8),(1,-118.112,34.049,6.4),(1,-117.962,34.068,6.9),(2,-118.168,34.152,5.5),(2,-118.056,34.141,4.4),(1,-117.9,34.14,2)],
'5':[(0,-118.236,34.076,4.8),(1,-118.112,34.045,6.4),(1,-117.96,34.07,6.9),(2,-118.168,34.152,5.5),(2,-118.056,34.141,4.4)],
'7':A+[(1,-117.9,34.11,2)]}
def run(a):
    k,seed=a; tz=np.array([c[0] for c in cf[k]]); r=np.random.default_rng(seed)
    cur=np.array([(x*L.KX,y*L.KY,d) for _,x,y,d in cf[k]])+r.normal(0,.4,(len(tz),3)); s,o,*_=L.sc(cur,tz); best=(1e9,cur)
    N=9000
    for t in range(N):
        T0=1-t/N; q=cur.copy(); i=r.integers(len(tz)); q[i]+=r.normal(0,[.8,.8,.5])*(T0+.05); q[i,2]=np.clip(q[i,2],1.5,12); n,o,*_=L.sc(q,tz)
        if n<s or r.random()<np.exp((s-n)/(60*T0+1)): cur,s=q,n
        if o==0 and n<best[0]: best=(n,q.copy())
    return k,*best
if __name__=='__main__':
    with ProcessPoolExecutor(6) as e: R=list(e.map(run,[(k,s) for k in cf for s in range(8)]))
    for k in cf:
        rs=sorted((r for r in R if r[0]==k),key=lambda r:r[1]); q=rs[0][2]; tz=np.array([c[0] for c in cf[k]])
        q=np.c_[np.round(q[:,0]/L.KX,3)*L.KX,np.round(q[:,1]/L.KY,3)*L.KY,np.round(q[:,2],1)]; s,o,I,sv=L.sc(q,tz); W,zn,tr=L.W,L.zn,L.tr; m=zn<9
        g=min(np.hypot(*(q[i,:2]-q[j,:2]))-q[i,2]-q[j,2] for i in range(len(q)) for j in range(i))
        print(k,[round(r[1]) for r in rs[:4]],'gap %.2f'%g,'err %.4f'%np.average(abs(sv-tr)[m],weights=W[m]),'raised outside',int(W[(zn==9)&I.any(1)].sum()),'own',[float(round(W[(zn==z)&I[:,tz==z].any(1)].sum()/W[zn==z].sum(),3)) for z in(0,1,2)],'wrong circle',[float(round(W[(zn==z)&I[:,tz!=z].any(1)].sum()/W[zn==z].sum(),3)) for z in(0,1,2,3)],'mean %.3f vs %.3f'%(np.average(sv[m],weights=W[m]),np.average(tr[m],weights=W[m])),'area means',[float(round(np.average(sv[zn==z],weights=W[zn==z]),3)) for z in range(4)])
        print('  ',[(int(z),float(round(a/L.KX,3)),float(round(b/L.KY,3)),float(round(c,1))) for z,(a,b,c) in zip(tz,q)])
