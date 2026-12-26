# mainland-born households: income by area vs my estimated origin mix
import re,sys,io,glob,numpy as np,pandas as pd,contextlib,os
os.chdir('../ci'); src=open('a.py').read().split("\nprint(len(R)")[0].split('\nR=[]')[0]
exec(src); os.chdir('../inc')
d=pd.concat([pd.read_pickle(f) for f in glob.glob('st/??.pkl')],ignore_index=True)
d['inc']=d.HINCP*d.ADJINC/1e6; d['k']=d.STATE.astype(int).astype(str).str.zfill(2)+d.PUMA.astype(int).astype(str).str.zfill(5)
ar={};sh={};mt={}
for i,l in enumerate(A):
    n,p,s,m=l.split('|'); ks=[k for k in P if k[:5]=='06085' and k!='0608507'] if p=='SCC' else sorted({k for q in p.split() for k in c(q+'$')}); s=np.array(s.split(),float); sh[i]=s/s.sum(); mt[i]=m
    for k in ks: ar[k]=i
d['a']=d.k.map(ar); print(d.k.isin(P).mean())
d=d[(d.POBP==207)&d.a.notna()&d.RAC2P19.isin([-9,43,44])]; d['a']=d.a.astype(int)
def wm(x,w,q=.5): o=np.argsort(x); c=w[o].cumsum(); return x[o][np.searchsorted(c,c[-1]*q)]
x=d.inc.to_numpy();w=d.WGTP.to_numpy(float);a=d.a.to_numpy();S=np.array([sh[i] for i in a]); r=(d.inc/d.pmed).to_numpy(); M=np.array([mt[i] for i in a])
O=['GD','FJ','SH','North','Inland']; print('mainland hh',len(d),'median',wm(x,w)); print('ecological: median income of mainland-born households weighted by area origin share'); print({n:round(wm(x,w*S[:,j])) for j,n in enumerate(O)})
ids=sorted(set(a)); Y=np.array([wm(x[a==i],w[a==i]) for i in ids]); N=np.array([w[a==i].sum() for i in ids]); X=np.array([sh[i] for i in ids]); MM=np.array([mt[i] for i in ids]); n=np.array([(a==i).sum() for i in ids])
f=lambda q:np.linalg.lstsq((X[q].T*np.sqrt(N[q])).T,Y[q]*np.sqrt(N[q]),rcond=None)[0]
print('regression implied',dict(zip(O,f(np.arange(len(ids))).round(-3))))
g=np.random.default_rng(0); u=np.unique(MM); B=np.array([f(np.concatenate([np.where(MM==z)[0] for z in g.choice(u,len(u))])) for _ in range(800)]); print('90%',np.percentile(B,[5,95],axis=0).round(-3))
for t in('Bay','NY','LA','Bos','Sea'):
    print(t,[(A[i].split('|')[0],int(Y[j]),int(n[j])) for j,i in enumerate(ids) if mt[i]==t])
