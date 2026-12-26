import re,io,contextlib
src=open('a.py').read()
import json,numpy as np,pandas as pd,glob
d=pd.concat([pd.read_pickle(f) for f in glob.glob('../inc/al/*.pkl')],ignore_index=True)
d['p']=d.WGTP*d.NP; B=d.LANP==1380
T=d.groupby('k').p.sum()
def sh(m): return (100*d[m].groupby('k').p.sum().reindex(T.index).fillna(0)/T)
X={'all Bengali':sh(B),'Bangladesh-born':sh(B&(d.POBP==202)),'India-born':sh(B&(d.POBP==210))}
A,rest=src.split("R=[]\n")
exec(A.replace("A='''","AR='''"))
# area rows
O=['GD/HK','Fujian','Shanghai','North','Inland'];rows=[]
for l in AR:
    n,p,s,m=l.split('|'); ks=[k for k in P if k[:5]=='06085' and k!='0608507'] if p=='SCC' else sorted({k for q in p.split() for k in c(q+'$')})
    ks=[k for k in ks if int(k) in T.index]
    if not ks: print('none',n);continue
    w=np.array([P[k][1] for k in ks],float);s=np.array(s.split(),float)
    rows.append((n,m,w.sum(),s/s.sum(),*[(w*x.loc[[int(k) for k in ks]].to_numpy()).sum()/w.sum() for x in X.values()]))
W=np.array([r[2] for r in rows]);S=np.array([r[3] for r in rows]);M=np.array([r[1] for r in rows])
g=np.random.default_rng(1);ms=np.unique(M)
for j,xn in enumerate(X):
    I=np.array([r[4+j] for r in rows]); e=lambda m,S=S:((W[m,None]*S[m]*I[m,None]).sum(0)/(W[m,None]*S[m]).sum(0))
    al=np.ones(len(W),bool); print('\n',xn,O,e(al).round(2),'noNY',e(M!='NY').round(2),'NY',e(M=='NY').round(2),'Bay',e(M=='Bay').round(2))
    D=[]
    for _ in range(1000):
        N=S*np.exp(g.normal(0,.35,S.shape));N/=N.sum(1,keepdims=True);D.append(e(al,N))
    D=np.array(D);print(' 90%',np.percentile(D,[5,95],axis=0).round(2).tolist(),'top',np.bincount(D.argmax(1),minlength=5)/1000)
    for r in sorted(rows,key=lambda r:-r[4+j])[:9]:print('  ',r[0],int(r[2]),round(r[4+j],2),(100*r[3]).round())
# direct census by language/birthplace of Chinese households at PUMA level
ch=d.RAC2P19.isin([43,44])|d.RAC2P24.isin([4000,4005])
L={int(a):b for a,b in json.load(open('../inc/lab.json'))['LANP'].items()}
print(d[ch].groupby('LANP').agg(n=('p','size'),p=('p','sum')).assign(l=lambda q:[L.get(int(i),'eng') for i in q.index]).sort_values('p',ascending=False).head(12))
ny=(d.k//100000==36)
G={'mainland':d.POBP==207,'HK':d.POBP==209,'Taiwan':d.POBP==240,'US-born':d.POBP<60,'Cantonese':d.LANP==2050,'Mandarin':d.LANP==2000,'mainl Mandarin':(d.LANP==2000)&(d.POBP==207),'mainl Cantonese':(d.LANP==2050)&(d.POBP==207),'Chinese nfs':d.LANP==1970,'MinNan':d.LANP==2030}
for o in sorted(L):
    if re.search('Chinese|Fuzh|Min |Wu|Shang|Hakka|Foochow',L[o]): G[f'{o} {L[o]}']=d.LANP==o
for n,m in G.items():
    q=d[ch&m]
    if len(q)<30: continue
    f=lambda q,x:(q.p*q.k.map(x)).sum()/q.p.sum()
    z=ny[q.index]; print(f'{n:<28} n={len(q)}',*[f'{f(q,x):.2f}' for x in X.values()],'| noNY',*[f'{f(q[~z],x):.2f}' for x in X.values()],'| NY',f'{f(q[z],X["all Bengali"]):.2f}','%in NY',round(100*q[z].p.sum()/q.p.sum()))
nb=pd.DataFrame(X); nb['cn']=(100*d[ch].groupby('k').p.sum()/T); nb['cnN']=d[ch].groupby('k').p.sum(); nb['nm']=[P.get(str(k).zfill(7),['?'])[0] for k in nb.index]
print(nb.sort_values('all Bengali',ascending=False).head(25).round(1).to_string())
