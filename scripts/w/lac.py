import csv,json,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
KY=110.57; KX=111.32*np.cos(np.radians(34.05))
ZP=[(3744,3735,3734),(3737,3736,3738,3710,3715,3716,3740),(3717,3718,3709)]
SH=np.array(json.load(open('las.json')))   # A,B,C,base
G={}
for l in open('../dl2/tr.zip'):
    a=[x.strip() for x in l.split('\t')]
    if a[0]=='CA': G[a[1]]=(float(a[-1]),float(a[-2]))
PU={r['STATEFP']+r['COUNTYFP']+r['TRACTCE']:int(r['PUMA5CE']) for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig')) if r['STATEFP']=='06'}
CB={'06059':float(sys.argv[2]) if 0 else None}
sh={r['fips']:float(r['share']) for r in csv.DictReader(open('~/oss/peoples/scripts/cantonese_pums_2020_2024.csv'))}
T=[]
for f in('la','lan'):
    for r in csv.DictReader(open(f'../dl2/{f}.txt'),delimiter='|'):
        g=r['GEO_ID'][-11:]; w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0)
        if g in G and w>0:
            z=next((i for i,p in enumerate(ZP) if PU[g] in p),3) if g[:5]=='06037' else 9
            T.append((*G[g],w,z,SH[z] if z<9 else sh.get(g[:5],sh[''])))
T=np.array(T); X=T[:,0]*KX; Y=T[:,1]*KY; W=T[:,2]; zn=T[:,3].astype(int); tr=T[:,4]; bs=np.where(zn==9,tr,SH[3])
def sc(q,tz):
    a=(SH[tz]-SH[3])/(1-SH[3]); n=len(q)
    o=sum(max(0,q[i,2]+q[j,2]+.5-np.hypot(*(q[i,:2]-q[j,:2]))) for i in range(n) for j in range(i))
    D=np.hypot(X[:,None]-q[:,0],Y[:,None]-q[:,1])-q[:,2]
    s=1-(1-bs)*np.prod(1-a*(D<=0),1)
    return (W*abs(s-tr)).sum()+3000*o+15*q[:,2].sum(),o,D<=0,s
def run(a):
    tz,seed=a; tz=np.array(tz); r=np.random.default_rng(seed); q=[]
    for z in tz: k=np.flatnonzero(zn==z); c=r.choice(k,p=W[k]/W[k].sum()); q.append([X[c],Y[c],r.uniform(1.5,4)])
    cur=np.array(q); s,o,*_=sc(cur,tz); best=(1e9,cur)
    for t in range(16000):
        T0=1-t/16000; q=cur.copy(); i=r.integers(len(tz)); q[i]+=r.normal(0,[1.5,1.5,.8])*(T0+.03); q[i,2]=np.clip(q[i,2],1,14); n,o,*_=sc(q,tz)
        if n<s or r.random()<np.exp((s-n)/(150*T0+1)): cur,s=q,n
        if o==0 and n<best[0]: best=(n,q.copy())
    return tuple(tz),*best
if __name__=='__main__':
    print('immigrants by zone',{z:int(W[zn==z].sum()) for z in(0,1,2,3,9)})
    L=zn<9; flat=np.average(tr[L],weights=W[L]); print('one share for the county: mean error %.3f'%(np.average(abs(tr[L]-flat),weights=W[L])))
    cfg=[(0,)*a+(1,)*b+(2,)*c for a,b,c in((1,1,1),(1,2,1),(1,3,1),(1,3,2),(1,4,2),(2,3,2),(2,4,2))]
    with ProcessPoolExecutor(8) as e: R=list(e.map(run,[(c,s) for c in cfg for s in range(16)]))
    for c in cfg:
        b=min((r for r in R if r[0]==c),key=lambda r:r[1]); tz=np.array(c); q=b[2]; q=np.c_[np.round(q[:,0]/KX,3)*KX,np.round(q[:,1]/KY,3)*KY,np.round(q[:,2],1)]
        s,o,I,sv=sc(q,tz); 
        print(c,'overlap',round(o,2),'mean err %.3f'%np.average(abs(sv-tr)[L],weights=W[L]),'outside county raised',int(W[(zn==9)&I.any(1)].sum()),'covered',[round(W[(zn==z)&I[:,tz==z].any(1)].sum()/W[zn==z].sum(),2) for z in(0,1,2)],'base left alone %.2f'%(W[(zn==3)&~I.any(1)].sum()/W[zn==3].sum()),'county mean %.3f true %.3f'%(np.average(sv[L],weights=W[L]),np.average(tr[L],weights=W[L])))
        print('   ',[(int(z),round(a/KX,3),round(b_/KY,3),round(k,1)) for z,(a,b_,k) in zip(tz,q)])
