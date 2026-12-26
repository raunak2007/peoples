import sys; sys.path.insert(0,'~/oss/peoples')
import types,numpy as np,pandas as pd,ps as hlc
from affine import Affine
from pipeline import overlay as o
H='eas.han.unspecified'; inv={'41':('Oregon/Multnomah',-122.95,45.75,330,100),'29':('Missouri/St. Louis',-90.76,38.92,190,150)}
real=o._rows; o._rows=lambda n:[r for r in real(n) if r['iso3']=='USA' and r['from_group']==H]
for st,(nm,x0,y0,nx,ny) in inv.items():
    step=.004; t=Affine(step,0,x0,0,-step,y0); idx=np.arange(nx*ny); KX,cv,P=hlc.load(st)
    cells=types.SimpleNamespace(idx=idx,shape=(ny,nx),transform=t,pop=np.ones(len(idx)))
    o._region_cells=lambda iso,c,names,level=1,nm=nm: idx if nm in names else idx[:0]
    c=pd.DataFrame(dict(unit_id='u',label=idx,group_id=H,count=1000.,basis='x',confidence='x',source_id='x',year=None))
    out,l2=o.convert('USA',c,idx,cells,{}); g=out.pivot_table(index='label',columns='group_id',values='count',aggfunc='sum',fill_value=0).reindex(l2)
    s=g.reindex(columns=['eas.han.cantonese','eas.han.foochow'],fill_value=0).to_numpy()/1000
    print(nm,'total kept',np.allclose(g.sum(axis=1),1000),'min',g.to_numpy().min(),{tuple(map(float,a)):int(b) for a,b in zip(*np.unique(s.round(3),axis=0,return_counts=True))})
    P=P[P[:,3]<2]; ok=(P[:,0]/KX>x0)&(P[:,0]/KX<x0+nx*step)&(P[:,1]/hlc.KY<y0)&(P[:,1]/hlc.KY>y0-ny*step); print('  in grid %.3f'%(P[ok,2].sum()/P[:,2].sum())); P=P[ok]
    i=((P[:,0]/KX-x0)/step).astype(int)+((y0-P[:,1]/hlc.KY)/step).astype(int)*nx
    for z in(0,1): k=P[:,3]==z; print('  area',z,np.average(s[i[k]],axis=0,weights=P[k,2]).round(3))
    print('  county',np.average(s[i],axis=0,weights=P[:,2]).round(3),'want',round(float(np.average(np.array(cv)[P[:,3].astype(int)],weights=P[:,2])),3))
    if st=='29':
        P=hlc.load(st)[2]; X=P[:,0]/KX; Y=P[:,1]/hlc.KY; a=(X+90.222)*KX; k=(P[:,3]==2)&(np.hypot(a,(Y-38.608)*hlc.KY)<=8.25)
        i=((X[k]-x0)/step).astype(int)+((y0-Y[k])/step).astype(int)*nx; print('  city circle',np.average(s[i],axis=0,weights=P[k,2]).round(3))
