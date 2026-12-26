from q import *
import json,re
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
L={'OAK':('https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer/1','NAME1','PIN','POSTALADDRESS','SITEADDRESS','CVTTAXDESCRIPTION',2000),
'TRA':('https://gis.traviscountytx.gov/server1/rest/services/Boundaries_and_Jurisdictions/TCAD/MapServer/0','py_owner_name','PROP_ID','py_address','situs_address','situs_zip',2000)}
def f(j):
    k,s=j; u,n,i,m,p,c,z=L[k]; o=0;R=[]
    while True:
        r=get(u+'/query',{'f':'json','where':f"{n} LIKE '{s} %' OR {n} LIKE '{s},%'",'outFields':','.join((n,i,m,p,c)),'returnGeometry':'false','resultOffset':o,'resultRecordCount':z,'orderByFields':'OBJECTID_12' if k=='OAK' else 'OBJECTID'},45)
        if 'features' not in r: return k,s,None,str(r)[:90]
        R+=[x['attributes'] for x in r['features']]; o+=z
        if len(r['features'])<z: return k,s,R,''
ex=[]
D={k:dict(A=defaultdict(Counter),O=defaultdict(Counter)) for k in L}
with ThreadPoolExecutor(8) as e:
    for k,s,R,m in e.map(f,[(k,s) for k in L for s in S]):
        if R is None: print('ERR',k,s,m); continue
        u,n,i,a,p,c,z=L[k]
        for x in {r[i]:r for r in R}.values():
            t=(x[c] or '?').strip().upper(); D[k]['A'][t][s]+=1
            A,P=[re.sub(r'\W+',' ',(x[q] or '').upper()).strip() for q in(a,p)]
            if s=='CHEN' and len(ex)<4: ex.append((x[n],x[a],x[p]))
            if P and A and (A.split()[:2]==P.split()[:2] or (k=='TRA' and P.split()[0]+' ' in A and ' '.join(P.split()[:2]) in A)): D[k]['O'][t][s]+=1
json.dump(D,open('pull2.json','w'))
for k,v in D.items(): print(k,sum(sum(c.values()) for c in v['A'].values()),sum(sum(c.values()) for c in v['O'].values()),{t:sum(c.values()) for t,c in sorted(v['O'].items(),key=lambda x:-sum(x[1].values()))[:14]})
print(ex)
