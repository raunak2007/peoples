import json,zipfile,sys,numpy as np
from collections import defaultdict
from scipy.optimize import nnls
z=zipfile.ZipFile('IND2.zip'); FT=[f['properties'] for f in json.loads(z.read(z.namelist()[0]))['features']]
NM={p['GID_2']:(p['NAME_1'],p['NAME_2']) for p in FT}
NCR={'Gurgaon','Faridabad','Ghaziabad','GautamBuddhaNagar'}
def grp(u):
    s,d=NM[u]
    if s=='NCTofDelhi' or s=='Delhi' or d in NCR: return 'Delhi area'
    return {'AndhraPradesh':'Telugu','Telangana':'Telugu','Puducherry':'TamilNadu','Goa':'Maharashtra','DadraandNagarHaveli':'Gujarat','DamanandDiu':'Gujarat','Lakshadweep':'Kerala','Chandigarh':'Punjab','JammuandKashmir':'J&K','Ladakh':'J&K'}.get(s,s if s not in('Assam','Meghalaya','Manipur','Mizoram','Nagaland','Tripura','Sikkim','ArunachalPradesh','AndamanandNicobar') else 'NE')
us=defaultdict(dict); mm=[]
for l in open('in.csv'):
    _,c,u,f,s=l.rstrip().split(',')
    if c=='IN': mm.append((u,f,float(s)))
    else: us[f][u]=float(s)
U=sorted({u for d in us.values() for u in d if u in NM}&{a for a,b,s in mm if a==b}); ix={u:i for i,u in enumerate(U)}; n=len(U)
K=np.zeros((n,n))
for a,b,s in mm:
    if a in ix and b in ix: K[ix[a],ix[b]]=s
Y={k:np.array([d.get(u,0) for u in U]) for k,d in us.items()}
G=sorted({grp(u) for u in U}); g=np.array([G.index(grp(u)) for u in U])
uu=1/np.diag(K); mean=np.mean([y/y.sum() for y in Y.values()],0)
nm=dict((l.split()[1],l.split()[0]) for l in open('pl.txt'))
def build(cap,pw):
    W=np.minimum(uu,np.percentile(uu,99))*mean**pw; C=np.array([(K*(W*(g==i))[:,None]).sum(0)/(W*(g==i)).sum() for i in range(len(G))]).T
    return W,C
def fit(y,W,C,lam,r=None,e=.5):
    w=1/np.maximum(y,np.median(y)*.3)**e*np.sqrt(np.minimum(uu,np.percentile(uu,95))); j=r.integers(0,n,n) if r is not None else slice(None); s=np.median((C*w[:,None]).sum(0))
    D=np.r_[(C*w[:,None])[j],lam*s*np.eye(len(G))]; x,_=nnls(D,np.r_[(y*w)[j],np.zeros(len(G))]); return 100*x/x.sum()
PU=json.load(open('pums.json')); O=['Gujarat','Punjab','Telugu','TamilNadu','Kerala','Karnataka','Maharashtra','WestBengal']
HB=['Delhi area','UttarPradesh','Bihar','Jharkhand','MadhyaPradesh','Chhattisgarh','Rajasthan','Haryana','Uttarakhand','HimachalPradesh']
if __name__=='__main__':
    print(G,n,[ (k) for k in nm.values() if k not in PU])
    for e in (.5,1):
        for pw in (.5,1):
            W,C=build(0,pw)
            for lam in (0,.02,.1):
                A=[];B=[]
                for k,y in Y.items():
                    c=nm[k]
                    if c not in PU or PU[c][0]<100: continue
                    v=np.array(PU[c][1]); v=100*v/v.sum(); x=fit(y,W,C,lam,None,e); A.append([x[G.index(o)] for o in O]+[sum(x[G.index(h)] for h in HB)]); B.append(list(v[:8])+[v[8]+v[9]])
                A,B=np.array(A),np.array(B); print(e,pw,lam,len(A),'corr',[round(np.corrcoef(A[:,i],B[:,i])[0,1],2) for i in range(9)],'mean',A.mean(0).round().astype(int),B.mean(0).round().astype(int),'mae',np.abs(A-B).mean().round(1))
