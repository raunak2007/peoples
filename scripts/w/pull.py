from q import *
import json,re
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
L={'DUP':('https://gis.dupageco.org/arcgis/rest/services/DuPage_County_IL/ParcelsWithRealEstateCC/MapServer/0','BILLNAME','PIN','BILLADDRL1','PROPADDRL1','PROPCITY',1000),
'LAK':('https://services3.arcgis.com/HESxeTbDliKKvec2/arcgis/rest/services/OpenData_ParcelPolygons/FeatureServer/0','taxpayer_name','PIN','taxpayer_addr_line_1','situs_addr_line_1_First','situs_addr_city_First',2000),
'SNO':('https://services6.arcgis.com/z6WYi9VRHfgwgtyW/arcgis/rest/services/Parcels/FeatureServer/0','OWNERNAME','PARCEL_ID','OWNERLINE1','SITUSLINE1','SITUSCITY',2000),
'AA':('https://a2maps.a2gov.org/a2arcgis/rest/services/AVLDynamic/MapServer/3','OWNNAME1','PIN','OWNSTADDR','PRPACOM','PRPACITY',1000)}
def f(j):
    k,s=j; u,n,i,m,p,c,z=L[k]; o=0;R=[]
    while True:
        r=get(u+'/query',{'f':'json','where':f"{n} LIKE '{s} %' OR {n} LIKE '{s},%'",'outFields':','.join((n,i,m,p,c)),'returnGeometry':'false','resultOffset':o,'resultRecordCount':z,'orderByFields':'OBJECTID'},45)
        if 'features' not in r: return k,s,None,str(r)[:90]
        R+=[x['attributes'] for x in r['features']]; o+=z
        if len(r['features'])<z: return k,s,R,''
D={k:dict(A=defaultdict(Counter),O=defaultdict(Counter)) for k in L}
with ThreadPoolExecutor(8) as e:
    for k,s,R,m in e.map(f,[(k,s) for k in L for s in S]):
        if R is None: print('ERR',k,s,m); continue
        u,n,i,a,p,c,z=L[k]
        for x in {r[i]:r for r in R}.values():
            t=(x[c] or '?').strip().upper(); D[k]['A'][t][s]+=1; A,P=[re.sub(r'\W+',' ',(x[q] or '').upper()).strip() for q in(a,p)]
            if P and A and A.split()[:2]==P.split()[:2]: D[k]['O'][t][s]+=1
json.dump(D,open('pull.json','w'))
for k,v in D.items(): print(k,sum(sum(c.values()) for c in v['A'].values()),sum(sum(c.values()) for c in v['O'].values()),{t:sum(c.values()) for t,c in sorted(v['O'].items(),key=lambda x:-sum(x[1].values()))[:14]})
