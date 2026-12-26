import sys,types; sys.path.insert(0,'~/oss/peoples')
import numpy as np,pandas as pd,nyfit2 as F
from affine import Affine
from scipy.spatial import cKDTree
from pipeline import overlay as o
import csv
H='eas.han.unspecified'; step=.002; W_,Hh=360,260; x0,y0=-74.28,40.95
t=Affine(step,0,x0,0,-step,y0); idx=np.arange(W_*Hh); lon=x0+(idx%W_+.5)*step; lat=y0-(idx//W_+.5)*step; grid=np.c_[lon*F.KX,lat*F.KY]
cp=np.array([F.G[g][:2] for g in F.PU if g in F.G and g[:5] in('36081','36047','36061','36005','36059','36085')]); cc=np.array([g[:5] for g in F.PU if g in F.G and g[:5] in('36081','36047','36061','36005','36059','36085')])
cty=cc[cKDTree(cp).query(grid)[1]]
cells=types.SimpleNamespace(idx=idx,shape=(Hh,W_),transform=t,pop=np.ones(len(idx)))
inv={'New York/Queens':'36081','New York/Kings':'36047','New York/New York':'36061','New York/Bronx':'36005','New York/Nassau':'36059','New York/Richmond':'36085'}
o._region_cells=lambda iso,c,names,level=1: np.flatnonzero(np.isin(cty,[inv[n] for n in names if n in inv]))
c=pd.DataFrame(dict(unit_id='u',label=np.arange(len(idx)),group_id=H,count=1000.,basis='x',confidence='x',source_id='x',year=None))
real=o._rows; o._rows=lambda n:[r for r in real(n) if r['iso3']=='USA' and r['from_group']==H]
out,l2=o.convert('USA',c,np.arange(len(idx)),cells,{})
g=out.pivot_table(index='label',columns='group_id',values='count',aggfunc='sum',fill_value=0).reindex(l2); print('total kept',np.allclose(g.sum(1),1000),'min',g.to_numpy().min())
s=g[['eas.han.cantonese','eas.han.foochow']].to_numpy()/1000
for k,v in inv.items(): print(k,{tuple(map(float,a)):int(b) for a,b in zip(*np.unique(s[cty==v].round(3),axis=0,return_counts=True)) if b>3})
cn=cKDTree(grid).query(np.c_[F.X,F.Y])[1]; m=F.zn<99; W=F.WR
for z,k in enumerate(F.NM): h=F.zn==z; print('%-48s'%k,np.average(s[cn[h]],axis=0,weights=W[h]).round(2),'want',F.CV[z].round(2))
for n,h in(('Queens',F.zn<6),('Brooklyn',(F.zn>5)&m)): print(n,np.average(s[cn[h]],axis=0,weights=W[h]).round(3),F.CV.shape and np.average(F.t[h],axis=0,weights=W[h]).round(3))
print('error %.4f'%(np.average(abs(s[cn[m]]-F.t[m]).sum(1),weights=W[m])/2))
