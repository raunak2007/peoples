import pandas as pd,numpy as np,geopandas as g,glob
c=pd.read_pickle('rank.pkl')
T=g.read_file('zip://dl/tract.zip')[['GEOID','geometry']]
b=pd.read_csv('dl/b02015.dat',sep='|',usecols=['GEO_ID','B02015_E021'],dtype={'GEO_ID':str}); b=b[b.GEO_ID.str.startswith('1400000US')]; b.index=b.GEO_ID.str[9:]
T['I']=T.GEOID.map(b.B02015_E021).fillna(0)
p=pd.read_csv('dl/t2p.txt',dtype=str,encoding='utf-8-sig'); pm=dict(zip(p.STATEFP+p.COUNTYFP+p.TRACTCE,p.STATEFP.astype(int)*100000+p.PUMA5CE.astype(int))); T['k']=T.GEOID.map(pm)
C=T.to_crs(5070).representative_point(); T['x']=C.x/1609.34; T['y']=C.y/1609.34
d=pd.concat([pd.read_pickle(f)[['k','PWGTP','AGEP','LANP','RAC2P19','RAC2P24']] for f in glob.glob('../rest/asn/*.pkl')]); d=d[((d.RAC2P19==38)|(d.RAC2P24==4015))&(d.AGEP.between(35,56)|d.AGEP.between(10,17))]; d['t']=d.LANP==1730
q=d.groupby('k').apply(lambda x:pd.Series(dict(n=len(x),W=x.PWGTP.sum(),t=(x.PWGTP*x.t).sum(),nf=x.PWGTP.sum()**2/(x.PWGTP**2).sum()))); q['sh']=q.t/q.W; print('natl',q.t.sum()/q.W.sum())
t=T[(T.I>0)&T.k.notna()]; m=t.assign(xw=t.x*t.I,yw=t.y*t.I).groupby('k')[['xw','yw','I']].sum(); q=q.join(pd.DataFrame(dict(x=m.xw/m.I,y=m.yw/m.I)),how='inner')
D=np.hypot(q.x.values[:,None]-q.x.values,q.y.values[:,None]-q.y.values); K=np.exp(-.5*(D/10)**2)*q.nf.values; np.fill_diagonal(K,0)
nb=(K@q.sh.values+20*.12)/(K.sum(1)+20); q['s']=(q.nf*q.sh+25*nb)/(q.nf+25)
S=g.read_file('shp/high.shp')[['ncessch','geometry']]; S['ncessch']=S.ncessch.str.strip(); S=S[S.ncessch.isin(c.index)]; S['geometry']=S.buffer(0)
U=T[(T.I>0)&T.k.isin(q.index)].to_crs(3857); U['a0']=U.area; U['s']=U.k.map(q.s)
o=g.overlay(S,U,how='intersection',keep_geom_type=True); o['w']=o.I*o.area/o.a0; z=o.assign(v=o.w*o.s).groupby('ncessch')[['v','w']].sum(); c['tz']=c.index.map(z.v/z.w)
pt=g.GeoSeries(g.points_from_xy(c.lon,c.lat),index=c.index,crs=4326).to_crs(5070); r=[]; k=[]
for i in c.index:
    D=np.hypot(U.x.values-pt[i].x/1609.34,U.y.values-pt[i].y/1609.34); W=np.exp(-.5*(D/2)**2)*(D<6)*U.I.values; r.append((W*U.s.values).sum()/max(W.sum(),1e-9)); k.append(U.k.values[D.argmin()])
c['tn']=r; c['nf']=[q.nf.get(x,0) for x in k]; c['ts']=np.where(c.zone&c.tz.notna(),c[['tz','tn']].mean(axis=1),c.tn)
E=pd.concat([pd.read_csv(f,sep='\t',encoding='latin1',dtype={'CDS':str}) for f in glob.glob('dl/cde_*sch.txt')]); E['v']=E[['GR_9','GR_10','GR_11','GR_12']].sum(axis=1); e=E[E.LANGUAGE.str.contains('Telugu')]; e=e.groupby(e.CDS.str[-7:]).v.sum()
ca=c.st=='CA'; c['te']=np.where(ca,c.sid.str[-7:].map(e).fillna(0),np.nan); c['tr']=c.te/c.il
x=c[ca&(c.il>=80)]; print('CA',len(x),'corr',np.corrcoef(x.ts,x.tr)[0,1],'mean ts',(x.ts*x.il).sum()/x.il.sum(),'lang',x.te.sum()/x.il.sum(),'MAE',abs(x.ts-x.tr).mean())
f=np.where(ca&(c.il>=40),c.tr*.93,c.ts); c['F']=f; c['TE']=c.I*c.F; c=c.sort_values('TE',ascending=False); c.to_pickle('tel.pkl')
print(c.head(85)[['name','city','st','sid','n','pa','I','tz','tn','tr','nf','F','TE']].reset_index(drop=True).round(2).to_string())
