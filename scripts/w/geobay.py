import sys,types; sys.path.insert(0,'~/oss/peoples')
import numpy as np,pandas as pd,bay as B
from affine import Affine
from scipy.spatial import cKDTree
from pipeline import overlay as o
H='eas.han.unspecified'; step=.005; W_,Hh=330,300; x0,y0=-122.75,38.2
t=Affine(step,0,x0,0,-step,y0); idx=np.arange(W_*Hh); lon=x0+(idx%W_+.5)*step; lat=y0-(idx//W_+.5)*step; grid=np.c_[lon*B.KX,lat*B.KY]
d={f:B.load(f) for f in B.AR}; pts=np.c_[d['06081'][0],d['06081'][1]]; C=np.array([g[:5] for g in d['06081'][6]]); cty=C[cKDTree(pts).query(grid)[1]]
cells=types.SimpleNamespace(idx=idx,shape=(Hh,W_),transform=t,pop=np.ones(len(idx)))
nm={'06001':'Alameda','06013':'Contra Costa','06075':'San Francisco','06081':'San Mateo','06085':'Santa Clara'}; inv={'California/'+v:k for k,v in nm.items()}
o._region_cells=lambda iso,c,names,level=1: np.flatnonzero(np.isin(cty,[inv[n] for n in names if n in inv]))
c=pd.DataFrame(dict(unit_id='u',label=np.arange(len(idx)),group_id=H,count=1000.,basis='x',confidence='x',source_id='x',year=None))
real=o._rows; o._rows=lambda n:[r for r in real(n) if r['iso3']=='USA' and r['from_group']==H]
out,l2=o.convert('USA',c,np.arange(len(idx)),cells,{})
s=out[out.group_id=='eas.han.cantonese'].groupby('label')['count'].sum().reindex(l2).fillna(0).to_numpy()/1000
tot=out.groupby('label')['count'].sum().reindex(l2).to_numpy(); print('total kept',np.allclose(tot,1000))
near=(cty=='06075')&(lon<-122.35)&(lon>-122.6)
for k in nm: print(nm[k],{float(a):int(b) for a,b in zip(*np.unique(s[cty==k].round(3),return_counts=True))})
cn=cKDTree(grid).query(pts)[1]
for f in B.AR:
    X,Y,W,zn,tr,bs,_=d[f]
    for z in range(3): k=zn==z; print(f,z,'map %.3f survey %.3f'%(np.average(s[cn[k]],weights=W[k]),B.SHR[f][z]))
    k=zn<9; print(f,'county %.3f err %.4f'%(np.average(s[cn[k]],weights=W[k]),np.average(abs(s[cn[k]]-tr[k]),weights=W[k])))
sf=C=='06075'; print('SF tracts',np.unique(s[cn[sf]].round(3))); al=C=='06001'; print('Alameda mean %.3f'%np.average(s[cn[al]],weights=d['06081'][2][al]))
q=lambda L:np.array([[x*B.KX,y*B.KY,r] for x,y,r in L])
for f,L,tz in(('06081',[(-122.443,37.657,6.0),(-122.368,37.574,4.8)],[0,1]),('06085',[(-121.83,37.419,8.2),(-121.766,37.296,5.9),(-121.996,37.369,5.4),(-121.892,37.31,4.6)],[0,0,1,1])):
    tz=np.array(tz); I=B.sc(f,q(L),tz)[2]; W,zn=d[f][2:4]; print(f,'own',[round(float(W[(zn==z)&I[:,tz==z].any(1)].sum()/W[zn==z].sum()),3) for z in(0,1)])
