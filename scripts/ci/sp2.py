NN='''Q Flushing|3604407|20 55 5 18 2|NY
Q Ridgewood|3604405|28 54 0 17 1|NY
Q Elmhurst/Corona|3604404|39 45 0 14 1|NY
Q Jackson Hts|3604403|43 41 0 9 7|NY
Q Fresh Meadows/Briarwood|3604408|36 36 6 20 2|NY
Q Bayside|3604411|36 36 6 15 7|NY
Q Woodside/LIC/Astoria|3604401 3604402|36 20 13 16 15|NY
Q Forest Hills|3604406|34 19 17 10 20|NY
Q Richmond Hill/Ozone Pk/Jamaica|3604409 3604410 3604412 3604413 3604414|66 22 0 8 4|NY
B Sunset Pk/Borough Pk|3604307 3604312|25 67 0 7 1|NY
B Bay Ridge|3604310|59 37 0 4 0|NY
B Sheepshead/Flatbush|3604313 3604314 3604315 3604317 3604318|76 16 0 8 0|NY
B Bensonhurst|3604311|87 10 0 3 0|NY
B north|3604301 3604302 3604303 3604304 3604305 3604306 3604308 3604309 3604316|52 6 13 19 10|NY'''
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
AR=[l for l in AR if l[:7] not in('Queens|','Brookly')]+NN.split('\n')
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
    for r in sorted(rows,key=lambda r:-r[4+j])[:16]:print('  ',r[0],int(r[2]),round(r[4+j],2),(100*r[3]).round())

x=np.array([r[4] for r in rows])
for t in(1,2,3): print('live where >=%d%% Bengali'%t,(100*(W[:,None]*S*(x>=t)[:,None]).sum(0)/(W[:,None]*S).sum(0)).round(1))
hi=x>=3; print('mix in >=3%',(W[hi,None]*S[hi]).sum(0)/W[hi].sum(),W[hi].sum())
print('without Sunset/BP', e(np.array([r[0][:8]!='B Sunset' for r in rows])))
I=x; print('no Sunset all',((W[:,None]*S*I[:,None])[[r[0][:8]!='B Sunset' for r in rows]].sum(0)/(W[:,None]*S)[[r[0][:8]!='B Sunset' for r in rows]].sum(0)).round(2))
ch=d.RAC2P19.isin([43,44])|d.RAC2P24.isin([4000,4005])
sm=d.p.where(1>0); print('Bengali pct US',100*d.p[B].sum()/d.p.sum(),'Chinese householder speaking Bengali',(ch&B).sum())
