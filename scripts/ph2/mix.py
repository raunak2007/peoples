import json,zipfile,csv,io,re,numpy as np
from collections import Counter,defaultdict
num=lambda s: float(s) if s not in('(S)','') else 0.
cen={r['name']:(num(r['pctapi']),num(r['pcthispanic']),float(r['count'])) for r in csv.DictReader(open('../sn/s.csv',encoding='latin1'))}
K=lambda s:re.sub('[^A-Z]','',s.upper().replace('Ñ','N'))
D=json.load(open('el2.json')); R=['ILOCOS','PANGASINAN','CLUZON','STAGALOG','BICOL','WVIS','CEVIS']; G=len(R)
BAD=set('LEE LIM TAN CHAN CHUA ONG ANG KHO SY GO CO UY YU YAP DY TIU TEE LAO LAM CHU CHENG WONG WANG CHEN LIN LI HO NG KIM PARK CHOI SONG YANG KONG KHAN ALI SINGH TAM DANG LY NGO TO TRAN HUANG LIU WU TANG SIA QUE LUU MAI CAO DAO DO LE HA VO VU BUI PHAN DINH DOAN TA LA AN BAN MA MAK KOH TEO SEE SIU KING YOUNG TING TIONG COO KAM PAK OH AHMED HUSSAIN HASSAN'.split())
cnt=Counter(); 
for r,p,m,v in D:
    for s,g,mo in v:
        cnt[K(s)]+=1
        if mo: cnt[K(mo)]+=1
OK={n for n,c in cnt.items() if c>=3 and n in cen and cen[n][0]>=55 and len(n)>3 and n not in BAD}
def table(rows):
    A=defaultdict(lambda:np.zeros(G)); T=np.zeros(G)
    for r,p,m,v in rows:
        g=R.index(r); w=1/len(v)**.3
        for s,_,mo in v:
            for n in (K(s),K(mo) if mo else None):
                if not n: continue
                T[g]+=1
                if n in OK: A[n][g]+=1
    names=sorted(A); M=np.array([A[n] for n in names]); 
    base=M.sum(1)/T.sum()                      # overall frequency
    a=1500.                                    # prior strength in names per region
    P=(M+a*base[:,None])/(T+a)
    return {n:i for i,n in enumerate(names)},P
def em(c,P,it=400):
    x=np.full(G,1/G); ret=P.sum(0)
    for _ in range(it):
        q=P*x; q/=q.sum(1,keepdims=True); e=(c[:,None]*q).sum(0)+.5; x=e/ret; x/=x.sum()
    return 100*x
def fit(C,ix,P,B=60,seed=0):
    ns=[n for n in C if n in ix]; c=np.array([C[n] for n in ns],float); Q=P[[ix[n] for n in ns]]; r=np.random.default_rng(seed); N=int(c.sum())
    b=np.array([em(r.multinomial(N,c/c.sum()).astype(float),Q,200) for _ in range(B)]); return N,em(c,Q),np.percentile(b,10,0),np.percentile(b,90,0)
if __name__=='__main__':
    print('usable names',len(OK))
    r=np.random.default_rng(1); o=r.permutation(len(D)); A=[D[i] for i in o[::2]]; B=[D[i] for i in o[1::2]]
    ix,P=table(A); print('retention',dict(zip(R,(100*P.sum(0)).round())))
    by=[[K(s) for x in B if x[0]==g for s,_,_ in x[3]] for g in R]
    print('HELD-OUT TOWNS pure region -> est'); 
    for g in range(G): print(R[g],fit(Counter(by[g]),ix,P,2)[1].round().astype(int))
    tr=[[25,10,20,25,3,7,10],[10,8,35,35,2,4,6],[50,10,15,12,2,5,6]]
    for n in (300,1000):
        E=[]
        for t in range(25):
            s=np.array(tr[t%3])/100; k=r.multinomial(n/ .5,s) if 0 else r.multinomial(int(n*2),s)
            C=Counter(x for g in range(G) for x in r.choice(by[g],k[g])); e=fit(C,ix,P,1)[1]; E.append(e-100*s)
        E=np.array(E); print('mix n~',n,'bias',E.mean(0).round(1),'rmse',(E**2).mean(0).__pow__(.5).round(1))
