import sys,types; sys.path.insert(0,'~/oss/peoples')
import numpy as np,pandas as pd,kc3 as F
from affine import Affine
from scipy.spatial import cKDTree
from pipeline import overlay as o
H='eas.han.unspecified'; step=.004; W_,Hh=400,300; x0,y0=-122.85,48.0
t=Affine(step,0,x0,0,-step,y0); idx=np.arange(W_*Hh); lon=x0+(idx%W_+.5)*step; lat=y0-(idx//W_+.5)*step; grid=np.c_[lon*F.KX,lat*F.KY]
gs=[g for g in F.PU if g in F.G]; cty=np.array([g[:5] for g in gs])[cKDTree(np.array([F.G[g][:2] for g in gs])).query(grid)[1]]
cells=types.SimpleNamespace(idx=idx,shape=(Hh,W_),transform=t,pop=np.ones(len(idx)))
inv={'Washington/King':'53033','Washington/Snohomish':'53061'}
o._region_cells=lambda iso,c,names,level=1: np.flatnonzero(np.isin(cty,[inv[n] for n in names if n in inv]))
c=pd.DataFrame(dict(unit_id='u',label=np.arange(len(idx)),group_id=H,count=1000.,basis='x',confidence='x',source_id='x',year=None))
real=o._rows; o._rows=lambda n:[r for r in real(n) if r['iso3']=='USA' and r['from_group']==H]
out,l2=o.convert('USA',c,np.arange(len(idx)),cells,{})
g=out.pivot_table(index='label',columns='group_id',values='count',aggfunc='sum',fill_value=0).reindex(l2); print('total kept',np.allclose(g.sum(axis=1),1000),g.to_numpy().min())
s=g.reindex(columns=['eas.han.cantonese','eas.han.foochow'],fill_value=0).to_numpy()/1000
for v in sorted(set(cty)): print(v,{tuple(map(float,a)):int(b) for a,b in zip(*np.unique(s[cty==v].round(3),axis=0,return_counts=True))})
cn=cKDTree(grid).query(np.c_[F.X,F.Y])[1]
for z in range(4): k=F.zn==z; print(F.K[z],np.average(s[cn[k]],axis=0,weights=F.W[k]).round(2),F.CV[z])

q=np.hypot; C=[(0,-122.359,47.515,9.34),(1,-122.174,47.473,5.21),(2,-122.268,47.347,10.32)]
F.rep([c[0] for c in C],[c[1:] for c in C])
