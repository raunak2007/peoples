import json,zipfile,csv,numpy as np
from collections import defaultdict
z=zipfile.ZipFile('g_BRA.zip'); A={f['properties']['GID_2']:(f['properties']['NAME_2'],f['properties']['NAME_1']) for f in json.loads(z.read(z.namelist()[0]))['features']}
fb=json.load(open('fb.json')); G={}
for v in json.load(open('../us3/map.json')).values(): G.setdefault(v[0],v)
AA={'09110':'09003','09120':'09001','09170':'09009','09140':'09009','09190':'09001','09180':'09011','09130':'09007'}
K=[];seen=set()
for k in sorted((k for k in fb if k[:3]=='050'),key=lambda k:-fb[k]['Brazil'][0]):
    c=AA.get(k[3:],k[3:])
    if c in G and c not in seen: seen.add(c); K.append((c,fb[k]['Brazil'][0]))
K=K[:36]; gi={G[c][1]:i for i,(c,_) in enumerate(K)}
U={};Y=defaultdict(lambda:np.full(len(K),np.nan))
for a,b,u,f,s in csv.reader(open('s_BR.csv')):
    if f in gi and u in A: Y[u][gi[f]]=float(s)
u=[x for x in Y if not np.isnan(Y[x]).any() and Y[x].min()>0]; X=np.log(np.array([Y[x] for x in u]).T); print(len(Y),len(u))
W=np.sqrt([p for _,p in K]); W/=W.sum(); Z=X-X.mean(1,keepdims=True); Z-=(W[:,None]*Z).sum(0)
st=np.array([A[x][1] for x in u]); S=sorted(set(st)); raw=np.exp(X)
rng=np.random.default_rng(0)
for s in('MinasGerais','Goiás','SãoPaulo','EspíritoSanto','SantaCatarina','Rondônia','Paraná','Bahia','RiodeJaneiro','Pará','Ceará'):
    i=np.flatnonzero(st==s); r=[]
    for _ in range(30): p=rng.permutation(i); r.append(np.corrcoef(Z[:,p[:len(i)//2]].mean(1),Z[:,p[len(i)//2:]].mean(1))[0,1])
    print(s,len(i),'split-half',round(np.mean(r),2))
for j,(c,p) in enumerate(K):
    m={s:np.exp(Z[j,st==s].mean()) for s in S}; t=sorted(m.items(),key=lambda x:-x[1])[:5]; q=np.argsort(-X[j])[:7]; l=np.argsort(-Z[j])[:4]
    print(G[c][2][:18],G[c][3][:8],round(p),'|',' '.join(f'{a} {b:.1f}' for a,b in t),'| raw top',', '.join(f'{A[u[x]][0]}-{A[u[x]][1][:5]}' for x in q),'| lean',', '.join(f'{A[u[x]][0]}-{A[u[x]][1][:5]} {np.exp(Z[j,x]):.0f}' for x in l))
