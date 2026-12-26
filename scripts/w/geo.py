import sys,types; sys.path.insert(0,'~/oss/peoples'); sys.argv=['x']
import numpy as np,pandas as pd
from affine import Affine
from pipeline import overlay as o
import circ as C
H='eas.han.unspecified'; step=.005; W_,Hh=260,200; x0,y0=-122.55,38.15
t=Affine(step,0,x0,0,-step,y0); idx=np.arange(W_*Hh); lon=x0+(idx%W_+.5)*step; lat=y0-(idx//W_+.5)*step
pts=np.c_[C.X,C.Yk]; kx=111.32*np.cos(np.radians(37.7)); from scipy.spatial import cKDTree
_,nr=cKDTree(pts).query(np.c_[lon*kx,lat*110.57]); zone=C.zn[nr]
geo=[l.split('|')[0][-11:] for l in open('../dl2/tb.txt').read().splitlines()[1:]]; geo=[g for g in geo if g in C.G and g in C.P]; cty=np.array([g[:5] for g in geo])[nr]
cells=types.SimpleNamespace(idx=idx,shape=(Hh,W_),transform=t,pop=np.ones(len(idx)))
nm={'06001':'California/Alameda','06013':'California/Contra Costa','06075':'California/San Francisco','06081':'California/San Mateo','06085':'California/Santa Clara'}; inv={v:k for k,v in nm.items()}
o._region_cells=lambda iso,c,names,level=1: np.flatnonzero(np.isin(cty,[inv[n] for n in names if n in inv]))
c=pd.DataFrame(dict(unit_id='u',label=np.arange(len(idx)),group_id=H,count=1000.,basis='x',confidence='x',source_id='x',year=None)); lab=np.arange(len(idx))
real=o._rows; o._rows=lambda n:[r for r in real(n) if r['iso3']=='USA' and r['from_group']==H]
out,l2=o.convert('USA',c,lab,cells,{})
s=out[out.group_id=='eas.han.cantonese'].groupby('label')['count'].sum().reindex(l2).fillna(0).to_numpy()/1000
tot=out.groupby('label')['count'].sum().reindex(l2).to_numpy(); print('total kept',abs(out['count'].sum()-1000*len(idx))<1e-3,'cells kept',np.allclose(tot,1000))
al=cty=='06001'; print('distinct Alameda shares',dict(zip(*np.unique(s[al].round(3),return_counts=True))))
oth={k:set(s[cty==k].round(3)) for k in nm if k!='06001'}; print('other counties',oth)
# at tract points, weighted by immigrants
_,cn=cKDTree(np.c_[lon*kx,lat*110.57]).query(pts)
for z,n in enumerate(('Oakland-Hayward','Fremont','Tri-Valley','Berkeley')): k=C.zn==z; print(n,'mean share on map %.3f'%np.average(s[cn[k]],weights=np.maximum(C.W[k],0)))
k=C.zn<9; print('county mean %.3f'%np.average(s[cn[k]],weights=np.maximum(C.W[k],0)))
