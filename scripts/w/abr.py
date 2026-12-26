import sys; sys.path.insert(0,'~/oss/peoples'); sys.path.insert(0,'~/oss/peoples/scripts')
import types,numpy as np,pandas as pd,geopandas as gpd,csv
from affine import Affine
from pipeline import overlay as o
iso=sys.argv[1]; G='./ca/gb_%s%d.json'; A={l:gpd.read_file(G%(iso,l)) for l in(1,2)}
for g in A.values(): g['geometry']=g.geometry.make_valid()
o._adm=lambda i,l=1:A[l]; o._adm1=lambda i:A[1]
rows=[r for r in csv.DictReader(open('~/oss/peoples/taxonomy/overlays/convert_han_abroad.csv')) if r['iso3']==iso]
for r in rows:
    if r['place_type']=='admin2': k=len(o._adm2_select(iso,frozenset([r['place_name']])))
    elif r['place_type']=='admin1': k=int((A[1].shapeName==r['place_name']).sum())
    else: continue
    if k!=1: print('NAME',r['place_name'],k)
star=dict(rows[0],place_type='*',place_name='*',to_mix='eas.han.cantonese:1',share_of_from='0.46')
def grid(x0,y0,nx,ny,step,pts=None,extra=True):
    t=Affine(step,0,x0,0,-step,y0); idx=np.arange(nx*ny); xy=np.c_[x0+(idx%nx+.5)*step,y0-(idx//nx+.5)*step]
    land=gpd.GeoSeries(gpd.points_from_xy(xy[:,0],xy[:,1]),crs=A[1].crs); u=gpd.sjoin(gpd.GeoDataFrame(geometry=land),A[2][['geometry']] if iso!='JPN' else A[1][['geometry']],predicate='within'); idx=np.unique(u.index.to_numpy())
    cells=types.SimpleNamespace(idx=idx,shape=(ny,nx),transform=t,pop=np.ones(len(idx)))
    lab=np.arange(len(idx)); H='eas.han.unspecified'; res=[]
    for rr in (rows,rows+[star]):
        o._rows=lambda n,rr=rr:rr
        c=pd.DataFrame(dict(unit_id='u',label=lab,group_id=H,count=1000.,basis='x',confidence='x',source_id='x',year=None))
        out,l2=o.convert(iso,c,lab.copy(),cells,{}); g=out.pivot_table(index='label',columns='group_id',values='count',aggfunc='sum',fill_value=0).reindex(l2); res.append(g)
    a,b=res; print(iso,'cells',len(idx),'totals kept',np.allclose(a.sum(axis=1),1000),'min %.1f'%a.to_numpy().min(),'cells touched by #1 star row',int((~np.isclose(a[H].to_numpy(),b[H].to_numpy())).sum()),'unconverted',int((a[H]>999.9).sum()))
    return a,xy[idx],idx,nx
if iso=='CAN':
    import zipfile
    for nm,box,reg in(('Toronto',(-80.4,44.6,250,190,.008),'3530'),('Vancouver',(-123.6,49.7,320,110,.006),'5920')):
        a,xy,idx,nx=grid(*box); D={r['code']:r for r in csv.DictReader(open('~/oss/peoples/scripts/han_canada_2021.csv'))}
        import make_han_abroad as m
        L='LM' if reg=='3530' else 'V'; pos={v:i for i,v in enumerate(idx)}; s=w=e=0
        for c,r in D.items():
            if r['level']!='fsa' or c[0] not in L: continue
            x=int((float(r['lon'])-box[0])/box[4]); y=int((box[1]-float(r['lat']))/box[4]); k=pos.get(y*nx+x)
            if k is None or not(0<=x<nx and 0<=y<box[3]): continue
            n=sum(int(r[q]) for q in m.CA_NAMED); v=a['eas.han.cantonese'].iloc[k]/1000; s+=n*v; w+=n; e+=n*abs(v-int(r['cantonese'])/n) if n else 0
        t=D[reg]; print(nm,'map %.3f census %.3f mean error %.3f'%(s/w,int(t['cantonese'])/sum(int(t[q]) for q in m.CA_NAMED),e/w),'distinct',sorted(set(a['eas.han.cantonese'].round(0)))[:9])
elif iso=='JPN': grid(128.5,45.6,350,290,.05)
else: grid(166.4,-34.3,250,260,.05)
