import pandas as pd,numpy as np,geopandas as g,json,zipfile,io,glob,time,re
from shapely import make_valid
t0=time.time()
c=pd.DataFrame.from_dict(json.load(open('ccd.json')),orient='index',columns=['n','as','name','st','lea','sid']); c['pa']=c['as']/c.n; c=c[(c.n>=100)&(c.pa>=.04)]
z=zipfile.ZipFile('dl/geo.zip'); L=[l.decode('utf-8','replace').split('|') for l in z.open('EDGE_GEOCODE_PUBLICSCH_2425.TXT')]; geo={l[0]:(l[5],l[10],float(l[12]),float(l[13])) for l in L}
c['city']=[geo.get(i,('','',np.nan,np.nan))[0] for i in c.index]; c['cty']=[geo.get(i,('','',np.nan,np.nan))[1] for i in c.index]; c['lat']=[geo.get(i,(0,0,np.nan,np.nan))[2] for i in c.index]; c['lon']=[geo.get(i,(0,0,np.nan,np.nan))[3] for i in c.index]; c=c[c.lat.notna()]
T=g.read_file('zip://dl/tract.zip')[['GEOID','geometry']]
b=pd.read_csv('dl/b02015.dat',sep='|',usecols=['GEO_ID','B02015_E001','B02015_E002','B02015_E008'],dtype={'GEO_ID':str}); b=b[b.GEO_ID.str.startswith('1400000US')]; b.index=b.GEO_ID.str[9:]
T['A']=T.GEOID.map(b.B02015_E001).fillna(0); T['I']=T.GEOID.map(b.B02015_E002+b.B02015_E008).fillna(0)
p=pd.read_csv('dl/t2p.txt',dtype=str,encoding='utf-8-sig'); pm=dict(zip(p.STATEFP+p.COUNTYFP+p.TRACTCE,p.STATEFP.astype(int)*100000+p.PUMA5CE.astype(int))); T['k']=T.GEOID.map(pm)
# teen adjustment by PUMA, logit scale, shrunk
d=pd.concat([pd.read_pickle(f)[['k','PWGTP','AGEP','RAC2P19','RAC2P24']] for f in glob.glob('../rest/asn/*.pkl')]); d['i']=d.RAC2P19.isin([43,44])|d.RAC2P24.isin([4000,4005]); d['te']=d.AGEP.between(13,17)
q=d.groupby('k').apply(lambda x: pd.Series(dict(all=(x.PWGTP*x.i).sum()/x.PWGTP.sum(),n=x.te.sum(),teen=(x.PWGTP*x.i*x.te).sum()/max((x.PWGTP*x.te).sum(),1))))
nat=((d.PWGTP*d.i).sum()/d.PWGTP.sum(),(d.PWGTP*d.i*d.te).sum()/(d.PWGTP*d.te).sum()); print('natl indian share of asians all/teen',nat)
lg=lambda x:np.log(np.clip(x,.02,.98)/(1-np.clip(x,.02,.98))); q['adj']=(q.n*(lg(q.teen)-lg(q['all']))+30*(lg(nat[1])-lg(nat[0])))/(q.n+30)
T=T.to_crs(3857); T['a0']=T.area
S=g.read_file('shp/high.shp')[['ncessch','openEnroll','geometry']]; S['ncessch']=S.ncessch.str.strip(); print('raw',len(S)); S=S[S.ncessch.isin(c.index)]; S['geometry']=S.geometry.apply(make_valid); print('zones',len(S),time.time()-t0)
o=g.overlay(S[['ncessch','geometry']],T[T.A>0],how='intersection',keep_geom_type=True); o['w']=o.area/o.a0; print('ov',time.time()-t0)
R={}
for k,x in o.groupby('ncessch'): R[k]=((x.I*x.w).sum(),(x.A*x.w).sum(),x.assign(v=x.A*x.w,k=x.k.fillna(0)).groupby('k').v.sum().idxmax())
C=T.to_crs(5070); cx=C.representative_point(); X=np.c_[cx.x,cx.y]; pt=g.GeoSeries(g.points_from_xy(c.lon,c.lat),index=c.index,crs=4326).to_crs(5070)
out=[]
for i,r in c.iterrows():
    D=np.hypot(X[:,0]-pt[i].x,X[:,1]-pt[i].y)/1609.34; W=np.exp(-.5*(D/1.5)**2)*(D<5)*(T.GEOID.str[:2].values==i[:2]); nI,nA=(T.I*W).sum(),(T.A*W).sum(); nk=T.k.iloc[D.argmin()]
    zI,zA,zk=R.get(i,(np.nan,np.nan,nk)); f=lambda I,A,k: np.nan if not A>0 else 1/(1+np.exp(-(lg(I/A)+q.adj.get(k,0))))
    out.append((f(zI,zA,zk),f(nI,nA,nk),zA))
c['sz'],c['sn'],c['zA']=zip(*out); c['s']=c.sz.where(c.zA>50,c.sn); c['src']=np.where(c.zA>50,'zone','near'); c['ind']=100*c.pa*c.s
# CA language
IL='Mandarin|Cantonese|Chinese|Taiwanese|Taishan|Teochew'
AL=IL+'|Hindi|Telugu|Tamil|Kannada|Malayalam|Marathi|Gujarati|Panjabi|Konkani|Oriya|Assamese|Indic lang|Bengali|Urdu|Mandarin|Cantonese|Chinese|Taiwanese|Korean|Japanese|Vietnamese|Filipino|Tagalog|Ilok|Cebuano|Khmer|Lao|Hmong|Thai|Burmese|Indonesian|Nepali|Taishan|Teochew|Philippine|Mongolian|Sinhala'
E=pd.concat([pd.read_csv(f,sep='\t',encoding='latin1',dtype={'CDS':str}) for f in glob.glob('dl/cde_*sch.txt')]); E['v']=E[['GR_9','GR_10','GR_11','GR_12']].sum(axis=1)
il=E[E.LANGUAGE.str.contains(IL)].groupby('CDS').v.sum(); al=E[E.LANGUAGE.str.contains(AL)].groupby('CDS').v.sum(); cds=c.sid.str.replace('CA-','').str.replace('-',''); 
print(c[c.st=='CA'].sid.head(2).tolist(),E.CDS.head(1).tolist()); m=c.st=='CA'
c['il']=np.where(m,cds.str[-7:].map(il.groupby(il.index.str[-7:]).sum()),np.nan); c['al']=np.where(m,cds.str[-7:].map(al.groupby(al.index.str[-7:]).sum()),np.nan); c['pl']=100*c.il/c.n
c.to_pickle('lowc.pkl'); x=c[m&(c.pl>0)&(c.n>500)]; print('CA n',len(x),'corr est vs lang',np.corrcoef(x.ind,x.pl)[0,1],'ratio',(x.ind*x.n).sum()/(x.pl*x.n).sum(), 'il/al vs s corr',np.corrcoef(x.il/x.al,x.s)[0,1]); print(time.time()-t0)
pd.set_option('display.width',200); print(c.sort_values('ind',ascending=False).head(95)[['name','city','st','n','pa','sz','sn','src','ind','pl']].round(2).to_string()); print(c[c.name.str.contains('Del Norte')].T)
