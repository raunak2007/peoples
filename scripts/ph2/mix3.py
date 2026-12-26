import sys,json,numpy as np
from collections import Counter,defaultdict
from scipy.optimize import nnls
from mix import K,D,cen,cnt,BAD
GR={'ILOCOS':0,'PANGASINAN':0,'CLUZON':1,'STAGALOG':2,'BICOL':2,'WVIS':3,'CEVIS':3}; GN=['N Luzon','C Luzon','S Luzon','Visayas']; G=4
BAD2=set('YAMAMOTO ENDO AMANO OSHITA MITRA RANA RAVAL BABAR BASIT GANTI AGRA SAGA USMAN ALAM DAVE THONG SUEN YONG CHING SHAH PATEL MEHTA AHMAD'.split())
def okset(th): return {n for n,c in cnt.items() if c>=2 and n in cen and cen[n][0]>=th and len(n)>3 and n not in BAD and n not in BAD2 and cen[n][2]/cnt[n]<280}
OK=okset(55)
def use(o): global OK; OK=o
def names(rows,first=False):
    out=[[] for _ in range(G)]
    for r,p,m,v in rows:
        for s,_,mo in v:
            out[GR[r]].append(K(s))
            if mo and not first: out[GR[r]].append(K(mo))
    return out
def post(rows,a):
    N=[Counter(x) for x in names(rows)]; T=np.array([sum(c.values()) for c in N]); A={}
    for n in OK:
        k=np.array([c[n] for c in N],float)
        if k.sum()<1: continue
        f=k/T; f=f+a*f.mean()/max(k.sum(),1)+1e-9; A[n]=f/f.sum()
    return A
def feat(c,A):   # soft counts per group for a Counter of surnames
    v=np.zeros(G); n=0
    for s,k in c.items():
        if s in A: v+=k*A[s]; n+=k
    return v,n
def conf(rows,A):  # soft counts per 1 person of each true group (captures retention too)
    M=[]
    for x in names(rows,True): v,n=feat(Counter(x),A); M.append(v/len(x))
    return np.array(M).T
def solve(v,M): 
    x,_=nnls(M/M.mean(),v/v.sum()); return 100*x/x.sum()
def model(rows,a,rng,K_=5):
    o=rng.permutation(len(rows)); F=np.array_split(o,K_); Ms=[]
    for f in F:
        s=set(f); Ms.append(conf([rows[i] for i in f],post([rows[i] for i in range(len(rows)) if i not in s],a)))
    return post(rows,a),np.mean(Ms,0)
if __name__=='__main__':
    r=np.random.default_rng(2)
    TR=[[50,20,18,12],[15,35,30,20],[10,20,30,40],[30,25,25,20]]
    for th in (int(sys.argv[1]),):
        use(okset(th))
        for a in (1,4):
            pure=np.zeros((G,G)); E={300:[],1000:[]}
            for rep in range(6):
                o=r.permutation(len(D)); A,M=model([D[i] for i in o[:900]],a,r); te=names([D[i] for i in o[900:]],True)
                for g in range(G): pure[g]+=solve(feat(Counter(te[g]),A)[0],M)/6
                for n in E:
                    for t in TR:
                        for _ in range(8):
                            k=r.multinomial(n,np.array(t)/100); x=[y for g in range(G) for y in r.choice([q for q in te[g] if q in A],k[g])] ; 
                            # n recognised names; truth in recognised terms -> convert to people
                            ret=np.array([np.mean([q in A for q in te[g]]) for g in range(G)]); tru=k/ret; tru=100*tru/tru.sum()
                            E[n].append(solve(feat(Counter(x),A)[0],M)-tru)
            print('th',th,'a',a,'names',len(OK),'cond %.1f'%np.linalg.cond(M),'pure',pure.round().astype(int).tolist()); 
            for n in E: e=np.array(E[n]); print('   n',n,'bias',e.mean(0).round(1),'rmse',((e**2).mean(0)**.5).round(1))
