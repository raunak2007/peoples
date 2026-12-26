from q import *
import json,re
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
U='https://services2.arcgis.com/D4saGHECICkCeoJm/ArcGIS/rest/services/FBCAD_Public_Data/FeatureServer/0/query'
def f(s):
    k=0;R=[]
    while True:
        r=get(U,{'f':'json','where':f"OWNERNAME LIKE '{s} %' OR OWNERNAME LIKE '{s},%' OR OWNERNAME LIKE '{s[0]+s[1:].lower()} %' OR OWNERNAME LIKE '{s[0]+s[1:].lower()},%'",'outFields':'QUICKREFID,OWNERNAME,OADDR1,OADDR2,OWNERZIP,SITUS,SITUSSNO,SITUSSNM','returnGeometry':'false','resultOffset':k,'resultRecordCount':1000,'orderByFields':'OBJECTID'},45)
        if 'features' not in r: return s,None,str(r)[:100]
        R+=[x['attributes'] for x in r['features']]; k+=1000
        if len(r['features'])<1000 and not r.get('exceededTransferLimit'): return s,R,''
A,O=defaultdict(Counter),defaultdict(Counter)
with ThreadPoolExecutor(6) as e:
    for s,R,m in e.map(f,S):
        if R is None: print('ERR',s,m); continue
        if s=='CHEN': print(R[:2])
        for x in {r['QUICKREFID']:r for r in R}.values():
            z=(re.findall(r'\b77\d{3}\b',x['SITUS'] or '') or ['?'])[-1]; A[z][s]+=1; a=' '.join(str(x[k] or '') for k in('OADDR1','OADDR2')).upper()
            if x['SITUSSNO'] and re.search(rf"\b{str(x['SITUSSNO']).strip()} ",a) and (x['SITUSSNM'] or '#').strip().upper()[:5] in a: O[(x['OWNERZIP'] or '?')[:5]][s]+=1
json.dump(dict(A=A,O=O),open('fb.json','w')); t=lambda D:sum(sum(v.values()) for v in D.values()); print('FB',t(A),t(O),{k:sum(v.values()) for k,v in sorted(O.items(),key=lambda x:-sum(x[1].values()))[:16]},{k:sum(v.values()) for k,v in list(A.items())[:5]})
