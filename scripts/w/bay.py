import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import csv,json,numpy as np
from concurrent.futures import ProcessPoolExecutor
KY=110.57; KX=111.32*np.cos(np.radians(37.45)); AR,SHR=json.load(open('bays.json'))
G={}
for l in open('../dl2/tr.zip'):
    a=[x.strip() for x in l.split('\t')]
    if a[0]=='CA': G[a[1]]=(float(a[-1]),float(a[-2]))
PU={r['STATEFP']+r['COUNTYFP']+r['TRACTCE']:int(r['PUMA5CE']) for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig')) if r['STATEFP']=='06'}
cs={r['fips']:float(r['share']) for r in csv.DictReader(open('~/oss/peoples/scripts/cantonese_pums_2020_2024.csv'))}
AL={**{p:.764 for p in(111,112,113,114,115,116,122,123)},**{p:.325 for p in(117,118,121)},119:.404,120:.404,101:.208}
FX=np.array([[-122.242,37.787,7.5],[-122.079,37.692,9.6],[-122.007,37.516,10.3],[-121.818,37.654,11.5]])*[KX,KY,1]
def load(f):
    T=[];gs=[]
    for fn in('tb','sc'):
        for r in csv.DictReader(open(f'../dl2/{fn}.txt'),delimiter='|'):
            g=r['GEO_ID'][-11:]; w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0); c=g[:5]
            if g in G and w>0:
                z=next(i for i,p in enumerate(AR[f]) if PU[g] in p) if c==f else 9
                t=SHR[f][z] if z<9 else np.mean(SHR[c]) if c in SHR else AL.get(PU[g],cs['06001']) if c=='06001' else cs.get(c,cs[''])
                T.append((G[g][0]*KX,G[g][1]*KY,w,z,t)); gs.append(g)
    T=np.array(T); T5=T[:,3].astype(int); return T[:,0],T[:,1],T[:,2],T5,T[:,4],np.where(T5==9,T[:,4],SHR[f][2]),gs
D={}
def sc(f,q,tz):
    X,Y,W,zn,tr,bs,_=D.setdefault(f,None) or D.__setitem__(f,load(f)) or D[f]
    S=np.array(SHR[f]); a=(S[tz]-S[2])/(1-S[2]); n=len(q); al=np.vstack([q,FX])
    o=sum(max(0,q[i,2]+al[j,2]+.5-np.hypot(*(q[i,:2]-al[j,:2]))) for i in range(n) for j in range(len(al)) if j<i or j>=n)
    I=np.hypot(X[:,None]-q[:,0],Y[:,None]-q[:,1])<=q[:,2]; s=1-(1-bs)*np.prod(1-a*I,1)
    return (W*abs(s-tr)).sum()+3000*o+15*q[:,2].sum(),o,I,s
def run(a):
    f,tz,seed=a; tz=np.array(tz); r=np.random.default_rng(seed); q=[]; sc(f,np.zeros((1,3)),np.array([0])); X,Y,W,zn=D[f][:4]
    for z in tz: k=np.flatnonzero(zn==z); c=r.choice(k,p=W[k]/W[k].sum()); q.append([X[c],Y[c],r.uniform(1.5,3)])
    cur=np.array(q); s,o,*_=sc(f,cur,tz); best=(1e9,cur); N=10000
    for t in range(N):
        T0=1-t/N; q=cur.copy(); i=r.integers(len(tz)); q[i]+=r.normal(0,[1.3,1.3,.7])*(T0+.04); q[i,2]=np.clip(q[i,2],1.2,14); n,o,*_=sc(f,q,tz)
        if n<s or r.random()<np.exp((s-n)/(120*T0+1)): cur,s=q,n
        if o==0 and n<best[0]: best=(n,q.copy())
    return f,tuple(tz),*best
if __name__=='__main__':
    cf=[('06081',c) for c in((0,1),(0,0,1),(0,0,1,1))]+[('06085',c) for c in((0,1),(0,0,1),(0,0,1,1),(0,0,0,1,1),(0,0,0,1,1,1))]
    with ProcessPoolExecutor(6) as e: R=list(e.map(run,[(*c,s) for c in cf for s in range(8)]))
    for f,c in cf:
        b=min((r for r in R if r[:2]==(f,c)),key=lambda r:r[2]); tz=np.array(c); q=b[3]; q=np.c_[np.round(q[:,0]/KX,3)*KX,np.round(q[:,1]/KY,3)*KY,np.round(q[:,2],1)]; s,o,I,sv=sc(f,q,tz); X,Y,W,zn,tr,bs,gs=D[f]; m=zn<9
        av=lambda v,k:float(round(np.average(v[k],weights=W[k]),3)); fr=lambda k,h:float(round(W[k&h].sum()/W[k].sum(),2)); out=(zn==9)&I.any(1); C=np.array([g[:5] for g in gs])
        print(f,c,'ov %.2f'%o,'err %.4f was %.4f'%(np.average(abs(sv-tr)[m],weights=W[m]),np.average(abs(av(tr,m)-tr)[m],weights=W[m])),'outside',{k:int(W[out&(C==k)].sum()) for k in sorted(set(C[out]))},'own',[fr(zn==z,I[:,tz==z].any(1)) for z in(0,1)],'other',[fr(zn==z,I[:,tz!=z].any(1)) for z in(0,1,2)],'map',[av(sv,zn==z) for z in range(3)],'county',av(sv,m),av(tr,m))
        print('   ',[(int(z),float(round(x/KX,3)),float(round(y/KY,3)),float(round(k,1))) for z,(x,y,k) in zip(tz,q)])
