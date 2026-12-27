import pandas as pd,numpy as np,geopandas as g,json,sys,zipfile
st,pat=sys.argv[1],sys.argv[2].lower(); d=json.load(open('ccd.json')); ks=[k for k,v in d.items() if v[3]==st and pat in v[2].lower()]
C=dict(ind='021',ch='002',tw='008',ko='005',viet='019',fil='012',pak='025',bang='022',nep='024',jap='004')
R=dict(ind=(38,4015),ch=(43,4000),tw=(44,4005),ko=(49,4003),viet=(57,4014),fil=(45,4008),pak=(54,4019),bang=(39,4016))
b=pd.read_csv('dl/b02015.dat',sep='|',dtype={'GEO_ID':str}).set_index('GEO_ID'); f=ks[0][:2]; b2=b[b.index.str.startswith('1400000US'+f)]; b2.index=b2.index.str[9:]
geo={l[0]:l for l in (x.decode('utf-8','replace').split('|') for x in zipfile.ZipFile('dl/geo.zip').open('EDGE_GEOCODE_PUBLICSCH_2425.TXT')) if l[0] in ks}
T=g.read_file('zip://dl/tract.zip')[['GEOID','geometry']]; T=T[T.GEOID.str[:2]==f].to_crs(5070); T['a']=T.area; cp=T.representative_point()
p=pd.read_csv('dl/t2p.txt',dtype=str,encoding='utf-8-sig'); pm=dict(zip(p.STATEFP+p.COUNTYFP+p.TRACTCE,p.STATEFP.astype(int)*100000+p.PUMA5CE.astype(int)))
S=g.read_file('shp/high.shp',columns=['ncessch']); S['ncessch']=S.ncessch.str.strip(); P=pd.read_pickle(f'../rest/asn/{st.lower()}.pkl')
def show(l,y,w):
    A=(y.B02015_E001.values*w).sum(); print(l,round(A),{n:float(round((y['B02015_E'+q].values*w).sum()/max(A,1),3)) for n,q in C.items()})
for k in ks:
    l=geo[k]; print('##',d[k],round(d[k][1]/d[k][0],3),l[4:8]); pt=g.GeoSeries(g.points_from_xy([float(l[13])],[float(l[12])]),crs=4326).to_crs(5070).iloc[0]; D=cp.distance(pt).values/1609.34
    show('near',b2.reindex(T.GEOID).fillna(0),np.exp(-.5*(D/1.5)**2)*(D<5)); z=S[S.ncessch==k].to_crs(5070)
    if len(z): o=g.overlay(z[['geometry']],T,how='intersection'); show('zone',b2.reindex(o.GEOID).fillna(0),(o.area/o.a).values)
    i='9700000US'+d[k][4]
    if i in b.index: show('district',b.loc[[i]],np.array([1.]))
    x=P[P.k.isin(set(T.GEOID[D<4].map(pm)))]
    for nm,m in(('all',x.AGEP>=0),('teen',x.AGEP.between(12,18))):
        v=x[m]; W=v.PWGTP.sum(); print('puma',nm,len(v),{n:float(round(v.PWGTP[(v.RAC2P19==a)|(v.RAC2P24==q)].sum()/max(W,1),3)) for n,(a,q) in R.items()})
    for fn,col in(('rank.pkl','I'),('rankc.pkl','I'),('rankk.pkl','I'),('tel2.pkl','v')):
        c=pd.read_pickle(fn).sort_values(col,ascending=False)
        if k in c.index: r=c.loc[k]; print(fn,'rk',list(c.index).index(k)+1,round(r[col],1),'sz',r.sz,'sn',r.sn,'ts',r.get('ts'))
