import sys,types; sys.path.insert(0,'~/oss/peoples')
import numpy as np,pandas as pd
from affine import Affine
from scipy.spatial import cKDTree
from pipeline import overlay as o
import lacm as L, csv
H='eas.han.unspecified'; step=.005; W_,Hh=340,240; x0,y0=-119.0,34.9
t=Affine(step,0,x0,0,-step,y0); idx=np.arange(W_*Hh); lon=x0+(idx%W_+.5)*step; lat=y0-(idx//W_+.5)*step
pts=np.c_[L.X,L.Y]; geo=[]
for f in('la','lan'):
    for r in csv.DictReader(open(f'../dl2/{f}.txt'),delimiter='|'):
        g=r['GEO_ID'][-11:]
        if g in L.G and int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0)>0: geo.append(g[:5])
assert len(geo)==len(pts); cty0=np.array(geo); grid=np.c_[lon*L.KX,lat*L.KY]; cty=cty0[cKDTree(pts).query(grid)[1]]
cells=types.SimpleNamespace(idx=idx,shape=(Hh,W_),transform=t,pop=np.ones(len(idx)))
nm={'06037':'California/Los Angeles','06059':'California/Orange','06071':'California/San Bernardino','06111':'California/Ventura'}; inv={v:k for k,v in nm.items()}
o._region_cells=lambda iso,c,names,level=1: np.flatnonzero(np.isin(cty,[inv[n] for n in names if n in inv]))
c=pd.DataFrame(dict(unit_id='u',label=np.arange(len(idx)),group_id=H,count=1000.,basis='x',confidence='x',source_id='x',year=None))
real=o._rows; o._rows=lambda n:[r for r in real(n) if r['iso3']=='USA' and r['from_group']==H]
out,l2=o.convert('USA',c,np.arange(len(idx)),cells,{})
s=out[out.group_id=='eas.han.cantonese'].groupby('label')['count'].sum().reindex(l2).fillna(0).to_numpy()/1000
tot=out.groupby('label')['count'].sum().reindex(l2).to_numpy(); print('total kept',abs(out['count'].sum()-1000*len(idx))<1e-3,np.allclose(tot,1000))
for k in nm: print(k,dict(zip(*np.unique(s[cty==k].round(3),return_counts=True))))
cn=cKDTree(grid).query(pts)[1]
for z in range(4): k=L.zn==z; print(z,'map %.3f survey %.3f'%(np.average(s[cn[k]],weights=L.W[k]),L.SH[z]))
k=L.zn<9; print('county %.3f'%np.average(s[cn[k]],weights=L.W[k]),'err %.4f'%np.average(abs(s[cn[k]]-L.tr[k]),weights=L.W[k]))
