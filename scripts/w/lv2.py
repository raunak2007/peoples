from q import *
import json,re
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
U='https://maps.clarkcountynv.gov/arcgis/rest/services/GISMO/Address/MapServer/2/query'; H='https://services.arcgis.com/tNJpAOha4mODLkXz/arcgis/rest/services/CadastralTables/FeatureServer/5/query'
def pg(u,w,f,o,n):
    k=0; R=[]
    while True:
        r=get(u,{'f':'json','where':w,'outFields':f,'returnGeometry':'false','resultOffset':k,'resultRecordCount':n,'orderByFields':o},45)
        if 'features' not in r: return None
        R+=[x['attributes'] for x in r['features']]; k+=n
        if len(r['features'])<n: return R
lv=lambda s:(s,pg(U,f"owner LIKE '{s} %'",'Parcel,owner,strno,strname,strunit,City,MAIL_ADDRESS1,MAIL_ADDRESS2,MAIL_ADDRESS3','OBJECTID',1000))
hn=lambda s:(s,pg(H,f"own1 LIKE '{s},%' OR own1 LIKE '{s} %'",'parid,own1,paddr2,paddr3,paddr1','objectid',2000))
A,O,HA,HO=[defaultdict(Counter) for _ in range(4)]
with ThreadPoolExecutor(8) as e:
    a=[e.submit(lv,s) for s in S]; b=[e.submit(hn,s) for s in S]
    for f in a:
        s,R=f.result()
        if R is None: print('ERR lv',s); continue
        for x in {r['Parcel']:r for r in R}.values():
            c=(x['City'] or '?').strip(); A[c][s]+=1
            if (x['MAIL_ADDRESS1'] or '').strip().startswith(str(x['strno'])+' ') and (x['strname'] or '#').strip()[:6] in x['MAIL_ADDRESS1']: O[c][s]+=1
    ex=None
    for f in b:
        s,R=f.result()
        if R is None: print('ERR hn',s); continue
        ex=R[:3]
        for x in {r['parid']:r for r in R}.values():
            z=x['parid'][:2]; HA[z][s]+=1
            if re.search(r'\bHI\s+96[78]',' '.join(str(x[k]) for k in('paddr1','paddr2','paddr3'))): HO[z][s]+=1
json.dump(dict(A=A,O=O,HA=HA,HO=HO),open('lvhn.json','w')); t=lambda D:sum(sum(v.values()) for v in D.values())
print('LV all',t(A),'owner-occ',t(O),{k:(sum(v.values()),sum(O[k].values())) for k,v in sorted(A.items(),key=lambda x:-sum(x[1].values()))}); print('HNL all',t(HA),'HI mail',t(HO),{k:sum(v.values()) for k,v in sorted(HO.items())})
